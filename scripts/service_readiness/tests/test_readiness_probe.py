#!/usr/bin/env python3.12
"""Offline cold-start contract: real CLI and rounds, simulated host boundaries."""

from __future__ import annotations

import json
import subprocess
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
from threading import Barrier, Event, Thread, local
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from jsonschema import Draft7Validator

import scripts.service_readiness.readiness_probe as rp

AUDIT = ['--all', '--timeout', '5', '--interval', '5', '--max-retries', '6']
GW = 'hermes-gateway'
KEYS = ('yquant:feishu', 'yinglong:feishu')
COMMON = set('service status probe probe_http_status probe_error probe_count elapsed_seconds '
             'platform_connected platform_evidence side_effect_free'.split())
LISTENER = 'LISTEN 0 128 127.0.0.1:8888 0.0.0.0:* users:(("python",pid=900,fd=7))'
CGROUP = '0::/user.slice/app.slice/daily-stock-analysis.service\n'


def _snapshot(pid=901, ticks=555):
    return {'pid': pid, 'start_time': ticks, 'platforms': {
        key: {'writer_pid': pid, 'writer_start_time': ticks, 'state': 'connected',
              'updated_at': f'2026-10-27T17:07:5{index}.170497+00:00'}
        for index, key in enumerate(KEYS)
    }}


class _Clock(local):
    """Independent virtual timelines starting at the common audit origin."""
    now = 0.0

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        assert 0 <= seconds <= 120
        self.now += seconds


@pytest.fixture(autouse=True)
def host(monkeypatch, tmp_path):
    clock = _Clock()
    state = SimpleNamespace(clock=clock, calls=[], reads=Counter(), payload=_snapshot(),
                            active=True, pid='901', alive=True, ticks=555, stat=None,
                            primary='200', backup='200', listener=LISTENER, dsa_pid='900',
                            readyz='200', health='{"success":true}', port=True,
                            journal='2020-01-01T01:01:01+08:00 connected PRIVATE', hooks={})
    monkeypatch.setattr(rp, 'time', clock)
    monkeypatch.setattr(rp, 'REPORT_PATH', tmp_path / 'report.json')
    monkeypatch.setattr(rp, 'GATEWAY_STATE_PATH', tmp_path / 'state.json')
    monkeypatch.setattr(rp, '_boot_id', lambda: 'offline')
    monkeypatch.setattr(rp, '_cgroup_for_pid', lambda pid: CGROUP)
    read = Path.read_text
    loads = json.loads

    def read_text(path, *args, **kwargs):
        if path == rp.GATEWAY_STATE_PATH:
            state.reads['file'] += 1
            if isinstance(state.payload, bytes):
                return state.payload.decode()
            if isinstance(state.payload, Exception):
                raise state.payload
            return json.dumps(state.payload)
        if str(path).startswith('/proc/'):
            assert str(path) == f'/proc/{int(state.pid)}/stat'
            state.reads['stat'] += 1
            if isinstance(state.stat, Exception):
                raise state.stat
            return state.stat or f'{int(state.pid)} (a ) b (c)) S ' + '0 ' * 18 + f'{state.ticks} 1'
        return read(path, *args, **kwargs)

    def parse(raw, **kwargs):
        state.reads['parse'] += 1
        return loads(raw, **kwargs)

    monkeypatch.setattr(Path, 'read_text', read_text)
    monkeypatch.setattr(rp, 'json', SimpleNamespace(loads=parse, dumps=json.dumps, dump=json.dump,
                                                    JSONDecodeError=json.JSONDecodeError))

    def run(cmd, *, timeout, **kwargs):
        start = clock.now
        assert 0 < timeout <= min(10, rp._COMMAND_DEADLINE.get(10 + start) - start)
        code, output = 0, ''
        if cmd[0] == 'curl':
            assert cmd[1:5] == ['-q', '--noproxy', '*', '-sf']
            assert not set(cmd).intersection({'-X', '-d', '--data', '--request', '-T'})
            assert timeout <= float(cmd[cmd.index('--max-time') + 1])
            name = {'http://127.0.0.1:8888/health': 'primary',
                    'http://127.0.0.1:8888/api/health': 'backup',
                    'http://localhost:8000/api/readyz': 'readyz',
                    'http://localhost:8000/api/health': 'health'}[cmd[-1]]
            output = getattr(state, name)
        elif cmd[0] == 'systemctl':
            assert cmd[1] == '--user'
            if cmd[2] == 'is-active':
                assert cmd[3:] == ['--quiet', 'hermes-gateway.service']
                name, code = 'active', 0 if state.active else 3
            else:
                assert cmd[2:4] == ['show', '-p'] and cmd[-1] == '--value'
                name, output = {('MainPID', 'hermes-gateway.service'): ('pid', state.pid),
                                ('ActiveEnterTimestamp', 'hermes-gateway.service'):
                                    ('timestamp', '2026-12-31 09:00:00'),
                                ('MainPID', 'daily-stock-analysis.service'): ('dsa', state.dsa_pid),
                                ('MainPID', 'tradingagents-cn.service'): ('ta', '902')}[tuple(cmd[4:6])]
        elif cmd[0] == 'ps':
            assert cmd[1] == '-p'
            name = {'900': 'dsa_ps', '902': 'ta_ps'}.get(cmd[2], 'ps')
            if name == 'ps':
                assert cmd[2] == state.pid.strip()
                code = int(not state.alive)
        elif cmd == ['ss', '-ltnp']:
            name, output = 'listener', state.listener
        elif cmd == ['ss', '-tlnp']:
            name, output = 'port', '127.0.0.1:8000 ' if state.port else ''
        else:
            assert cmd[0] == 'journalctl' and '--no-pager' in cmd and '--output=short-iso' in cmd
            assert [arg for arg in cmd if arg.startswith('_')] == [
                '_SYSTEMD_USER_UNIT=hermes-gateway.service']
            assert cmd[1].startswith('--since=@')
            state.journal_since = cmd[1]
            name, output = 'journal', state.journal
        state.calls.append((name, start, timeout))
        if name in state.hooks:
            code, output = state.hooks[name](timeout)
        return subprocess.CompletedProcess(cmd, code, output, '')

    monkeypatch.setattr(rp.subprocess, 'run', run)
    return state


