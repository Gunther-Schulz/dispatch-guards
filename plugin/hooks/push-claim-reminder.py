#!/usr/bin/env python3
"""PreToolUse(Bash): name outgoing commits that are not this session's.

The push set is the branch, never "my commits": on a working copy
shared with any co-writer, `git push` publishes every local commit.
This guard reads the outgoing commits and compares each one's
`Claude-Session:` trailer with the running session. All ours, or
nothing outgoing: silent.

Two lanes, one question ("which outgoing commits are not marked as
ours?"):

- FUSED PUSH, verb DENY. A push sharing its invocation with a
  `git commit` or a `git log` is stopped when such a commit ALREADY
  exists, because nobody can act on the answer once the push is
  queued behind it. Recorded instances: 2026-08-05, a
  `git commit … && git push` published two peer commits; 2026-09-12, a
  `git log` / `git push` pair published a foreign commit that carried
  no trailer, which is why an unmarked commit stops it too. Until
  2026-12-14 the lane denied EVERY fused push (185 fires in 152
  sessions), against an operator for whom "commit" means commit and
  push. Narrowed, not re-staged: the deny record carries over.
- PLAIN PUSH, verb CONTEXT. The same commits are named in
  additionalContext. It reaches the model beside the push's own
  result, so it reports and does not stop. Until 2026-12-14 this lane
  reminded on every push (2,261 times in 159 sessions) without
  looking at the commits.

Whose commit is it: the trailer's last path segment against the
session's own ids, which are the `remote_session_change` records of
the payload's transcript (a resumed session has several), the
CLAUDE_CODE_BRIDGE_SESSION_ID variable, and the payload's session_id.
As of 2026-12-14. A commit with no trailer is NAMED, never assumed to
be ours: subagents write the trailer unreliably.

Outgoing: commits reachable from what is pushed and from no
remote-tracking branch, read at hook time. A deletion and a dry run
publish nothing.

Three answers. Where the pushed copy cannot be established (an
unresolvable variable, a directory that is no repository, git failing)
the guard says so in one line of context and never denies on it.

Site policy `push_claim_exempt` lists repositories whose owner pushes
everything local on purpose; the guard is silent there.

Subagent context is excluded: subagent-push-gate denies those pushes.

Accepted residue:
- A commit landing between the hook's read and the push is not seen.
  While another writer is live, push by hash:
  `git push origin <sha>:refs/heads/<branch>`.
- A push inside a quoted string (`bash -c "git push"`, `"$(…)"`), in
  an alias or in a script is not read.
- `cd` inside a subshell is taken to persist.
- A SPACED heredoc opener (`<< EOF`) is not recognised, so its body is
  read as commands. Admitting the space would let `$((a << b))`
  swallow the rest of the command.

Fail-open on parse errors; the --test bite-test is the compensation.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from _dispatch_common import (deny, fire_log, is_subagent,  # noqa: E402
                              policy)

_SOURCE = "dispatch-guards/push-claim-reminder"
_GIT_TIMEOUT = 5.0
_MAX_NAMED = 10

# Heredoc opener: `<<` (optionally `<<-`) then the delimiter word,
# bare or single/double quoted. No space is allowed between the
# operator and the word — `a << b` in an arithmetic expression must
# not read as an opener and swallow the rest of the command.
_HEREDOC_OPEN_RE = re.compile(
    r"<<-?(?:'([^']*)'|\"([^\"]*)\"|([A-Za-z_][A-Za-z0-9_]*))")


def strip_heredoc_bodies(cmd: str) -> str:
    """Return `cmd` with every heredoc BODY removed, opener lines kept.

    A `<<WORD … WORD` span is text being WRITTEN — a commit message,
    a file — not command position, and the deny lane measurably
    false-fired on one. The opener's own LINE stays: it is command
    position, and a real fusion (`git commit -F - <<'EOF' && git
    push`) lives there. The body runs from the end of the opener line
    to a line whose stripped content equals the delimiter (which
    subsumes `<<-`'s leading-tab stripping); an UNTERMINATED heredoc
    strips to the end of the string. Several heredocs are handled
    left to right. Accepted residue: a `<<` inside a quoted argument
    can be misread as an opener."""
    kept: list[str] = []
    rest = cmd
    while True:
        m = _HEREDOC_OPEN_RE.search(rest)
        if m is None:
            kept.append(rest)
            break
        delim = next(g for g in m.groups() if g is not None)
        nl = rest.find("\n", m.end())
        if nl == -1:
            kept.append(rest)  # opener with no body line after it
            break
        kept.append(rest[:nl + 1])
        lines = rest[nl + 1:].split("\n")
        rest = ""  # unterminated: the body runs to end of string
        for i, line in enumerate(lines):
            if line.strip() == delim:
                rest = "\n".join(lines[i + 1:])
                break
        if not rest:
            break
    return "".join(kept)


# ── Reading the command ──────────────────────────────────────────────

_SEPARATOR = re.compile(r"^[;&|()\n]+$")
_ASSIGN = re.compile(r"^([A-Za-z_]\w*)=(.*)$", re.S)
_VAR = re.compile(r"\$(?:\{(\w+)\}|(\w+))")
_REDIRECT = re.compile(r"^\d*(?:>>?|<)")
# Words that leave the next word in command position.
_TRANSPARENT = frozenset({"command", "time", "nohup", "exec", "env", "sudo",
                          "do", "then", "else", "if", "while", "until",
                          "!", "{"})
_GIT_GLOBAL_WITH_ARG = frozenset({"-C", "-c", "--git-dir", "--work-tree",
                                  "--namespace", "--exec-path",
                                  "--config-env"})
_PUSH_OPT_WITH_ARG = frozenset({"-o", "--push-option", "--repo",
                                "--receive-pack", "--exec"})


def _tokens(cmd: str) -> list:
    """Shell words and separator runs. Raises ValueError on quoting
    that does not parse."""
    cmd = strip_heredoc_bodies(cmd).replace("\\\n", " ")
    cmd = re.sub(r"(?m)^\s*#.*$", "", cmd)         # comment lines
    cmd = re.sub(r"\d*>&\d|&>>?", " > ", cmd.replace("2>&1", " "))
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=";&|()\n")
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    lex.commenters = ""
    return list(lex)


def _segments(tokens: list) -> list:
    out: list = [[]]
    for t in tokens:
        if _SEPARATOR.match(t):
            out.append([])
        else:
            out[-1].append(t)
    return [s for s in out if s]


def _expand(word: str, env: dict) -> str | None:
    """`word` with ~ and known variables filled in; None if one is
    unknown (could not extract, never an empty string)."""
    missing = False

    def sub(m):
        nonlocal missing
        v = env.get(m.group(1) or m.group(2))
        if v is None:
            missing = True
            return ""
        return v

    word = _VAR.sub(sub, word)
    if missing or "$" in word or "`" in word:
        return None
    return os.path.expanduser(word)


def read_command(cmd: str, cwd: str) -> tuple:
    """(pushes, fused). Each push is (directory or None, argument list);
    fused is True when a `git commit` or `git log` runs in the same
    command. Raises ValueError when the quoting does not parse."""
    env = {"HOME": os.path.expanduser("~")}
    here: str | None = cwd
    pushes, fused = [], False

    def into(base, word):
        target = _expand(word, env)
        if target is None:
            return None
        if os.path.isabs(target):
            return target
        return None if base is None else os.path.join(base, target)

    for seg in _segments(_tokens(cmd)):
        i = 0
        while i < len(seg):
            m = _ASSIGN.match(seg[i])
            if m:
                value = _expand(m.group(2), env)
                env.pop(m.group(1), None)
                if value is not None:
                    env[m.group(1)] = value
            elif seg[i] == "timeout":
                i += 1
                while i < len(seg) and seg[i].startswith("-"):
                    i += 1
            elif seg[i] not in _TRANSPARENT:
                break
            i += 1
        words = seg[i:]
        if not words:
            continue
        if words[0] == "for" and len(words) > 1:
            env.pop(words[1], None)
        elif words[0] == "cd":
            args = [w for w in words[1:] if w != "--"]
            here = into(here, args[0]) if args else env["HOME"]
        elif words[0] == "gh" and "--push" in words:
            pushes.append((here, []))
        elif words[0] == "git":
            where, j = here, 1
            while j < len(words) and words[j].startswith("-"):
                if words[j].split("=", 1)[0] in ("--git-dir", "--work-tree"):
                    where = None
                if words[j] in _GIT_GLOBAL_WITH_ARG:
                    if words[j] == "-C" and j + 1 < len(words):
                        where = into(where, words[j + 1])
                    j += 1
                j += 1
            verb = words[j] if j < len(words) else None
            if verb in ("commit", "log"):
                fused = True
            elif verb == "push":
                pushes.append((where, words[j + 1:]))
    return pushes, fused


def pushed_revisions(args: list) -> list:
    """git-log revision arguments for what a `git push` sends. Empty
    when it publishes no commit (a dry run, a deletion)."""
    plain, revs, i = [], [], 0
    while i < len(args):
        a = args[i]
        if _REDIRECT.match(a):
            i += 1 if re.match(r"^\d*(?:>>?|<)$", a) else 0
        elif a in ("-n", "--dry-run", "-d", "--delete"):
            return []
        elif a in ("--all", "--branches", "--mirror"):
            revs.append("--branches")
        elif a in _PUSH_OPT_WITH_ARG:
            i += 1
        elif not a.startswith("-"):
            plain.append(a)
        i += 1
    specs = plain[1:]                    # plain[0] is the remote
    for s in specs:
        src = s.lstrip("+").split(":", 1)[0]
        if src:
            revs.append(src)
    return revs if revs or specs else ["HEAD"]


# ── Reading the repository ───────────────────────────────────────────

def _git(directory: str, *args: str) -> str | None:
    """stdout, or None = could not answer."""
    try:
        r = subprocess.run(
            ["git", "-C", directory, "--no-optional-locks", *args],
            capture_output=True, text=True, timeout=_GIT_TIMEOUT)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def is_exempt(directory: str) -> bool:
    listed = policy().get("push_claim_exempt")
    if not isinstance(listed, list) or not listed:
        return False
    out = _git(directory, "rev-parse", "--path-format=absolute",
               "--show-toplevel", "--git-common-dir")
    if out is None:
        return False
    top, common = (out.splitlines() + ["", ""])[:2]
    mine = {os.path.realpath(top), os.path.realpath(os.path.dirname(common))}
    return any(os.path.realpath(os.path.expanduser(p)) in mine
               for p in listed if isinstance(p, str))


def own_ids(payload: dict) -> set:
    """Every id this session may have written into a trailer."""
    ids = {payload.get("session_id"),
           os.environ.get("CLAUDE_CODE_BRIDGE_SESSION_ID")}
    try:
        with open(payload.get("transcript_path") or "", "rb") as f:
            for line in f:
                if b'"remote_session_change"' not in line:
                    continue
                try:
                    a = json.loads(line).get("attachment")
                except ValueError:
                    continue
                if isinstance(a, dict) and \
                        a.get("type") == "remote_session_change":
                    ids.add(str(a.get("url") or "").rstrip("/")
                            .rsplit("/", 1)[-1])
    except OSError:
        pass
    return {i for i in ids if i}


def not_ours(directory: str, revs: list, ids: set) -> tuple | None:
    """(entries, outgoing count) for outgoing commits not marked as this
    session's, or None = could not read them."""
    out = _git(directory, "log", "-z", "--format=%h%x1f%s%x1f"
               "%(trailers:key=Claude-Session,valueonly,separator=%x20)",
               *revs, "--not", "--remotes", "--")
    if out is None:
        return None
    rows = [r.split("\x1f") for r in out.split("\0") if r.strip()]
    named = []
    for sha, subject, trailer in rows:
        writers = {w.rstrip("/").rsplit("/", 1)[-1] for w in trailer.split()}
        if writers & ids:
            continue
        whose = ("session " + ", ".join(sorted(writers)) if writers
                 else "no session trailer")
        named.append(f"{sha} {subject[:60]} ({whose})")
    return named, len(rows)


# ── Verdict ──────────────────────────────────────────────────────────

def check(payload: dict) -> tuple | None:
    """(kind, text), kind in {"deny", "context", "unverified"}, or None
    = stay silent."""
    if payload.get("tool_name") != "Bash" or is_subagent(payload):
        return None
    cmd = (payload.get("tool_input") or {}).get("command", "") or ""
    if "push" not in cmd:
        return None
    unread = ("Push check: could not read which commits go out ({}). If "
              "another session or agent works in that copy, check "
              "`git log @{{u}}..` there.")
    try:
        pushes, fused = read_command(cmd, payload.get("cwd") or os.getcwd())
    except ValueError:
        if not re.search(r"\bgit\b[^\n;&|]*\spush\b",
                         strip_heredoc_bodies(cmd)):
            return None
        return "unverified", unread.format("the quoting does not parse")
    ids, found, failed = None, [], None
    for directory, args in pushes:
        revs = pushed_revisions(args)
        if not revs:
            continue
        if directory is None or any("$" in r for r in revs):
            failed = "the command names it through a variable"
            continue
        if is_exempt(directory):
            continue
        if ids is None:
            ids = own_ids(payload)
        answer = not_ours(directory, revs, ids)
        if answer is None:
            failed = f"git could not answer in {directory}"
        elif answer[0]:
            found.append((directory, *answer))
    if found:
        lines = []
        for directory, named, total in found:
            lines.append(f"{directory}: {len(named)} of {total} outgoing "
                         "commits are not marked as this session's:")
            lines += [f"  {n}" for n in named[:_MAX_NAMED]]
            if len(named) > _MAX_NAMED:
                lines.append(f"  … and {len(named) - _MAX_NAMED} more")
        listing = "\n".join(lines)
        if fused:
            return "deny", (
                f"This push would also publish work already waiting in "
                f"{listing}\nIf those commits are meant to go out, commit "
                "first and push in a separate command. If not, leave the "
                "push and tell the user whose work is waiting.")
        return "context", (
            f"Push check. In {listing}\nIf this was not meant to publish "
            "them, tell the user.")
    if failed:
        return "unverified", unread.format(failed)
    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0  # never fail the workflow on a hook parse error
    verdict = check(payload)
    if verdict is None:
        return 0
    kind, text = verdict
    if kind == "deny":
        deny(text, source=_SOURCE, payload=payload)  # prints and exits
    fire_log(_SOURCE, kind, text, payload)
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "additionalContext": f"[{_SOURCE}] {text}"}}))
    return 0


