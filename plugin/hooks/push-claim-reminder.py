#!/usr/bin/env python3
"""PreToolUse(Bash): stop a push that would carry commits this session
has not seen.

The push set is the branch, never "my commits": on a working copy
shared with any co-writer, `git push` publishes every local commit.
This guard reads the outgoing commits before the push runs.

ONE LANE, verb DENY. It fires when an outgoing commit is both
- not this session's own work: another session's `Claude-Session:`
  trailer, no such trailer, or a `Claude-Agent:` trailer (an agent this
  session dispatched; the standing rules ask for it), and
- not yet SHOWN to this session: its hash appears in no tool result or
  message of the session's transcript (the commit list the harness
  injects at session start does not count).
The refusal lists the commits, which shows them, so the same push passes
when it is sent again; where the transcript cannot be read, the fire log
remembers the refusal. A `git log` read beforehand, or an agent's report
naming its commit, has the same effect. Everything else is silent.

The rule it computes is the old claim check: read the outgoing commits,
then decide, in two commands. Recorded instances: 2026-08-05, a
`git commit … && git push` published two peer commits; 2026-09-12, a
`git log` and `git push` in one command published a foreign commit that
carried no trailer. Until 2026-12-14 the guard denied every push sharing
a command with a commit or a log (185 fires in 152 sessions, against an
operator for whom "commit" means commit and push) and reminded on every
other push (2,261 times in 159 sessions) without looking at the commits.

Whose commit is it: the trailer's last path segment against the
session's own ids, the `remote_session_change` records of its transcript
(a resumed session has several) and the payload's session_id, as of
2026-12-14. A commit with no trailer is never assumed to be ours.

Outgoing: commits reachable from what is pushed and from no tracking
branch of the TARGET remote, so a commit that is already on a private
remote still counts for a public one. A deletion and a dry run publish
nothing.

COULD NOT VERIFY, verb CONTEXT, never a deny: the pushed copy or
revision cannot be established (an unknown variable, a relocated git
directory, git failing), or the same command moves the branch first
(checkout, merge, cherry-pick, rebase, reset). One line says so.

Computed although the command changes the branch before its push
(2026-12-20; 36 could-not-read warnings in four days were this shape,
the operator's preferred commit-and-push form):
- A commit the same command makes is this session's own by
  construction, and the outgoing set read before it runs is the rest
  of what goes out.
- A `git pull` earlier in the command (`--rebase`, `--ff-only`,
  merge) in the pushed copy, from the remote the push goes to: it
  brings in commits that are on that remote already, so they are not
  outgoing; what it rebases or merges over them is the set read now,
  plus a merge commit the command makes. A pull from ANOTHER remote,
  or in a copy that cannot be established, stays could-not-verify.
- A revision named through `$(git rev-parse HEAD)`, inline or by a
  variable assigned that way in the same copy, is HEAD (the form
  "push the hash that was read" in the residue below takes).

Site policy `push_claim_exempt` lists repositories whose owner pushes
everything local on purpose; the guard is silent there.

Subagent context is excluded: subagent-push-gate denies those pushes.

Accepted residue:
- Shown is not judged: a hash that scrolled by in some output counts.
- A commit landing between the hook's read and the push is not seen.
  While another writer is live, push the hash that was read:
  `git push origin <sha>:refs/heads/<branch>`.
- An agent's commit without the `Claude-Agent:` trailer but with the
  session's own reads as this session's.
- A push inside a quoted string (`bash -c "git push"`, `"$(…)"`), in
  an alias or in a script is not read.
- `cd` inside a subshell is taken to persist.
- A SPACED heredoc opener (`<< EOF`) is not recognised, so its body is
  read as commands. Admitting the space would let `$((a << b))`
  swallow the rest of the command.

Fail-open on parse errors; the --test bite-test is the compensation.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from _dispatch_common import (fire, fire_log, fire_log_path, is_subagent,  # noqa: E402
                              policy, remote_session_ids)

_SOURCE = "dispatch-guards/push-claim-reminder"
_GIT_TIMEOUT = 5.0
_MAX_NAMED = 20

# Heredoc opener: `<<` (optionally `<<-`) then the delimiter word,
# bare or single/double quoted. No space is allowed between the
# operator and the word — `a << b` in an arithmetic expression must
# not read as an opener and swallow the rest of the command.
_HEREDOC_OPEN_RE = re.compile(
    r"(?<!<)<<(?!<)-?(?:'([^']*)'|\"([^\"]*)\"|([A-Za-z_][A-Za-z0-9_]*))")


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
_TRANSPARENT = frozenset({"do", "then", "else", "if", "while", "until",
                          "!", "{"})
# Commands that run another command, after options of their own.
_WRAPPERS = frozenset({"command", "time", "nohup", "exec", "env", "sudo",
                       "timeout", "nice", "ionice", "setsid", "stdbuf"})
_WRAPPER_ARG = re.compile(r"^(?:-.*|[\d.]+[smhd]?|\w+=.*)$")
# Subcommands that move the branch a later push in the command sends.
_MOVES_HEAD = frozenset({"checkout", "switch", "merge", "cherry-pick",
                         "rebase", "pull", "reset", "revert", "am"})
_GIT_GLOBAL_WITH_ARG = frozenset({"-C", "-c", "--git-dir", "--work-tree",
                                  "--namespace", "--exec-path",
                                  "--config-env"})
_PUSH_OPT_WITH_ARG = frozenset({"-o", "--push-option", "--repo",
                                "--receive-pack", "--exec"})
_PULL_OPT_WITH_ARG = frozenset({"-s", "--strategy", "-X",
                                "--strategy-option", "--depth",
                                "--upload-pack", "-j", "--jobs",
                                "--shallow-since", "--shallow-exclude",
                                "--recurse-submodules-default"})
# `$(git rev-parse HEAD)` read before the push, inline or into a
# variable, is replaced by this word before the command is split, so it
# survives as ONE word that names HEAD of the copy it was read in.
_HEAD_WORD = "__push_check_rev_parse_HEAD__"
_REV_PARSE_HEAD = re.compile(
    r"\$\(\s*git\s+rev-parse\s+"
    r"(?:(?:--short(?:=\d+)?|--verify|-q|--quiet)\s+)*(?:HEAD|@)\s*\)")


def strip_comments(cmd: str) -> str:
    """`cmd` without shell comments: an unquoted `#` that starts a word,
    to the end of its line."""
    out, quote, i = [], None, 0
    while i < len(cmd):
        c = cmd[i]
        if c == "\\" and quote != "'" and i + 1 < len(cmd):
            out.append(cmd[i:i + 2])
            i += 2
            continue
        if quote:
            quote = None if c == quote else quote
        elif c in "'\"":
            quote = c
        elif c == "#" and (i == 0 or cmd[i - 1] in " \t\n;&|("):
            end = cmd.find("\n", i)
            i = len(cmd) if end == -1 else end
            continue
        out.append(c)
        i += 1
    return "".join(out)


def _tokens(cmd: str) -> list:
    """Shell words and separator runs. Raises ValueError on quoting
    that does not parse."""
    cmd = strip_comments(strip_heredoc_bodies(cmd)).replace("\\\n", " ")
    cmd = _REV_PARSE_HEAD.sub(_HEAD_WORD, cmd)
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


def _skip_wrappers(words: list) -> list:
    """The words from the wrapped command on. Unchanged when what
    follows the wrapper cannot be told from its arguments."""
    while words and os.path.basename(words[0]) in _WRAPPERS:
        i, after_option = 1, False
        while i < len(words):
            if _WRAPPER_ARG.match(words[i]):
                after_option = words[i].startswith("-")
            elif after_option and os.path.basename(words[i]) not in (
                    "git", "gh", *_WRAPPERS):
                after_option = False        # that option's value
            else:
                break
            i += 1
        words = words[i:]
    return words


def read_command(cmd: str, cwd: str) -> list:
    """Every push in `cmd`: (directory or None, argument list, the moves
    an earlier part of the command made). A move is ("pull", directory
    or None, pull arguments) or ("other", None, [verb]). Push arguments
    come back with known variables filled in; one that cannot be keeps
    a `$`. Raises ValueError when the quoting does not parse."""
    env = {"HOME": os.path.expanduser("~")}
    here: str | None = cwd
    pushes, moves, relocated = [], [], False
    head_at: dict = {}       # variable holding HEAD -> copy it was read in

    def push_args(where, words):
        out = []
        for w in words:
            names = [a or b for a, b in _VAR.findall(w)]
            stale = [n for n in names if env.get(n) == _HEAD_WORD
                     and head_at.get(n) != where]
            inline = _HEAD_WORD in w and here != where
            value = None if stale or inline else _expand(w, env)
            if value is None:
                out.append("$unresolved" if names or inline else w)
            else:
                out.append(value)
        return out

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
                relocated |= m.group(1) in ("GIT_DIR", "GIT_WORK_TREE")
                value = _expand(m.group(2), env)
                env.pop(m.group(1), None)
                head_at.pop(m.group(1), None)
                if value is not None:
                    env[m.group(1)] = value
                    if value == _HEAD_WORD:
                        head_at[m.group(1)] = here
            elif seg[i] == "export":
                pass
            elif seg[i] not in _TRANSPARENT:
                break
            i += 1
        relocated |= any(w.startswith(("GIT_DIR=", "GIT_WORK_TREE="))
                         for w in seg[i:])
        words = _skip_wrappers(seg[i:])
        if not words:
            continue
        name = os.path.basename(words[0])
        if name == "for" and len(words) > 1:
            env.pop(words[1], None)
        elif name in ("cd", "pushd"):
            args = [w for w in words[1:] if w != "--"]
            here = into(here, args[0]) if args else env["HOME"]
        elif name == "popd":
            here = None
        elif name == "gh" and "--push" in words:
            pushes.append((here, [], tuple(moves)))
        elif name == "git":
            where, j = None if relocated else here, 1
            while j < len(words) and words[j].startswith("-"):
                if words[j].split("=", 1)[0] in ("--git-dir", "--work-tree"):
                    where = None
                if words[j] in _GIT_GLOBAL_WITH_ARG:
                    if words[j] == "-C" and j + 1 < len(words):
                        where = into(where, words[j + 1])
                    j += 1
                j += 1
            verb = words[j] if j < len(words) else None
            if verb == "pull":
                moves.append(("pull", where, words[j + 1:]))
            elif verb in _MOVES_HEAD:
                moves.append(("other", None, [verb]))
            elif verb == "push":
                pushes.append((where, push_args(where, words[j + 1:]),
                               tuple(moves)))
    return pushes


def pull_remote(args: list) -> tuple:
    """(remote named or None, readable) of a `git pull`'s arguments."""
    plain, i = [], 0
    while i < len(args):
        a = args[i]
        if _REDIRECT.match(a):
            i += 1 if re.match(r"^\d*(?:>>?|<)$", a) else 0
        elif a in _PULL_OPT_WITH_ARG:
            i += 1
        elif not a.startswith("-"):
            plain.append(a)
        i += 1
    if any("$" in a for a in plain):
        return None, False
    return (plain[0] if plain else None), True