def _invoke(capsys, argv, expected=0):
    code = rp.main(argv)
    output = capsys.readouterr()
    assert code == expected, output.err
    assert 'PRIVATE' not in output.out + output.err
    rows = [json.loads(line) for line in output.out.splitlines()]
    assert rows
    for row in rows:
        aggregate = row['service'] == GW
        assert set(row) == COMMON | ({'process', 'channels'} if aggregate else set())
        assert row['side_effect_free'] is True and row['probe_count'] >= 1
        if aggregate:
            assert row['probe_http_status'] is row['platform_evidence'] is None
            assert set(row['process']) == {'active', 'main_pid', 'alive', 'error'}
            assert set(row['channels']) == set(KEYS)
            errors = [row['process']['error']]
            for key in KEYS:
                channel = row['channels'][key]
                assert set(channel) == {'platform_connected', 'platform_evidence', 'error'}
                errors.append(channel['error'])
                if channel['error']:
                    assert channel['platform_connected'] == 'unknown'
                    assert channel['platform_evidence'] is None
                else:
                    assert channel['platform_connected'] == 'confirmed_at_boot'
            assert row['probe_error'] == next(filter(None, errors), None)
            assert row['platform_connected'] == {'ready': 'confirmed_at_boot', 'degraded': 'unknown',
                                                  'starting': None, 'failed': None}[row['status']]
        elif row['service'] in ('DSA', 'TA-CN'):
            assert row['platform_connected'] is row['platform_evidence'] is None
    return rows, output.err


def _patch_probe_round_spy(monkeypatch):
    spy = Mock(wraps=rp._probe_round_dsa)
    monkeypatch.setattr(rp, '_probe_round_dsa', spy)
    return spy


@pytest.mark.parametrize('budget,threshold,count,status', [
    (24, 3, 6, 'failed'), (12, 3, 3, 'failed'), (12, 4, 3, 'starting'), (24, 7, 6, 'starting')])
def test_dsa_deadline_exact_edge_no_seventh_probe(host, monkeypatch, capsys, budget, threshold,
                                                  count, status):
    spy = _patch_probe_round_spy(monkeypatch)
    host.hooks['primary'] = lambda timeout: (7, host.clock.sleep(timeout))
    host.backup = '503'
    host.dsa_pid = '0'
    args = SimpleNamespace(timeout=2, interval=2, max_retries=threshold, dsa_budget_seconds=budget)
    final = rp.probe_service('DSA', args)
    rows = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [row['status'] for row in rows] == ['starting'] * count + [status]
    assert [row['elapsed_seconds'] for row in rows] == list(range(2, budget, 4)) + [budget]
    assert [row['probe_count'] for row in rows] == list(range(1, count + 1)) + [count]
    assert final == rows[-1] and final['probe_error'] and final['side_effect_free'] is True
    assert spy.call_count == count
    assert [start for name, start, _ in host.calls if name == 'primary'] == list(range(0, budget, 4))
    assert len(host.calls) == count * 3 and all(start < budget for _, start, _ in host.calls)


