"""A no-business-I/O knowledge handler fixture.

Reads the SDK's flat payload from stdin and returns a card/toast/ACK that the
candidate's knowledge bridge can be asserted against. It performs no business
I/O: no store, no network, no model call.
"""

from __future__ import annotations

import json
import sys

# The closed flat payload the adapter submits.
_CORE_FIELDS = ("knowledge_action", "action", "card_id")
_TRANSPORT_FIELDS = ("actor", "chat_id", "message_id")


def main() -> int:
    raw = sys.stdin.read() or "{}"
    try:
        payload = json.loads(raw)
    except ValueError:
        print(json.dumps({"toast": {"type": "error", "content": "fixture: invalid payload"}}))
        return 0
    if not isinstance(payload, dict):
        print(json.dumps({"toast": {"type": "error", "content": "fixture: payload is not an object"}}))
        return 0

    missing = [field for field in _CORE_FIELDS if field not in payload]
    if missing:
        print(json.dumps({"toast": {"type": "error", "content": f"fixture: missing {','.join(missing)}"}}))
        return 0

    result = {
        "card": {
            "elements": [
                {"tag": "markdown", "content": f"{payload.get('knowledge_action')}:{payload.get('card_id')}"},
            ]
        },
        "toast": {"type": "success", "content": "fixture: acknowledged"},
    }
    # The transport keys are metadata only; they never enter the closed pair.
    echoed = {key: payload[key] for key in _TRANSPORT_FIELDS if key in payload}
    if echoed:
        result["transport"] = echoed
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