def _selftest() -> None:
    import tempfile
    from pathlib import Path

    import _dispatch_common as common

    tmp = Path(tempfile.mkdtemp())
    os.environ["CLAUDE_DISPATCH_GUARDS_FIRELOG"] = str(tmp / "fires.jsonl")
    os.environ["CLAUDE_DISPATCH_GUARDS_CONFIG"] = str(tmp / "policy.json")
    os.environ.pop("CLAUDE_CODE_BRIDGE_SESSION_ID", None)
    common._reset_policy_cache()

    def git(d, *a):
        subprocess.run(
            ["git", "-C", str(d), "-c", "core.hooksPath=/nonexistent",
             "-c", "user.name=t", "-c", "user.email=t@t", *a],
            check=True, capture_output=True, text=True)

    def commit(d, subject, session=None):
        msg = subject + (f"\n\nClaude-Session: https://claude.ai/code/{session}"
                         if session else "")
        git(d, "commit", "-q", "--no-verify", "--allow-empty", "-m", msg)

    def repo(name):
        d = tmp / name
        git(tmp, "init", "-q", "-b", "main", name)
        git(tmp, "init", "-q", "--bare", name + ".git")
        git(d, "remote", "add", "origin", str(tmp / (name + ".git")))
        commit(d, "base")
        git(d, "push", "-q", "-u", "origin", "main")
        return d

    transcript = tmp / "t.jsonl"
    transcript.write_text("".join(json.dumps(r) + "\n" for r in [
        {"type": "attachment", "attachment": {
            "type": "remote_session_change",
            "url": "https://claude.ai/code/session_old"}},
        {"type": "attachment", "attachment": {
            "type": "remote_session_change",
            "url": "https://claude.ai/code/session_me"}},
        # a peer id merely TALKED about is not one of ours
        {"type": "attachment", "attachment": {
            "type": "hook_success", "stdout": "remote_session_change",
            "command": "remote_session_change",
            "name": "remote_session_change",
            "url": "https://claude.ai/code/session_peer"}},
        {"type": "user", "message":
            '"remote_session_change" https://claude.ai/code/session_peer'},
    ]))

    def ask(cmd, cwd, **extra):
        return check({"tool_name": "Bash", "cwd": str(cwd),
                      "session_id": "uuid-me",
                      "transcript_path": str(transcript),
                      "tool_input": {"command": cmd}, **extra})

    def kind(cmd, cwd, **extra):
        v = ask(cmd, cwd, **extra)
        return v and v[0]

    fused = "git commit -qm x && git push"

    # Own commits, under either id of a resumed session: silent.
    own = repo("own")
    assert ask("git push", own) is None          # nothing outgoing
    commit(own, "mine", "session_me")
    commit(own, "mine before the resume", "session_old")
    for cmd in ("git push", fused, "git log origin/main..main; git push"):
        assert ask(cmd, own) is None, cmd

    # A planted foreign commit: named by a plain push, stops a fused one.
    foreign = repo("foreign")
    commit(foreign, "mine", "session_me")
    commit(foreign, "theirs", "session_peer")
    k, text = ask("git push", foreign)
    assert k == "context" and "1 of 2 outgoing" in text, text
    assert "theirs (session session_peer)" in text, text
    assert "mine" not in text.replace("theirs", ""), text
    # ...and an unmarked one is named, never taken as ours.
    bare = repo("bare")
    commit(bare, "unmarked")
    k, text = ask("git push origin main", bare)
    assert k == "context" and "unmarked (no session trailer)" in text, text

    for d in (foreign, bare):
        for cmd in (
            fused,
            "git add -A && git commit -m x && git push origin main",
            # 2026-09-12, the newline-separated log and push
            f"cd {d}\ngit log origin/HEAD..HEAD --format='%h %an %s'\n"
            "git push 2>&1 | tail -3",
            # 2026-09-12, variables, -C and the timeout wrapper
            f"L={d}; echo \"=== claim the log, per the carve-out's words "
            "===\"; git -C $L log --oneline origin/main..main; cd $L && "
            "timeout 580 git push origin main 2>&1 | tail -12; "
            "echo \"exit=${pipestatus[1]}\"",
            "git commit -F - <<'EOF' && git push origin main\nbody\nEOF\n",
        ):
            assert kind(cmd, d) == "deny", (d.name, cmd)

    # Which copy: cd, -C, ~, variables. cwd itself is clean throughout.
    for cmd in (f"cd {foreign} && git push", f"git -C {foreign} push -q",
                f"cd {tmp}; cd foreign && git push",
                f"X={foreign}; git -C \"$X\" push",
                f"git -C {own} push; git -C ${{X:-}} status; "
                f"git -C {foreign} push"):
        assert kind(cmd, own) == "context", cmd
    assert kind(f"cd {own} && git push", foreign) is None

    # What is sent: only the named revision counts.
    git(foreign, "branch", "mine-only", "HEAD~1")
    assert ask("git push origin mine-only", foreign) is None
    assert ask("git push origin HEAD~1:refs/heads/main", foreign) is None
    assert kind("git push origin HEAD:main 2>/dev/null", foreign) == "context"
    assert kind("git push --all", foreign) == "context"
    assert ask("git push --dry-run", foreign) is None
    assert ask("git push origin :old", foreign) is None
    assert ask("git push origin --delete old", foreign) is None

    # Could not verify: said, never a deny, never silence.
    for cmd in ("for r in a b; do git -C $r push; done",
                "git commit -m x; git -C $UNKNOWN push",
                f"git -C {tmp}/nowhere push",
                "git push origin $SHA:main"):
        assert kind(cmd, foreign) == "unverified", cmd
    assert kind("echo it's; git push", foreign) == "unverified"

    # Text that mentions a push is not one. Run where a push WOULD fire.
    for cmd in ('git commit -m "held, rides the next code push"',
                'git commit -m "explain git push rules"',
                'git commit -m "x; git push"',
                'git commit -m "x\ngit push origin main"',
                "git stash push", "git -C . stash push && ls",
                "echo git push", "git log --grep push",
                "grep -rn 'git push' . | head",
                "git remote set-url --push origin /dev/null",
                "git log origin/main..main; echo \\\ngit push",
                "# git push\nls",
                "git commit -F - <<'EOF'\nnotes: it's\ngit push\nEOF\n",
                "git commit -F - <<'EOF'\nunterminated\ngit push\n"):
        assert ask(cmd, foreign) is None, cmd
    assert kind("cat > n <<'EOF'\nbody\nEOF\ngit push", foreign) == "context"
    assert kind("gh pr create --push", foreign) == "context"

    # Not this guard's calls.
    assert ask("git push", foreign, agent_id="a1") is None
    assert ask(fused, foreign, agent_id="a1") is None
    assert check({"tool_name": "Read", "tool_input": {"command": fused}}) is None
    assert check({"tool_name": "Bash", "tool_input": {}}) is None
    assert check({}) is None

    # An exempt repository is silent, its worktree too; others are not.
    git(foreign, "worktree", "add", "-q", str(tmp / "wt"), "-b", "wt")
    assert kind("git push", tmp / "wt") == "context"
    (tmp / "policy.json").write_text(
        json.dumps({"push_claim_exempt": [str(foreign)]}))
    common._reset_policy_cache()
    assert ask("git push", foreign) is None and ask(fused, foreign) is None
    assert ask("git push", tmp / "wt") is None
    assert kind("git push", bare) == "context"
    (tmp / "policy.json").unlink()
    common._reset_policy_cache()

    # End to end: the emitted JSON and the fire record.
    def run(cmd, d):
        p = json.dumps({"tool_name": "Bash", "cwd": str(d),
                        "transcript_path": str(transcript),
                        "tool_input": {"command": cmd}})
        return subprocess.run([sys.executable, os.path.realpath(__file__)],
                              input=p, capture_output=True, text=True).stdout

    j = json.loads(run(fused, foreign))
    reason = j["hookSpecificOutput"]["permissionDecisionReason"]
    assert j["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert reason.startswith(f"[{_SOURCE}] ") and j["systemMessage"] == reason
    # a Bash deny says that nothing in the chained command ran
    assert common._CHAIN_NOTE in reason, reason
    j = json.loads(run("git push", foreign))
    assert "permissionDecision" not in j["hookSpecificOutput"]
    assert "theirs" in j["hookSpecificOutput"]["additionalContext"]
    assert run("git push", own) == "" and run(fused, own) == ""
    modes = [json.loads(ln)["mode"] for ln in
             (tmp / "fires.jsonl").read_text().splitlines()]
    assert modes == ["deny", "context"], modes
    print("push-claim-reminder: all tests passed")


if __name__ == "__main__":
    if "--test" in sys.argv:
        _selftest()
        sys.exit(0)
    sys.exit(main())