@pytest.mark.parametrize('edge', [False, True])
def test_dsa_api_ready_after_14_seconds(host, monkeypatch, capsys, edge):
    spy = _patch_probe_round_spy(monkeypatch)
    host.primary = '503'

    def backup(timeout):
        start = host.clock.now
        host.clock.sleep(timeout)
        return 0, '200' if start >= 14 else '503'

    host.hooks['backup'] = backup
    if edge:
        host.hooks['listener'] = lambda timeout: (0, LISTENER) if host.clock.now < 16 else (
            0, host.clock.sleep(timeout) or LISTENER)
    rows, _ = _invoke(capsys, ['--service', 'DSA', '--timeout', '2', '--interval', '2'])
    assert spy.call_count == 5 and [r['status'] for r in rows] == ['starting'] * 4 + ['ready']
    assert rows[-1]['elapsed_seconds'] == (24 if edge else 18)
    assert rows[-1]['probe'].endswith('/api/health') and rows[-1]['probe_http_status'] == 200


@pytest.mark.parametrize('case,error', [
    ('foreign', 'listener_pid_mismatch'), ('ambiguous', 'listener_pid_ambiguous'),
    ('cgroup', 'cgroup_unit_mismatch'), ('empty', 'http_status_0'), ('bad', 'http_status_503'),
    ('pid', 'no_main_pid'), ('dead', 'pid_dead')])
def test_dsa_exec_start_post(host, monkeypatch, capsys, case, error):
    if case == 'foreign':
        host.listener = LISTENER.replace('900', '910')
    elif case == 'ambiguous':
        host.listener += ' users:(("other",pid=910,fd=8))'
    elif case == 'cgroup':
        monkeypatch.setattr(rp, '_cgroup_for_pid', lambda pid: CGROUP.replace('daily', 'not-daily'))
    elif case == 'pid':
        host.dsa_pid = '0'
    elif case == 'dead':
        host.hooks['dsa_ps'] = lambda timeout: (1, '')
    else:
        host.primary = host.backup = '' if case == 'empty' else '503'
    rows, warn = _invoke(capsys, ['--service', 'DSA', '--dsa-budget-seconds', '24',
                                  '--report', str(rp.REPORT_PATH)])
    assert 'skipping' in warn and not rp.REPORT_PATH.exists()
    assert len(rows) == 2 and rows[-1]['status'] == 'starting' and rows[-1]['probe_count'] == 1
    assert rows[-1]['elapsed_seconds'] == 24 and rows[-1]['probe_error'] == error
    if case == 'bad':
        assert all(row['probe_http_status'] == 503 and row['probe'].endswith('/api/health')
                   for row in rows)


def _timeout(timeout):
    raise subprocess.TimeoutExpired('PRIVATE', timeout)


@pytest.mark.parametrize('case,status', [('normal', 'ready'), ('timeout', 'ready'),
                                         ('false', 'degraded'), ('off', 'failed'), ('slow', 'failed')])
def test_tacn_explicit_only(host, capsys, case, status):
    if case == 'timeout':
        host.hooks['health'] = _timeout
    elif case == 'false':
        host.readyz, host.health = '503', '{"success":false}'
    elif case == 'off':
        host.port = False
        host.hooks['ta'] = lambda timeout: (0, '0')
    elif case == 'slow':
        host.hooks['port'] = lambda timeout: host.clock.sleep(timeout) or _timeout(timeout)
    rows, warn = _invoke(capsys, ['--service', 'TA-CN', '--report', str(rp.REPORT_PATH)],
                         int(status == 'failed'))
    assert 'skipping' in warn and not rp.REPORT_PATH.exists()
    assert rows[-1]['status'] == status and rows[-1]['probe_count'] == (3 if status == 'failed' else 1)
    if case == 'slow':
        assert rows[-1]['probe_error'] == 'ss_timeout'
    if case == 'false':
        assert rows[-1]['probe_http_status'] == 503 and rows[-1]['probe'].endswith('/api/readyz')


def test_gateway_probes_target_single_multiplexed_unit():
    assert rp.GW_SERVICE_PROFILES == {'gw-yquant': 'yquant', 'gw-yinglong': 'yinglong'}
    for name in (GW, 'gw-yquant', 'gw-yinglong'):
        assert rp._unit_for_service(name) == 'hermes-gateway.service'