def pushed(args: list) -> tuple:
    """(remote or None, git-log revision arguments) of a `git push`. The
    revisions are empty when it publishes no commit."""
    plain, revs, i = [], [], 0
    while i < len(args):
        a = args[i]
        if _REDIRECT.match(a):
            i += 1 if re.match(r"^\d*(?:>>?|<)$", a) else 0
        elif a in ("-n", "--dry-run", "-d", "--delete"):
            return None, []
        elif a in ("--all", "--branches", "--mirror"):
            revs.append("--branches")
        elif a in _PUSH_OPT_WITH_ARG:
            i += 1
        elif not a.startswith("-"):
            plain.append(a)
        i += 1
    remote, specs = (plain[0] if plain else None), plain[1:]
    for spec in specs:
        src, _, dst = spec.lstrip("+").partition(":")
        if src == _HEAD_WORD:
            src = "HEAD"
        if src:
            revs.append(src)
        elif not dst:
            revs.append("--branches")       # `:` pushes matching branches
    return remote, revs if revs or specs else ["HEAD"]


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
    ids = {payload.get("session_id"), *remote_session_ids(payload)}
    return {i for i in ids if i}


def _target_remote(directory: str, named: str | None) -> str | None:
    """The remote a push goes to, or None when it has no tracking name
    (a URL)."""
    remotes = (_git(directory, "remote") or "").split()
    if named:
        return named if named in remotes else None
    branch = (_git(directory, "symbolic-ref", "--short", "HEAD") or "").strip()
    for key in (f"branch.{branch}.pushRemote", "remote.pushDefault",
                f"branch.{branch}.remote"):
        value = (_git(directory, "config", "--get", key) or "").strip()
        if value in remotes:
            return value
    return "origin" if "origin" in remotes else None


