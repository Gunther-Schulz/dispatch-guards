#!/usr/bin/env python3
"""PreToolUse(Bash) gate: subagents must not push.

Enforces the integration rule mechanically (site corpus
"Dispatched work" / dispatch skill, "Shared working copy"): subagents commit
unpushed; pushing is the dispatcher's act, after verification.

Detection: subagent context = presence of `agent_id` in the hook input
(_dispatch_common, as-of 2026-07-18). Matching: the shared token matcher
(_dispatch_common.is_push_command) — a `git`/`gh` token plus a
standalone `push`/`--push` token in the same command of the chain,
heredoc bodies stripped (2026-12-20); quoted text mentioning push (a commit
message like "unpushed, dispatcher will push") does not deny — a deny on
a legitimate commit trains the override reflex (2026-08-01 class, found
via the reminder twin). `git stash push` (purely local) is exempt.
Accepted residue: deliberate obfuscation (bash -c strings, aliases) is
NOT caught here — the session-cut unpushed/ahead-repos check remains
the outer net.

Fail-open on parse errors (a broken guard must not brick every Bash
call); the --test bite-test is the compensation and is registered in
the machine-bootstrap doctor.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from _dispatch_common import fire, is_push_command, is_subagent  # noqa: E402

REASON = (
    "Push gate: subagents commit UNPUSHED — pushing is the dispatcher's "
    "act after verification (dispatch skill). Commit your "
    "work and report the hash; the main agent pushes."
)


def check(payload: dict) -> str | None:
    """Return a deny reason, or None (= allow through)."""
    if payload.get("tool_name") != "Bash":
        return None
    if not is_subagent(payload):
        return None
    cmd = (payload.get("tool_input") or {}).get("command", "") or ""
    if is_push_command(cmd):
        return REASON
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0  # never fail the workflow on a hook parse error
    reason = check(payload)
    if reason:
        # mode-aware deny: logged to the fire log, warn-stageable via
        # guard_modes (harvest 2026-08-06)
        fire(reason, source="dispatch-guards/subagent-push-gate",
             payload=payload)
    return 0


if __name__ == "__main__":
    if "--test" in sys.argv:
        sub = {"tool_name": "Bash", "agent_id": "a1"}
        main_s = {"tool_name": "Bash"}
        assert check({**sub, "tool_input": {"command": "git push"}}) is not None
        assert check({**sub, "tool_input": {"command": "git -C /x push origin main"}}) is not None
        assert check({**sub, "tool_input": {"command": "cd /x && git push --force"}}) is not None
        assert check({**sub, "tool_input": {"command": "gh pr create --push"}}) is not None
        assert check({**sub, "tool_input": {"command": "git commit -m x"}}) is None
        assert check({**sub, "tool_input": {"command": "echo push it"}}) is None  # no git token
        assert check({**main_s, "tool_input": {"command": "git push"}}) is None  # main session
        assert check({**sub, "tool_input": {}}) is None
        assert check({"tool_name": "Read", "agent_id": "a1",
                      "tool_input": {"command": "git push"}}) is None
        # documented accepted false positive: reading about pushes
        assert check({**sub, "tool_input": {"command": "git log --grep push"}}) is not None
        # git stash push is local (no remote) — normalized out, allowed
        assert check({**sub, "tool_input": {"command": "git stash push"}}) is None
        assert check({**sub, "tool_input": {"command": 'git stash push -m "wip"'}}) is None
        assert check({**sub, "tool_input": {"command": "git stash push && git push origin main"}}) is not None
        # regression (2026-08-01): a subagent COMMIT whose quoted message
        # mentions push must not be denied — a false deny on legitimate
        # work trains the override reflex.
        assert check({**sub, "tool_input": {"command": 'git commit -m "unpushed, dispatcher will push"'}}) is None
        # regression: `git remote set-url --push` is a CONFIG WRITE, not
        # a push. Denying it here answered a worktree shared-config
        # hazard with a push-discipline message. Red on the
        # pre-exemption matcher.
        assert check({**sub, "tool_input": {"command": "git remote set-url --push origin file:///dev/null/nowhere"}}) is None
        assert check({**sub, "tool_input": {"command": "git remote add upstream https://example.invalid/r.git"}}) is None
        # but the exemption is token-scoped, not command-scoped
        assert check({**sub, "tool_input": {"command": "git remote set-url --push origin /dev/null && git push"}}) is not None
        # 2026-12-20 (hook review: 2 of 5 fires hit text that only
        # MENTIONED a push): a heredoc body is text being written, and a
        # push word in another command of the chain is not git's.
        def C(cmd):
            return check({**sub, "tool_input": {"command": cmd}})
        assert C("cat > notes.md <<'EOF'\nthe desk runs git push "
                 "after review\nEOF") is None
        assert C("git commit -F - <<'EOF'\nx\n\ngit push origin main "
                 "is the desk's\nEOF") is None
        assert C("git commit -qm x; echo push done") is None
        assert C("git log -1 && printf 'push %s' ok") is None
        # the real pushes around that text still deny
        assert C("cat > n <<'EOF'\nbody\nEOF\ngit push") is not None
        assert C("git commit -F - <<'EOF' && git push\nbody\nEOF") \
            is not None
        assert C("git commit -qm x; git push") is not None
        assert C("echo push; git -C /x push origin main") is not None
        print("subagent-push-gate: all tests passed")
        sys.exit(0)
    sys.exit(main())