def test_journal_connected_evidence_is_redacted_unit_level_corroboration(host):
    ok, timestamp, evidence, error = rp.probe_gwy_journal_connected('hermes-gateway.service', 123)
    assert ok and timestamp and error is None and '[connected]' in evidence
    assert 'PRIVATE' not in evidence and len(evidence) <= 128
    assert host.journal_since == '--since=@123'


@pytest.mark.parametrize('argv', [AUDIT, ['--service', GW]])
def test_single_shared_snapshot(host, monkeypatch, capsys, argv):
    dispatched = Mock(side_effect=rp.probe_service)
    monkeypatch.setattr(rp, 'probe_service', dispatched)
    host.hooks['pid'] = Mock(side_effect=[(0, ' 901\n'), (0, '999')])
    original = rp._read_gateway_state
    snapshot = Mock(side_effect=lambda: original() if not host.reads['file'] else ({}, None))
    monkeypatch.setattr(rp, '_read_gateway_state', snapshot)
    rows, warn = _invoke(capsys, argv)
    names = {GW, 'DSA'} if argv == AUDIT else {GW}
    assert not warn and not rp.REPORT_PATH.exists()
    assert {call.args[0] for call in dispatched.call_args_list} == names
    assert {row['service'] for row in rows} == names and len(rows) == len(names)
    assert all(row['probe_count'] == 1 and row['status'] == 'ready' for row in rows)
    counts = Counter(name for name, _, _ in host.calls)
    assert counts['pid'] == counts['active'] == counts['ps'] == snapshot.call_count == 1
    assert counts['journal'] <= 1 and not counts.keys() & {'port', 'ta', 'health', 'readyz', 'backup'}
    assert host.reads == {'stat': 1, 'file': 1, 'parse': 1}
    gateway = next(row for row in rows if row['service'] == GW)
    assert gateway['process'] == {'active': True, 'main_pid': 901, 'alive': True, 'error': None}
    for key in KEYS:
        stamp = host.payload['platforms'][key]['updated_at']
        assert gateway['channels'][key]['platform_evidence'] == (
            f"{stamp} [connected (profile: {key.split(':')[0]})]")


@pytest.mark.parametrize('index', [0, 1])
@pytest.mark.parametrize('field,value,error', [
    ('key', None, 'platform_not_found'), ('entry', None, 'platform_invalid'),
    ('profile', 'other', 'platform_owner_mismatch'), ('platform', 'telegram', 'platform_owner_mismatch'),
    ('writer_pid', None, 'platform_writer_pid_missing'),
    *[('writer_pid', value, 'platform_writer_pid_invalid') for value in (True, 901.0, '901', [], {}, -1, 0)],
    ('writer_pid', 900, 'platform_state_stale'), ('writer_start_time', 554, 'platform_state_stale'),
    *[('writer_start_time', value, 'platform_identity_unknown') for value in (None, True, 555.0, '555', -1)],
    ('state', None, 'platform_state_invalid'), ('state', 1, 'platform_state_invalid'),
    ('state', 'PRIVATE' * 500, 'platform_not_connected')])
def test_channel_independent_first_error(host, capsys, index, field, value, error):
    key = KEYS[index]
    platforms = host.payload['platforms']
    if field == 'key':
        platforms['feishu'] = platforms['other:feishu'] = platforms.pop(key)
        host.payload['served_profiles'] = ['yquant', 'yinglong']
    elif field == 'entry':
        platforms[key] = value
    elif value is None:
        platforms[key].pop(field)
    else:
        platforms[key][field] = value
        if field == 'writer_pid':
            platforms[key]['state'] = 'down'
    rows, _ = _invoke(capsys, ['--service', GW, '--interval', '150'])
    assert len(rows) == 2 and rows[-1]['elapsed_seconds'] == 120
    for row in rows:
        assert row['status'] == 'degraded' and row['probe_count'] == 1
        assert row['probe_error'] == row['channels'][key]['error'] == error
        assert row['channels'][KEYS[1-index]]['platform_connected'] == 'confirmed_at_boot'


@pytest.mark.parametrize('index', [0, 1])
@pytest.mark.parametrize('good', [True, False])
def test_alias_only_selected_key(host, capsys, index, good):
    host.payload['platforms'].pop(KEYS[1-index if good else index])
    alias = ('gw-yquant', 'gw-yinglong')[index]
    rows, warn = _invoke(capsys, ['--service', alias, '--interval', '120',
                                  '--report', str(rp.REPORT_PATH)])
    assert 'skipping' in warn and not rp.REPORT_PATH.exists()
    assert all(row['service'] == alias for row in rows)
    assert rows[-1]['status'] == ('ready' if good else 'degraded')
    assert rows[-1]['probe_error'] == (None if good else 'platform_not_found')
    assert bool(rows[-1]['platform_evidence']) == good