def _pull_source(directory: str) -> str | None:
    """The remote a bare `git pull` in `directory` merges from."""
    branch = (_git(directory, "symbolic-ref", "--short", "HEAD") or "").strip()
    value = (_git(directory, "config", "--get",
                  f"branch.{branch}.remote") or "").strip()
    return value or None


def unmovable(directory: str, target: str | None, moves: tuple) -> str:
    """Why the branch moves before the push in a way the outgoing set
    read now does not cover, or "" when it does not."""
    for kind, where, args in moves:
        if kind != "pull":
            return "the same command moves the branch first"
        if where is not None and os.path.realpath(where) != \
                os.path.realpath(directory):
            continue            # another copy's branch
        named, readable = pull_remote(args)
        source = named if named else _pull_source(directory)
        if where is None or not readable or target is None \
                or source != target:
            return ("the same command pulls from a remote other than the "
                    "one it pushes to, or from one it cannot name")
    return ""


def not_ours(directory: str, remote: str | None, revs: list,
             ids: set) -> tuple | None:
    """([(hash, line)], outgoing count) for outgoing commits that are not
    this session's own work, or None = could not read them."""
    known = [f"--remotes={remote}"] if remote else []
    out = _git(directory, "log", "-z", "--format=%H%x1f%s%x1f%B", *revs,
               *(["--not", *known] if known else []), "--")
    if out is None:
        return None
    rows = [r.split("\x1f", 2) for r in out.split("\0") if r.strip()]
    named = []
    for sha, subject, body in rows:
        writers = {w.rstrip("/").rsplit("/", 1)[-1]
                   for w in _SESSION_LINE.findall(body)}
        agents = _AGENT_LINE.findall(body)
        if writers & ids and not agents:
            continue
        if writers & ids:
            whose = f"your agent {agents[-1]}"
        elif writers:
            whose = "session " + ", ".join(sorted(writers))
        else:
            whose = "no session trailer"
        named.append((sha, f"{sha[:9]} {subject[:60]} ({whose})"))
    return named, len(rows)


