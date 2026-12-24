#!/usr/bin/env python3
"""SubagentStart hook: hand the standing rules to a writing agent at
its start, as additionalContext, without touching the Agent call.

Until 2026-12-24 agent-model-gate appended the rules to the prompt
(an updatedInput). Under auto mode any updatedInput makes the
classifier refuse the call once ("a hook changed this call's input
after auto mode reviewed it"), so every dispatch cost a re-send of the
whole brief (stellwerk B125). Probed 2026-12-24 on harness 2.1.354: a
SubagentStart additionalContext line reached a named haiku agent, which
quoted it; the hook input carries agent_id and agent_type, and for a
named agent agent_type is its NAME, never its type.

So agent-model-gate records each dispatch (name or type -> type) at
PreToolUse, and this hook reads that record (ruled_agent in
_dispatch_common): the rules go to the generic writing types
(RULED_TYPES), named or not, and to a name with no record. The
Claude-Agent trailer gets the agent's name, else its agent_id.

A SendMessage resume fires SubagentStart again for the same agent_id
(probe log 2026-12-24); the rules go out on the first start only
(first_start), since they stay in the agent's context. Agents a
Workflow script starts: whether they fire SubagentStart is unprobed;
one that does gets the rules unless its name was recorded. Never
blocks; any error is a silent no-op.

Self-test: standing-rules-start.py --test
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from _dispatch_common import (fire_log, first_start,  # noqa: E402
                              ruled_agent, standing_rules, RULED_TYPES)

_SOURCE = "dispatch-guards/standing-rules-start"


def context_for(payload: dict) -> str | None:
    if not ruled_agent(payload) or not first_start(payload):
        return None
    agent_type = payload.get("agent_type") or ""
    name = (payload.get("agent_id") or agent_type
            if agent_type in RULED_TYPES else agent_type)
    return standing_rules(payload, name)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if not isinstance(payload, dict):
        return 0
    try:
        text = context_for(payload)
    except Exception:
        return 0
    if text:
        fire_log(_SOURCE, "deliver",
                 f"standing rules to {payload.get('agent_type')!r}", payload)
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "SubagentStart", "additionalContext": text}}))
    return 0


if __name__ == "__main__" and "--test" in sys.argv:
    import tempfile
    from _dispatch_common import record_agent
    d = tempfile.mkdtemp()
    os.environ["CLAUDE_DISPATCH_GUARDS_AGENTS"] = os.path.join(d, "a.json")
    os.environ["CLAUDE_DISPATCH_GUARDS_FIRELOG"] = os.path.join(d, "f.jsonl")
    os.environ["CLAUDE_DISPATCH_GUARDS_CONFIG"] = "/nonexistent"
    tr = os.path.join(d, "t.jsonl")
    with open(tr, "w", encoding="utf-8") as f:
        f.write(json.dumps({"type": "attachment", "attachment": {
            "type": "remote_session_change",
            "url": "https://claude.ai/code/session_now"}}) + "\n")
    os.environ.pop("CLAUDE_CODE_BRIDGE_SESSION_ID", None)
    base = {"session_id": "s1", "transcript_path": tr,
            "hook_event_name": "SubagentStart"}
    record_agent(base, "opus-fix-tests", "general-purpose")
    record_agent(base, "sonnet-look", "Explore")
    record_agent(base, "claude-code-guide", "claude-code-guide")
    t = context_for({**base, "agent_type": "opus-fix-tests",
                     "agent_id": "a1"})
    assert t and t.startswith("Standing rules for this job"), t
    assert "`Claude-Agent: opus-fix-tests`" in t, t
    assert "Claude-Session: https://claude.ai/code/session_now`" in t, t
    assert "{" not in t and "8,000 characters" in t, t
    assert ("`Desk: draft, then rounds, before relaying or deciding "
            "on this.`") in t, t
    # read-only and pinned types get none, named or not
    assert context_for({**base, "agent_type": "sonnet-look"}) is None
    assert context_for({**base, "agent_type": "claude-code-guide"}) is None
    # an unnamed generic agent gets them, signed with its agent_id
    t = context_for({**base, "agent_type": "general-purpose",
                     "agent_id": "a9"})
    assert t and "`Claude-Agent: a9`" in t, t
    # a name with no record gets them (a missed rule costs more)
    assert context_for({**base, "agent_type": "opus-unknown"})
    # a resume of the same agent_id gets them once only
    assert context_for({**base, "agent_type": "opus-fix-tests",
                        "agent_id": "a1"}) is None
    # the record does not depend on the session id
    assert context_for({**base, "session_id": "other",
                        "agent_type": "sonnet-look"}) is None
    # a re-recorded name takes its new type
    record_agent(base, "sonnet-look", "general-purpose")
    assert context_for({**base, "agent_type": "sonnet-look",
                        "agent_id": "a2"})
    # the hook prints the SubagentStart shape
    import subprocess
    out = subprocess.run([sys.executable, os.path.realpath(__file__)],
                         input=json.dumps({**base, "agent_id": "a7",
                                           "agent_type": "opus-fix-tests"}),
                         capture_output=True, text=True).stdout
    h = json.loads(out)["hookSpecificOutput"]
    assert h["hookEventName"] == "SubagentStart", h
    assert "Standing rules" in h["additionalContext"], h
    print("standing-rules-start: all tests passed")
    sys.exit(0)

if __name__ == "__main__":
    sys.exit(main())