@pytest.mark.parametrize('stamp', [None, [], '2026-02-30T01:02:03', '2026-01-01X01:02:03',
                                   '2026-01-01T01:02:03PRIVATE', 'PRIVATE' * 500])
def test_invalid_evidence_not_echoed(host, capsys, stamp):
    host.payload['platforms'][KEYS[0]]['updated_at'] = stamp
    rows, _ = _invoke(capsys, ['--service', GW, '--report', str(rp.REPORT_PATH)])
    assert rows[-1]['status'] == 'ready' and not rp.REPORT_PATH.exists()
    assert rows[-1]['channels'][KEYS[0]]['platform_evidence'] is None


@pytest.mark.parametrize('payload,error', [
    (FileNotFoundError(), 'gateway_state_missing'), (b'\xff', 'gateway_state_unreadable'),
    (b'{', 'gateway_state_invalid_json'), (b'{"key":NaN}', 'gateway_state_invalid_json'),
    ([], 'gateway_state_invalid_payload'),
    ({}, 'gateway_state_no_platforms'), (_snapshot() | {'pid': 900}, 'platform_state_stale'),
    (_snapshot() | {'start_time': 554}, 'platform_state_stale'),
    (_snapshot() | {'start_time': True}, 'platform_identity_unknown'), (_snapshot(), None)])
@pytest.mark.parametrize('journal', ['old', 'absent', 'timeout', 'decode'])
def test_gateway_state_not_journal(host, capsys, payload, error, journal):
    host.payload = payload
    if journal == 'absent':
        host.journal = ''
    elif journal == 'timeout':
        host.hooks['journal'] = _timeout
    elif journal == 'decode':
        host.hooks['journal'] = Mock(side_effect=UnicodeError('PRIVATE'))
    rows, _ = _invoke(capsys, ['--service', GW, '--interval', '120'])
    assert host.reads['file'] == 1 and host.reads['parse'] <= 1
    assert sum(name == 'journal' for name, *_ in host.calls) == 1
    assert rows[-1]['status'] == ('degraded' if error else 'ready')
    assert all(item['error'] == error for item in rows[-1]['channels'].values())


@pytest.mark.parametrize('field,value,error', [
    ('active', False, 'inactive'), ('alive', False, 'pid_dead'),
    *[('pid', pid, 'no_main_pid') for pid in ('', '00', '0', '901 900', '-1')],
    *[('stat', stat, 'process_identity_unknown') for stat in (
        OSError(), '901 (a) S', '900 (b) S ' + '0 ' * 18 + '555', '901 (a) S ' + '0 ' * 18 + 'abc')]])
def test_gateway_process_failure(host, capsys, field, value, error):
    setattr(host, field, value)
    rows, _ = _invoke(capsys, ['--service', GW, '--max-retries', '1'], 1)
    assert [row['status'] for row in rows] == ['starting', 'failed']
    assert not host.reads['file'] and 'journal' not in [name for name, *_ in host.calls]
    if field == 'pid':
        assert not host.reads['stat'] and 'ps' not in [name for name, *_ in host.calls]
    for row in rows:
        assert row['probe_count'] == 1 and row['process']['error'] == error
        assert all(item['error'] == 'process_unavailable' for item in row['channels'].values())


@pytest.mark.parametrize('scenario', ['stale', 'recover', 'both', 'slow', 'failed', 'alternate',
                                      'switch', 'good'])