_SESSION_LINE = re.compile(r"^Claude-Session:\s*(\S+)", re.M)
_AGENT_LINE = re.compile(r"^Claude-Agent:\s*(\S+)", re.M)


def unseen(named: list, payload: dict) -> list:
    """The entries whose hash occurs in no conversation record (tool
    results, messages, the session's own calls). Context the harness
    injects does not count: it lists the recent commits of the starting
    directory in every session, read or not. A transcript that cannot be
    read has shown nothing."""
    keys = {sha: sha[:7].encode() for sha, _ in named}
    mark = set_mark(named).encode()
    try:
        with open(payload.get("transcript_path") or "", "rb") as f:
            for line in f:
                hits = [s for s, k in keys.items() if k in line]
                if not (hits or mark in line) or not _is_conversation(line):
                    continue
                if mark in line:
                    return []
                for sha in hits:
                    if re.search(rb"(?<![0-9a-f])" + keys[sha], line):
                        del keys[sha]
                if not keys:
                    return []
    except OSError:
        pass
    return [e for e in named if e[0] in keys]


def _is_conversation(line: bytes) -> bool:
    try:
        return json.loads(line).get("type") in ("user", "assistant")
    except (ValueError, AttributeError):
        return False


def set_mark(named: list) -> str:
    """One name for a whole set of commits. A refusal carries it, so it
    is recognised again, also where it listed only the first of many."""
    digest = hashlib.sha256("".join(sorted(s for s, _ in named)).encode())
    return "push-set-" + digest.hexdigest()[:12]