def test_all_boot_budget(host, monkeypatch, capsys, scenario):
    barrier = Barrier(2, timeout=3)
    original = rp._probe_round_gwy
    rounds = []

    def gateway(*args):
        if not rounds:
            barrier.wait()
        rounds.append(host.clock.now)
        number = len(rounds)
        host.active = scenario != 'failed' and not (scenario == 'alternate' and number % 6)
        pid, ticks = (903 if number > 2 else 901), 555 + number // 2
        host.pid = str(pid)
        host.ticks = ticks
        host.payload = _snapshot(pid, ticks)
        channels = host.payload['platforms']
        if scenario != 'good' and not (scenario == 'recover' and number == 7):
            bad = KEYS[number % 2] if scenario == 'switch' else KEYS[0]
            channels[bad]['writer_start_time'] = ticks - 1
        if scenario == 'both':
            channels[KEYS[1]]['state'] = 'PRIVATE'
        return original(*args)

    def primary(timeout):
        if not host.clock.now:
            barrier.wait()
        if scenario == 'slow':
            host.clock.sleep(timeout)
            return _timeout(timeout)
        return 0, '200'

    host.hooks['primary'] = primary
    if scenario == 'slow':
        host.hooks['journal'] = lambda timeout: host.clock.sleep(timeout) or _timeout(timeout)
        host.hooks['backup'] = lambda timeout: host.clock.sleep(timeout) or _timeout(timeout)
        host.hooks['dsa'] = lambda timeout: (0, host.clock.sleep(9) or '900')
        host.hooks['listener'] = lambda timeout: host.clock.sleep(timeout) or _timeout(timeout)
    monkeypatch.setattr(rp, '_probe_round_gwy', gateway)
    rows, _ = _invoke(capsys, AUDIT, int(scenario in ('failed', 'alternate')))
    assert not rp.REPORT_PATH.exists() and {row['service'] for row in rows} == {'DSA', GW}
    dsa = [row for row in rows if row['service'] == 'DSA'][-1]
    if scenario == 'slow':
        assert dsa['elapsed_seconds'] == 24 and dsa['probe_error'] == 'timeout'
        assert ('listener', 19, 5) in host.calls
    observations = [row for row in rows if row['service'] == GW]
    last = observations[-1]
    step = 15 if scenario == 'slow' else 5
    assert rounds == list(range(0, len(rounds) * step, step))
    assert [r['probe_count'] for r in observations[:len(rounds)]] == list(range(1, len(rounds)+1))
    assert last['probe_count'] == len(rounds)
    if scenario in ('recover', 'good'):
        assert last['status'] == 'ready' and len(rounds) == (7 if scenario == 'recover' else 1)
    elif scenario == 'failed':
        assert [r['status'] for r in observations] == ['starting'] * 6 + ['failed']
    elif scenario == 'alternate':
        assert len(rounds) == 16 and last['status'] == 'failed' and last['elapsed_seconds'] == 80
        assert observations[5]['status'] == observations[11]['status'] == 'degraded'
    else:
        if scenario == 'slow':
            assert ('journal', 75, 5) in host.calls and len(rounds) == 6
        else:
            assert len(rounds) == 16
        assert last['elapsed_seconds'] == 80
        assert all(r['status'] == 'degraded' and r['probe_error'] == 'platform_state_stale'
                   for r in observations)
        if scenario == 'both':
            assert last['channels'][KEYS[1]]['error'] == 'platform_not_connected'
        if scenario == 'switch':
            for row in observations:
                assert row['channels'][KEYS[row['probe_count'] % 2]]['error'] == 'platform_state_stale'


@pytest.mark.parametrize('argv', [[], ['--service', 'x'], ['--all', '--service', GW],
    *[['--all', flag, value] for flag, value in [('--timeout', '11'), ('--timeout', '0'),
      ('--interval', 'nan'), ('--interval', 'inf'), ('--interval', '-1'), ('--max-retries', '0'),
      ('--dsa-budget-seconds', '24.0000000001'), ('--report', ''), ('--report', 'bad')]],
    ['--all', '--report']])
def test_bad_args_before_io(host, argv):
    with pytest.raises(SystemExit) as failure:
        rp.main(argv)
    assert failure.value.code == 3 and not host.calls and not host.reads


@pytest.mark.parametrize('statuses,code', [(('failed', 'starting'), 1), (('starting', 'degraded'), 2),
                                           (('degraded', 'degraded'), 0)])
def test_exit_priority(monkeypatch, statuses, code):
    monkeypatch.setattr(rp, '_probe_all', lambda args: [
        dict(status=status, probe_error='total_timeout') for status in statuses])
    assert rp.main(AUDIT) == code


def test_shared_join_grace_no_partial_report(host, monkeypatch, capsys):
    release = Event()
    workers, waits = [], []

    class Blocked(Thread):
        def join(self, timeout):
            workers.append(self)
            waits.append(timeout)
            host.clock.sleep(timeout)

    monkeypatch.setattr(rp, 'Thread', Blocked)
    monkeypatch.setattr(rp, 'probe_service', lambda *args: release.wait(3))
    try:
        assert rp.main(AUDIT + ['--report', str(rp.REPORT_PATH)]) == 10
        assert waits == [82, 0] and not rp.REPORT_PATH.exists()
    finally:
        release.set()
        for worker in workers:
            Thread.join(worker, 3)


@pytest.fixture(scope='module')
def validator():
    schema = json.loads(Path(rp.__file__).with_name('cold_start_report_schema.json').read_text())
    Draft7Validator.check_schema(schema)
    return Draft7Validator(schema)


def _legacy():
    return dict(boot_id='offline', side_effect_free=True, total_wait_seconds=999, services=[
        dict(name=name, elapsed=999, side_effect_free=True, probe_count=2, status='ready')
        for name in ('TA-CN', 'gw-yquant', 'DSA', 'gw-yinglong')])


@pytest.mark.parametrize('case', ['ready', 'degraded', 'failed', 'starting'])
def test_report_projection(host, capsys, validator, case):
    path = rp.REPORT_PATH
    path.write_text(json.dumps(_legacy()) if case != 'ready' else '{')
    if case == 'degraded':
        host.payload['platforms'][KEYS[1]]['state'] = 'PRIVATE'
    elif case == 'failed':
        host.active = False
    elif case == 'starting':
        host.primary = host.backup = '503'
    rows, warn = _invoke(capsys, AUDIT + ['--report', str(path)], int(case == 'failed'))
    assert not warn and 'PRIVATE' not in path.read_text()
    report = json.loads(path.read_text())
    validator.validate(report)
    last = {row['service']: row for row in rows}
    assert report['total_wait_seconds'] == max(row['elapsed_seconds'] for row in last.values())
    assert report['boot_id'] == 'offline'
    assert last['DSA' if case == 'starting' else GW]['status'] == case
    if case == 'starting':
        assert last['DSA']['probe_count'] == 2 and last['DSA']['elapsed_seconds'] == 24
    for name, item in zip(('DSA', GW), report['services'], strict=True):
        row = last[name].copy()
        row.pop('probe')
        row.pop('probe_http_status')
        row.update(name=row.pop('service'), elapsed=row.pop('elapsed_seconds'), error=row.pop('probe_error'))
        assert item == row


@pytest.fixture
def candidate(capsys):
    rows, _ = _invoke(capsys, AUDIT)
    last = {row['service']: row for row in rows}
    return rp._build_report([last['DSA'], last[GW]], 'same')


def test_schema_and_writer_rejections(candidate, validator, capsys):
    old = _legacy()
    validator.validate(old)
    validator.validate(candidate)
    path = rp.REPORT_PATH
    path.write_bytes(b'original')
    invalid = [old]
    for source in (old, candidate):
        for count in (0, True):
            bad = deepcopy(source)
            bad['services'][0]['probe_count'] = count
            invalid.append(bad)
        for index, value in [('name', source['services'][1]['name']), ('extra', 1), ('name', 'other')]:
            bad = deepcopy(source)
            bad['services'][0][index] = value
            invalid.append(bad)
        invalid.append(source | {'services': source['services'][1:]})
    dsa, gateway = candidate['services']
    invalid.extend([candidate | {'services': items} for items in (
        [gateway, dsa], [dsa, old['services'][0]], [dsa, gateway | {'status': 'degraded'}],
        [dsa, gateway | {'process': gateway['process'] | {'alive': False}}],
        [dsa, gateway | {'channels': {}}], [dsa | {'platform_connected': 'unknown'}, gateway])])
    for field, value in [('error', 'PRIVATE'), ('platform_connected', 'unknown'), ('extra', True)]:
        bad = deepcopy(candidate)
        bad['services'][1]['channels'][KEYS[0]][field] = value
        invalid.append(bad)
    assert all(not validator.is_valid(item) for item in invalid[1:])
    invalid.extend([candidate | {'total_wait_seconds': 99}, candidate | {'total_wait_seconds': False}])
    for item in invalid:
        rp._write_report(path, item)
        warn = capsys.readouterr().err
        assert warn and 'PRIVATE' not in warn and path.read_bytes() == b'original'


@pytest.mark.parametrize('cause', ['busy', 'fsync', 'replace', 'projection'])
def test_report_busy_lock_is_bounded(host, monkeypatch, capsys, cause):
    def busy(fd, flags):
        if flags != rp.fcntl.LOCK_UN:
            assert flags & rp.fcntl.LOCK_NB
            raise BlockingIOError

    if cause == 'busy':
        monkeypatch.setattr(rp.fcntl, 'flock', busy)
    elif cause == 'projection':
        monkeypatch.setattr(rp, '_report_service', Mock(side_effect=ValueError('PRIVATE')))
    else:
        monkeypatch.setattr(rp.os, cause, Mock(side_effect=OSError('PRIVATE')))
    path = rp.REPORT_PATH
    path.write_bytes(b'old')
    host.active = False
    _, warn = _invoke(capsys, AUDIT + ['--report', str(path)], 1)
    assert warn and path.read_bytes() == b'old' and not list(path.parent.glob('*.tmp'))
    assert host.clock.now == (2 if cause == 'busy' else 0)