def refused_before(named: list, payload: dict) -> bool:
    """Whether the fire log holds this session's refusal of exactly this
    set of commits. It carries the promise "send it again, it passes"
    where the transcript cannot."""
    mark, session = set_mark(named), payload.get("session_id")
    try:
        with open(fire_log_path(), encoding="utf-8") as f:
            for line in f:
                if mark in line and json.loads(line).get(
                        "session_id") == session:
                    return True
    except (OSError, ValueError, AttributeError):
        pass
    return False


def can_remember(payload: dict) -> bool:
    """Whether a refusal would be found again, by either way."""
    if os.access(payload.get("transcript_path") or "", os.R_OK):
        return True
    path = fire_log_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8"):
            return True
    except OSError:
        return False


# ── Verdict ──────────────────────────────────────────────────────────

def check(payload: dict) -> tuple | None:
    """(kind, text), kind in {"deny", "unverified"}, or None = stay
    silent."""
    if payload.get("tool_name") != "Bash" or is_subagent(payload):
        return None
    cmd = (payload.get("tool_input") or {}).get("command", "") or ""
    if "push" not in cmd:
        return None
    unread = ("Push check: could not read which commits go out ({}). If "
              "another session or agent works in that copy, look at what "
              "was pushed.")
    try:
        pushes = read_command(cmd, payload.get("cwd") or os.getcwd())
    except ValueError:
        if not re.search(r"\bgit\b[^\n;&|]*\spush\b",
                         strip_heredoc_bodies(cmd)):
            return None
        return "unverified", unread.format("the quoting does not parse")
    ids, found, failed = None, [], None
    for directory, args, moves in pushes:
        remote, revs = pushed(args)
        if not revs:
            continue
        if directory is None or any("$" in r for r in revs):
            failed = "the command names it through a variable or option"
            continue
        if is_exempt(directory):
            continue
        if ids is None:
            ids = own_ids(payload)
        target = _target_remote(directory, remote)
        answer = not_ours(directory, target, revs, ids)
        if answer is None:
            failed = f"git could not answer in {directory}"
            continue
        why = unmovable(directory, target, moves) if moves else ""
        if why:
            failed = why
        named, total = answer
        if unseen(named, payload) and not refused_before(named, payload):
            if can_remember(payload):
                found.append((directory, named, total))
            else:
                failed = (f"{len(named)} of {total} are not your own work "
                          "and no record of a refusal can be kept")
    if found:
        lines = []
        for directory, named, total in found:
            lines.append(f"{directory}: {len(named)} of {total} outgoing "
                         "commits are not your own work")
            lines += [f"  {line}" for _, line in named[:_MAX_NAMED]]
            if len(named) > _MAX_NAMED:
                lines.append(f"  … and {len(named) - _MAX_NAMED} more")
        return "deny", (
            "This push would publish commits you have not looked at ("
            + ", ".join(set_mark(named) for _, named, _ in found) + ").\n"
            + "\n".join(lines) +
            "\nIf they are meant to go out, send the push again; it passes "
            "now that you have seen them. If not, do not push, and tell the "
            "user whose work is waiting.")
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
        # mode-aware since 2026-12-14 (dg-48): a site can demote it
        fire(text, source=_SOURCE, payload=payload)  # prints and exits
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

    def show(text):
        with transcript.open("a") as f:
            f.write(json.dumps({"type": "user", "message": text}) + "\n")

    def head(d, rev="HEAD"):
        return subprocess.run(["git", "-C", str(d), "rev-parse", rev],
                              capture_output=True, text=True).stdout.strip()

    # Own commits, under either id of a resumed session, and one whose
    # trailer git itself does not parse as one: silent.
    own = repo("own")
    assert ask("git push", own) is None          # nothing outgoing
    commit(own, "mine", "session_me")
    commit(own, "mine before the resume", "session_old")
    commit(own, "mine\n\nClaude-Session: https://claude.ai/code/session_me"
                "\n\nReviewed-by: x")
    for cmd in ("git push", fused, "git log origin/main..main; git push"):
        assert ask(cmd, own) is None, cmd

    # A planted foreign commit, an unmarked one, an own agent's one.
    foreign, bare, agent = repo("foreign"), repo("bare"), repo("agent")
    commit(foreign, "mine", "session_me")
    commit(foreign, "theirs", "session_peer")
    commit(bare, "unmarked")
    commit(agent, "by agent\n\nClaude-Agent: sonnet-x", "session_me")
    for d, want in ((foreign, "theirs (session session_peer)"),
                    (bare, "unmarked (no session trailer)"),
                    (agent, "by agent (your agent sonnet-x)")):
        k, text = ask("git push origin main", d)
        assert k == "deny" and want in text, text
        assert "1 of " in text and head(d)[:9] in text, text
    assert "mine" not in ask("git push", foreign)[1]

    for d in (foreign, bare):
        for cmd in (
            fused, "git push && git log -1 --oneline",
            "git add -A && git commit -m x && git push origin main # publish",
            'git commit -m "x\n\n# heading" && git push',
            # 2026-09-12, the newline-separated log and push
            f"cd {d}\ngit log origin/HEAD..HEAD --format='%h %an %s'\n"
            "git push 2>&1 | tail -3",
            # 2026-09-12, variables, -C and the timeout wrapper
            f"L={d}; echo \"=== claim the log, per the carve-out's words "
            "===\"; git -C $L log --oneline origin/main..main; cd $L && "
            "timeout 580 git push origin main 2>&1 | tail -12; "
            "echo \"exit=${pipestatus[1]}\"",
            "git commit -F - <<'EOF' && git push origin main\nbody\nEOF\n",
            # a here-string is no heredoc
            'wc -l <<<"$out"\ngit commit -qm x\ngit push',
            "timeout -k 5 60 git push", "/usr/bin/git push", "nice git push",
            "sudo -u g git push", "env -u X git push", "env A=b git push",
            "command git push # it's fine", "git push origin :",
        ):
            assert kind(cmd, d) == "deny", (d.name, cmd)

    # Which copy: cd, pushd, -C, ~, variables. cwd is clean throughout.
    for cmd in (f"cd {foreign} && git push", f"git -C {foreign} push -q",
                f"pushd {foreign} && git push",
                f"cd {tmp}; cd foreign && git push",
                f"X={foreign}; git -C \"$X\" push",
                f"git -C {own} push; git -C ${{X:-}} status; "
                f"git -C {foreign} push"):
        assert kind(cmd, own) == "deny", cmd
    assert kind(f"cd {own} && git push", foreign) is None

    # What is sent: only the named revision counts.
    git(foreign, "branch", "mine-only", "HEAD~1")
    assert ask("git push origin mine-only", foreign) is None
    assert ask("git push origin HEAD~1:refs/heads/main", foreign) is None
    assert kind("git push origin HEAD:main 2>/dev/null", foreign) == "deny"
    assert kind("git push --all", foreign) == "deny"
    assert ask("git push --dry-run", foreign) is None
    assert ask("git push origin :old", foreign) is None
    assert ask("git push origin --delete old", foreign) is None

    # Where it goes: already on a private remote, not on the public one.
    two = repo("two")
    git(tmp, "init", "-q", "--bare", "public.git")
    git(two, "remote", "add", "public", str(tmp / "public.git"))
    git(two, "push", "-q", "public", "main")
    commit(two, "theirs, secret", "session_peer")
    git(two, "push", "-q", "origin", "main")
    assert ask("git push origin main", two) is None
    assert kind("git push public main", two) == "deny"
    assert ask("git push", two) is None
    git(two, "config", "branch.main.pushRemote", "public")
    assert kind("git push", two) == "deny"

    # Could not verify: said, never a deny, never silence.
    for cmd in ("for r in a b; do git -C $r push; done",
                "git commit -m x; git -C $UNKNOWN push",
                f"git -C {tmp}/nowhere push", "git push origin $SHA:main",
                f"GIT_DIR={foreign}/.git git push",
                f"env GIT_DIR={foreign}/.git git push"):
        assert kind(cmd, own) == "unverified", cmd
    for verb in ("checkout x", "switch x", "merge x", "cherry-pick x",
                 "rebase x", "reset --hard x"):
        assert kind(f"git {verb} && git push", own) == "unverified", verb

    # 2026-12-20: the operator's commit-and-push shapes, as logged
    # (dispatch-guards-fires.jsonl, push-claim-reminder, from
    # 2026-12-16T13: 36 "moves the branch first", 74 of 81 "through a
    # variable or option" were `$h` from `h=$(git rev-parse HEAD)`).
    # They COMPUTE now: silent over own commits, a refusal where an
    # EXISTING outgoing commit is foreign and unshown. RED FIRST: against
    # the 0.12.2 hook every one of these answered "unverified".
    logged = (
        "git pull -q --rebase 2>/dev/null; git --no-optional-locks status "
        "--porcelain | grep -v '^??' ; git commit -q -m \"x\n\nbody\" -- f "
        "; git push -q 2>&1 | grep -i rejected; git log --oneline -1",
        "git add f ; git commit -q -m x ; git pull -q --rebase ; "
        "git push -q ; grep -i x f ; git status -s | head",
        "git fetch -q ; git pull -q --ff-only ; git add -N f ; "
        "git commit -q -m x ; git push -q",
        "git pull -q && git commit -qm x && git push -q origin main",
        "git pull -q origin main && git push -q",
        "git commit -q -m \"x\" -- f && h=$(git rev-parse HEAD) && "
        "git log --oneline @{u}.. && git push -q origin "
        "$h:refs/heads/main 2>&1 | grep -v '^\\s' | head -3; "
        "git log --oneline -1 origin/main",
        "h=$(git rev-parse --short HEAD); "
        "git push -q origin \"${h}:refs/heads/main\" 2>&1",
        "git commit -qm x && git push -q origin "
        "\"$(git rev-parse HEAD):refs/heads/main\" 2>&1",
    )
    for cmd in logged:
        assert ask(cmd, own) is None, cmd
        for d in (foreign, bare):
            assert kind(cmd, d) == "deny", (d.name, cmd)
    # A pull in ANOTHER copy does not move the pushed branch.
    assert ask(f"git -C {foreign} pull -q && git push -q", own) is None
    # Still could-not-verify: a pull from another remote than the push
    # target, a HEAD read in another copy, a real unknown variable.
    git(two, "config", "--unset", "branch.main.pushRemote")
    assert ask("git push origin main", two) is None
    for cmd in ("git pull -q public main && git push -q origin main",
                "git pull -q $R main && git push -q origin main",
                f"cd {foreign}; h=$(git rev-parse HEAD); cd {two}; "
                "git push -q origin $h:refs/heads/main",
                f"git -C {foreign} push origin "
                "\"$(git rev-parse HEAD):refs/heads/main\"",
                "h=$(git -C x rev-parse HEAD); git push origin $h:main",
                "git push -q origin $SHA:refs/heads/main"):
        assert kind(cmd, two) == "unverified", cmd
    git(two, "config", "branch.main.remote", "public")
    assert kind("git pull -q --rebase && git push -q origin main",
                two) == "unverified"
    git(two, "config", "branch.main.remote", "origin")
    assert ask("git pull -q --rebase && git push -q origin main",
               two) is None
    assert ask("git push && git checkout x", own) is None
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
    assert kind("cat > n <<'EOF'\nbody\nEOF\ngit push", foreign) == "deny"
    assert kind("gh pr create --push", foreign) == "deny"

    # Not this guard's calls.
    assert ask("git push", foreign, agent_id="a1") is None
    assert ask(fused, foreign, agent_id="a1") is None
    assert check({"tool_name": "Read", "tool_input": {"command": fused}}) is None
    assert check({"tool_name": "Bash", "tool_input": {}}) is None
    assert check({}) is None

    # An exempt repository is silent, its worktree too; others are not.
    git(foreign, "worktree", "add", "-q", str(tmp / "wt"), "-b", "wt")
    assert kind("git push", tmp / "wt") == "deny"
    (tmp / "policy.json").write_text(
        json.dumps({"push_claim_exempt": [str(foreign)]}))
    common._reset_policy_cache()
    assert ask("git push", foreign) is None and ask(fused, foreign) is None
    assert ask("git push", tmp / "wt") is None
    assert kind("git push", bare) == "deny"
    (tmp / "policy.json").unlink()
    common._reset_policy_cache()

    # End to end: the emitted JSON and the fire record. The refusal is
    # what shows the commits, so the same push then passes.
    calls = iter(range(99))

    def run(cmd, d):
        # a new session id per call, so only the transcript can answer
        p = json.dumps({"tool_name": "Bash", "cwd": str(d),
                        "session_id": f"s-run-{next(calls)}",
                        "transcript_path": str(transcript),
                        "tool_input": {"command": cmd}})
        return subprocess.run([sys.executable, os.path.realpath(__file__)],
                              input=p, capture_output=True, text=True).stdout

    assert run("git push", own) == "" and run(fused, own) == ""
    j = json.loads(run(fused, foreign))
    reason = j["hookSpecificOutput"]["permissionDecisionReason"]
    assert j["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert reason.startswith(f"[{_SOURCE}] ") and j["systemMessage"] == reason
    # a Bash deny says that nothing in the chained command ran
    assert common._CHAIN_NOTE in reason, reason
    show("a" + head(foreign))                 # inside a longer hex run
    with transcript.open("a") as f:           # injected, not read
        f.write(json.dumps({"type": "attachment", "attachment": {
            "type": "session_context",
            "text": "Recent commits: " + head(foreign)[:7]}}) + "\n")
    assert run("git push", foreign) != ""
    show(reason)
    assert run("git push", foreign) == "" and run(fused, foreign) == ""
    assert "unmarked" in run("git push", bare)     # only what was shown
    commit(foreign, "theirs again", "session_peer")
    assert "theirs again" in run("git push", foreign)
    show(f"{head(bare)[:7]} unmarked")             # a plain git log
    assert run("git push", bare) == ""
    # More than the refusal can list: its set name stands for them all.
    for n in range(_MAX_NAMED + 1):
        commit(agent, f"c{n}")
    text = json.loads(run("git push", agent))["systemMessage"]
    assert "… and" in text and "(push-set-" in text, text
    show(text)
    assert run("git push", agent) == ""
    # No transcript: the second identical push passes all the same, for
    # this session and this set of commits only.
    blind = repo("blind")
    commit(blind, "theirs", "session_peer")

    def run_blind(session="s-blind", path=str(tmp / "gone.jsonl"), log=None):
        p = json.dumps({"tool_name": "Bash", "cwd": str(blind),
                        "session_id": session, "transcript_path": path,
                        "tool_input": {"command": "git push"}})
        env = dict(os.environ)
        if log:
            env["CLAUDE_DISPATCH_GUARDS_FIRELOG"] = log
        return subprocess.run([sys.executable, os.path.realpath(__file__)],
                              input=p, capture_output=True, text=True,
                              env=env).stdout

    assert '"deny"' in run_blind() and run_blind() == ""
    assert '"deny"' in run_blind("s-2", "") and run_blind("s-2", "") == ""
    commit(blind, "theirs, newer", "session_peer")
    assert '"deny"' in run_blind() and run_blind() == ""
    for _ in range(2):      # nothing can be remembered: said, not denied
        out = run_blind("s-3", log="/proc/nope/f.jsonl")
        assert '"deny"' not in out and "could not read" in out, out
    modes = [json.loads(ln)["mode"] for ln in
             (tmp / "fires.jsonl").read_text().splitlines()]
    assert set(modes) == {"deny"} and len(modes) == 8, modes
    # a site can demote the lane
    (tmp / "policy.json").write_text(
        json.dumps({"guard_modes": {"push-claim-reminder": "off"}}))
    commit(bare, "another")
    assert run("git push", bare) == ""
    print("push-claim-reminder: all tests passed")


if __name__ == "__main__":
    if "--test" in sys.argv:
        _selftest()
        sys.exit(0)
    sys.exit(main())