def test_same_boot_complete_replacement(candidate, host, monkeypatch, capsys, validator):
    path = rp.REPORT_PATH
    rp._write_report(path, candidate)
    host.active = False
    _, warn = _invoke(capsys, AUDIT + ['--boot-id', 'same', '--report', str(path)], 1)
    failed = json.loads(path.read_text())
    assert not warn and failed['boot_id'] == 'same' and failed['services'][1]['status'] == 'failed'
    candidate['services'][0]['elapsed'] = candidate['total_wait_seconds'] = 98
    validator.validate(candidate)
    barrier = Barrier(2, timeout=3)
    monkeypatch.setattr(rp, 'time', time)

    def write(report):
        barrier.wait()
        rp._write_report(path, report)
        assert json.loads(path.read_text()) in (failed, candidate)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(write, [candidate, failed]))
    assert not capsys.readouterr().err and json.loads(path.read_text()) in (failed, candidate)


@pytest.mark.parametrize('step,error', [('active', 'systemctl_timeout'), ('pid', 'systemctl_timeout'),
                                        ('ps', 'ps_timeout'), ('inactive', 'inactive')])
def test_process_first_error_and_observations(host, capsys, step, error):
    if step == 'inactive':
        host.active = False
    else:
        host.hooks[step] = _timeout
    rows, _ = _invoke(capsys, ['--service', GW, '--max-retries', '1'], 1)
    process = rows[-1]['process']
    assert process['error'] == error
    assert process['active'] is (None if step == 'active' else step != 'inactive')
    assert process['main_pid'] == (None if step == 'pid' else 901)
    assert process['alive'] is (None if step in ('pid', 'ps') else True)
    assert not host.reads['file'] and host.reads['stat'] == int(process['alive'] is True)


@pytest.mark.parametrize('key,value,reason', [('profile', None, 'platform_owner_mismatch'),
                                              ('start_time', None, 'platform_identity_unknown'),
                                              ('pid', None, 'platform_identity_unknown')])
def test_explicit_invalid_declarations(host, capsys, key, value, reason):
    target = host.payload if key != 'profile' else host.payload['platforms'][KEYS[0]]
    target[key] = value
    rows, _ = _invoke(capsys, ['--service', GW, '--interval', '120'])
    assert rows[-1]['probe_error'] == reason


@pytest.mark.parametrize('name', [GW, 'DSA', 'TA-CN'])
def test_no_first_round_after_deadline(host, name, capsys):
    args = rp._build_arg_parser().parse_args(['--service', name])
    args.audit_deadline = 0
    with pytest.raises(TimeoutError):
        rp.probe_service(name, args)
    assert not host.calls and not capsys.readouterr().out


def test_dsa_cgroup_threshold_and_error_retained(host, monkeypatch, capsys):
    monkeypatch.setattr(rp, '_cgroup_for_pid', lambda pid: '0::/other.service')
    rows, _ = _invoke(capsys, ['--service', 'DSA', '--timeout', '2', '--interval', '6'], 1)
    assert [row['status'] for row in rows] == ['starting'] * 3 + ['failed']
    assert rows[-1]['elapsed_seconds'] == 24 and rows[-1]['probe_error'] == 'cgroup_unit_mismatch'


def test_gateway_alias_process_failure_and_missing_journal_start(host, capsys):
    host.hooks['timestamp'] = lambda timeout: (1, '')
    rows, _ = _invoke(capsys, ['--service', 'gw-yquant'])
    assert rows[-1]['status'] == 'ready' and not any(call[0] == 'journal' for call in host.calls)
    host.alive = False
    rows, _ = _invoke(capsys, ['--service', 'gw-yinglong'], 1)
    assert rows[-1]['probe_error'] == 'pid_dead' and rows[-1]['platform_connected'] is None


def test_bad_summary_and_evidence_never_written(candidate, capsys):
    path = rp.REPORT_PATH
    path.write_bytes(b'original')
    gateway = candidate['services'][1]
    first, second = (gateway['channels'][key] for key in KEYS)
    first['platform_evidence'] = second['platform_evidence']
    rp._write_report(path, candidate)
    assert capsys.readouterr().err and path.read_bytes() == b'original'
    gateway.update(status='degraded', error='platform_not_found', platform_connected='unknown')
    first.update(platform_connected='unknown', platform_evidence=None, error='platform_state_stale')
    second.update(platform_connected='unknown', platform_evidence=None, error='platform_not_found')
    rp._write_report(path, candidate)
    assert capsys.readouterr().err and path.read_bytes() == b'original'
