"""Shared helpers for the dispatch-guards plugin (one file per lifecycle event).

Mirrors the _restrict_common.py pattern: small hooks per lifecycle
event, shared logic here.

Standing rules for every guard in this plugin (canonical home —
formerly dispatch-discipline.md §5, merged here with the skill-ify
move): each guard ships a `--test` self-check (bite-test),
registered in the machine-bootstrap doctor (dotfiles
bootstrap/doctor.py), so a harness change that silently breaks a
guard fails loudly. Guards stay FAIL-OPEN on hook-input parse
errors (verified per guard 2026-07-23 over the then-six guards;
later guards join the invariant through their own --test
parse-error bites; a broken guard must not brick every call, and
the enforced rules keep their non-hook safety nets) — the bite-tests
are the load-bearing compensation. Harness-dependent fields are
environment bindings, stamped with an as-of date where used. A
guard that EXTRACTS a value from its input (a path, an identifier)
distinguishes "could not extract" from "extracted, and clean": a
character class that silently truncates at an unexpected byte
(umlauts, spaces) yields a value whose negative verdict is
indistinguishable from a legitimate clean finding — extraction
failure maps to could-not-verify (fail-open or WARN per the
guard's error direction), never to a pass.
A guard that shells out to git against a working copy uses
`--no-optional-locks`: a plain `git status` REWRITES the index
(measured 2026-08-10), so an unflagged read-shaped call takes
index.lock and mutates shared state on every evaluation — the same
shared-index hazard that forbids `git add` for dispatched writers,
arriving through a command that reads as read-only. And a guard
`--test` fixture that runs `git commit` pins
`-c core.hooksPath=/nonexistent` (plus `--no-verify`): fixture repos
inherit the machine's GLOBAL core.hooksPath, so an unpinned fixture
silently runs the operator's real hook battery inside the tempdir.
Pinning hooksPath controls ONE of the two paths: because
core.hooksPath REPLACES `.git/hooks`, a dispatcher-style hook
commonly CHAINS back into `.git/hooks/<name>` so repo-local hooks
survive — so a fixture that swaps hook versions must clear that
file too. Measured 2026-08-10: an old-vs-new proof left a copy of
the NEW hook in `.git/hooks/pre-commit`, and the OLD side emitted
the new lane's message — a vacuous green wearing a red costume,
which is the harder direction to notice because the expected
result had arrived.

Environment binding (as-of 2026-07-18, Claude Code hooks): a subagent
context is marked by the presence of a non-empty `agent_id` field in the
hook input JSON; the main session has none — confirmed live in a
subagent context as of 2026-07-28 (observed, not merely bite-tested).
If a harness change removes
the field, the guards silently treat everything as the main session
(fail-open) — the --test bite-tests registered in the machine-bootstrap
doctor are the tripwire for that.
"""
from __future__ import annotations

import json
import sys


def is_subagent(payload: dict) -> bool:
    """True when the hook input comes from a subagent context."""
    return bool(payload.get("agent_id"))


# The 2026-08-11 incident (BACKLOG): a command chained `printf >>
# msg.txt && git commit && git push` was denied WHOLE by
# push-claim-reminder's fused-push lane. The deny text explained the
# push rule correctly and said nothing about the two earlier links —
# so the session re-ran the commit believing the trailer had been
# appended, and only the repo's own commit-msg hook caught it. Fixed
# text, one copy, so every Bash deny inherits it at once.
_CHAIN_NOTE = (
    "Nothing in this command ran — including any earlier links "
    "that chained into the denied one. Re-check their effects before "
    "assuming them."
)


def _has_chain_operator(cmd: str) -> bool:
    """True iff `cmd` contains a shell chaining operator (`&&`, `||`,
    `;`, or a bare newline) OUTSIDE quotes.

    A conservative scan, not a shell parser: it tracks single/double
    quote state and backslash escapes character by character, and on
    any doubt — an unbalanced quote left open at end of string — it
    returns True. The failure direction is toward telling the reader
    more, never less: a docstring false-fire probe elsewhere in this
    repo that instead bailed SILENT on an odd apostrophe count proved
    nothing, which is the shape this function is built not to repeat.
    Over-firing inside a command substitution or a heredoc body is
    accepted residue — the sentence is harmless where it does not
    strictly apply, unlike its silent omission."""
    quote: str | None = None
    i, n = 0, len(cmd)
    while i < n:
        c = cmd[i]
        if quote == "'":
            if c == "'":
                quote = None
            i += 1
            continue
        if quote == '"':
            if c == "\\" and i + 1 < n:
                i += 2
                continue
            if c == '"':
                quote = None
            i += 1
            continue
        # unquoted
        if c in ("'", '"'):
            quote = c
            i += 1
            continue
        if c == "\\" and i + 1 < n:
            i += 2
            continue
        if c == "\n" or c == ";":
            return True
        if c == "&" and cmd[i:i + 2] == "&&":
            return True
        if c == "|" and cmd[i:i + 2] == "||":
            return True
        i += 1
    if quote is not None:
        return True  # unbalanced quote: could not determine -> emit
    return False


def _deny_payload(reason: str, source: str = "dispatch-guards",
                  payload: dict | None = None,
                  event: str = "PreToolUse") -> dict:
    """Build the deny JSON. Source-tagged and dual-field by design:
    permissionDecisionReason reaches the MODEL, systemMessage the user's
    UI — a deny carrying only one of them leaves the other audience with
    the harness's bare "Hook PreToolUse:<tool> denied this tool", which
    two sessions misattributed to a Claude Code permission bug (live
    finding 2026-07-30).

    Why the tag is load-bearing: CC builds the denial with the hook's
    identity (decisionReason.hookName/hookSource) but does not persist it
    to the transcript, so a guard fire is not attributable after the fact
    unless the guard names itself. The transcript's toolDenialKind is NOT
    the missing discriminator — the client documents "permission-rule" as
    covering hooks (verified in the shipped binary, 2.1.220), so it is
    working as designed. This tag is the only self-identification a guard
    fire gets.

    payload, when it carries a Bash `tool_input.command` containing a
    chaining operator, gets `_CHAIN_NOTE` appended to reason (never
    replacing or reordering the lane's own text) — the single render
    site every Bash deny lane passes through, so the note ships without
    a per-hook copy to drift. No payload, or a command with no chaining
    operator, leaves reason untouched.

    event is the hookEventName the payload carries (default
    "PreToolUse", the event of every caller that exists; see fire())."""
    cmd = (payload or {}).get("tool_input", {}).get("command")
    if isinstance(cmd, str) and _has_chain_operator(cmd):
        reason = f"{reason} {_CHAIN_NOTE}"
    tagged = f"[{source}] {reason}"
    return {
        "systemMessage": tagged,
        "hookSpecificOutput": {
            "hookEventName": event,
            "permissionDecision": "deny",
            "permissionDecisionReason": tagged,
        },
    }


def deny(reason: str, source: str = "dispatch-guards",
         payload: dict | None = None) -> None:
    """Emit a clean PreToolUse deny (exit-0 JSON) and exit.

    Logs the fire FIRST. A hard deny is a fire, and the fire-rate
    review counts denies alongside asks and warns — this was the one
    exit that wrote nothing, so every lane calling it directly was
    invisible to the very log the review reads, while the same
    guard's fire()-routed lanes appeared normally. Measured on the
    shipped payload: five deny lanes had zero log entries all-time,
    against 673 for one fire()-routed lane.

    payload is optional so a caller with no hook input still denies;
    passing it is what fills session/agent/tool/shape in the record,
    and is also what lets _deny_payload append the chained-command
    note when the denied command warrants it."""
    fire_log(source, "deny", reason, payload)
    print(json.dumps(_deny_payload(reason, source, payload)))
    sys.exit(0)


def ask(reason: str, source: str = "dispatch-guards",
        payload: dict | None = None,
        updated_input: dict | None = None) -> None:
    """Emit an 'ask' payload (force the permission dialog) and exit 0.
    `updated_input` repairs the call the dialog asks about: one output
    carries both, because a rewrite emitted alone skips the dialog.

    reason is duplicated as systemMessage: the dialog does not visibly
    render permissionDecisionReason (live finding 2026-07-18, see
    _restrict_common.ask). Logged to the fire log (an ask is a fire —
    the fire-rate review counts dialogs too)."""
    fire_log(source, "ask", reason, payload)
    print(json.dumps({
        "systemMessage": reason,
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": reason,
            **({"updatedInput": updated_input} if updated_input else {}),
        }
    }))
    sys.exit(0)


# ── Fire log + guard modes (harvest 2026-08-06, dev-notes) ───────────────
# Every guard fire — deny, ask, warn, block — appends one JSONL line.
# Consumers: the fire-rate review (corpus Calibration: a guard firing on
# legitimate work trains the override reflex — the log is the instrument
# that makes fire rates countable instead of remembered) and warn→deny
# promotion decisions for staged lanes. Data home OUTSIDE any repo,
# mirroring dispatch-log.py.
_REASON_MAX = 300


def fire_log_path():
    from pathlib import Path
    if env := os.environ.get("CLAUDE_DISPATCH_GUARDS_FIRELOG"):
        return Path(env).expanduser()
    xdg = os.environ.get("XDG_DATA_HOME") or "~/.local/share"
    return Path(xdg).expanduser() / "claude" / "dispatch-guards-fires.jsonl"


def fire_log(source: str, mode: str, reason: str,
             payload: dict | None = None) -> None:
    """Append one fire record. Fail-open on every error — logging must
    never brick a call, and a fire that goes unlogged still fires."""
    try:
        from datetime import datetime, timezone
        payload = payload or {}
        rec = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "guard": source.rsplit("/", 1)[-1],
            "mode": mode,
            "session_id": payload.get("session_id"),
            "agent_id": payload.get("agent_id"),
            "tool_name": payload.get("tool_name"),
            "shape": command_shape(payload),
            "reason": reason[:_REASON_MAX],
        }
        pfad = fire_log_path()
        pfad.parent.mkdir(parents=True, exist_ok=True)
        with pfad.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def guard_mode(source: str, default: str = "deny") -> str:
    """Effective mode for a guard's deny lane: site policy `guard_modes`
    keyed by guard name (the source tag's last segment), else the
    guard's own shipped default. Modes: deny | warn | off. A malformed
    value falls back to the default (fail toward the shipped behavior,
    not toward silence)."""
    modes = policy().get("guard_modes")
    if not isinstance(modes, dict):
        return default
    v = modes.get(source.rsplit("/", 1)[-1], default)
    return v if v in ("deny", "warn", "off") else default


def fire(reason: str, source: str = "dispatch-guards",
         payload: dict | None = None, default_mode: str = "deny",
         event: str = "PreToolUse") -> None:
    """Mode-aware deny: the single exit for every deny lane.

    deny → the standard deny JSON (exit). warn → additionalContext
    "WARN (staging…)" (exit) — the lane is visible and logged but does
    not block; how staged lanes earn promotion: dev-notes harvest note.
    off → logged, silent (exit). Every mode logs to the fire log
    first, so a staged lane's false-fire rate is countable before it
    ever denies real work.

    event (dg-10) is the hookEventName both emitting branches write.
    It defaults to "PreToolUse" because every caller that exists is a
    PreToolUse lane, so no existing call moves; a Stop, SubagentStop
    or PostToolUse lane passes its own event. Verb: none changes —
    this is plumbing under the existing lanes. RECORDED LIMIT: that
    the harness requires a matching hookEventName for the injection
    to be delivered is a convention, not a measured harness
    behaviour; a session tightening this should measure it rather
    than inherit it."""
    mode = guard_mode(source, default_mode)
    fire_log(source, mode, reason, payload)
    if mode == "deny":
        print(json.dumps(_deny_payload(reason, source, payload, event)))
    elif mode == "warn":
        print(json.dumps({
            "systemMessage": f"[{source}] WARN (staging): {reason}",
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": (
                    f"[{source}] WARN — staging mode, this lane would "
                    f"DENY: {reason}"),
            }
        }))
    sys.exit(0)


# ── Policy (mechanism/policy split) ──────────────────────────────────────
# The plugin ships generic defaults; site policy is merged from
# $CLAUDE_DISPATCH_GUARDS_CONFIG, else ~/.claude/dispatch-guards.json.
# Fail-open: an unreadable config yields the defaults.
import os

_DEFAULTS: dict = {
    "models": ["sonnet", "opus", "haiku", "fable"],
    "deny_models": [],
    "ask_models": [],
    "discipline_doc": None,
    "max_message_chars": 8000,
    "guard_modes": {},
    "push_claim_exempt": [],
}
_POLICY_CACHE: dict | None = None
_POLICY_META: dict | None = None


def policy() -> dict:
    global _POLICY_CACHE, _POLICY_META
    if _POLICY_CACHE is None:
        cfg = dict(_DEFAULTS)
        pfad = os.environ.get("CLAUDE_DISPATCH_GUARDS_CONFIG") or os.path.expanduser(
            "~/.claude/dispatch-guards.json")
        read_ok = False
        try:
            with open(pfad, encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                cfg.update({k: loaded[k] for k in _DEFAULTS if k in loaded})
            read_ok = True
        except (OSError, json.JSONDecodeError, ValueError):
            pass  # fail-open: defaults
        _POLICY_CACHE = cfg
        _POLICY_META = {"path": pfad, "read": read_ok}
    return _POLICY_CACHE


def _policy_meta() -> dict:
    """Path consulted and whether it was successfully read — a side
    effect of policy()'s own (sole) config read, never a second open().
    Doctor's only consumer; guards have no use for it."""
    policy()
    return _POLICY_META


def _reset_policy_cache() -> None:
    """Test helper: forget the cached config (used by --test bite-tests)."""
    global _POLICY_CACHE, _POLICY_META
    _POLICY_CACHE = None
    _POLICY_META = None


def doc_ref(section: str) -> str:
    """A citable pointer into the site's discipline doc, or generic
    wording. `section` is a heading of the dispatch skill."""
    doc = policy().get("discipline_doc")
    return f'{doc}, "{section}"' if doc else "your dispatch discipline"


# ── Which session is this ────────────────────────────────────────────────
def remote_session_ids(payload: dict) -> list:
    """The ids this session writes into `Claude-Session:` trailers,
    newest last. They are not the hook input's session_id: the harness
    records each one as a `remote_session_change` attachment in the
    transcript, and a resumed session has several (as of 2026-12-14).
    Empty when none is known."""
    ids = []
    try:
        with open(payload.get("transcript_path") or "", "rb") as f:
            for line in f:
                if b'"remote_session_change"' not in line:
                    continue
                try:
                    a = json.loads(line).get("attachment")
                except (ValueError, AttributeError):
                    continue
                if isinstance(a, dict) and \
                        a.get("type") == "remote_session_change":
                    ids.append(str(a.get("url") or "").rstrip("/")
                               .rsplit("/", 1)[-1])
    except OSError:
        pass
    if not ids:
        ids.append(os.environ.get("CLAUDE_CODE_BRIDGE_SESSION_ID") or "")
    return [i for i in ids if i]


# ── Command shape + push detection ───────────────────────────────────────
import re     # noqa: E402
import shlex  # noqa: E402

_SHAPE_MAX = 120
# A safe word: lowercase verb-ish, no separators, no case mixing. Values
# and secrets (URLs, tokens, paths, messages) fail it by construction.
_SHAPE_WORD = re.compile(r"^[a-z][a-z0-9-]*$")
_SHAPE_LONG_FLAG = re.compile(r"^--[a-z][a-z0-9-]*$")
_SHAPE_SEPS = frozenset({"&&", "||", ";", "|", "&", "(", ")", "{", "}"})


def command_shape(payload: dict) -> str | None:
    """A secret-free discriminator for WHAT a guard fired on.

    The fire log's `reason` is CONSTANT per lane, so a reviewer
    counting fires cannot separate a false fire from a true one. The
    `--push` false fire (a `git remote set-url --push` config write
    denied as a push) logged identically to a real push from the day
    its arm was minted, and was found by accident rather than from the
    log — the instrument for the warn→deny promotion criterion could
    not answer the question the criterion asks. This field is the
    missing half.

    Operands carry the secrets — tokens in URLs, `-p<password>`,
    commit messages, paths — so the shape keeps only VERBS and FLAGS.
    Per command-position invocation: the command's basename, up to two
    following subcommand words, and its flags — long flags with any
    `=value` stripped, short flags reduced to their letter, because a
    short flag can carry its value attached (`-p<password>`) in a form
    that passes any looks-like-a-flag pattern. Words stop at the first
    flag, since what follows a flag is its value. Anything failing the
    safe-word pattern degrades to `?` rather than being emitted. So
    `git remote set-url --push origin https://tok@host/r.git` reduces
    to `git remote set-url --push`, `git commit -m "<message>"` to
    `git commit -m`, and `SECRET=x curl -H "<auth>" <url>` to
    `? curl -H`.

    Dispatch tools report their routing fields instead (both
    non-secret and the discriminator that matters for a model gate).
    Every other tool returns None: adding a shape for Write/Edit or
    SendMessage means deciding what of a path or a message body is
    safe, which no evidence yet demands.
    """
    tool = payload.get("tool_name")
    tool_input = payload.get("tool_input") or {}
    if tool in ("Agent", "Task", "Workflow"):
        bits = [str(tool_input.get(k)) for k in ("subagent_type", "model")
                if tool_input.get(k)]
        return " ".join(bits)[:_SHAPE_MAX] or None
    if tool != "Bash":
        return None
    try:
        tokens = shlex.split(tool_input.get("command", "") or "")
    except ValueError:
        return None

    shape: list = []
    at_cmd, words = True, 0
    for t in tokens:
        if t in _SHAPE_SEPS or t.endswith(";"):
            shape.append(";")
            at_cmd, words = True, 0
            continue
        if at_cmd:
            name = os.path.basename(t)
            shape.append(name if _SHAPE_WORD.match(name) else "?")
            at_cmd, words = False, 0
            continue
        if t.startswith("--"):
            flag = t.split("=", 1)[0]
            shape.append(flag if _SHAPE_LONG_FLAG.match(flag) else "--?")
            words = 99          # what follows a flag is its VALUE
        elif t.startswith("-"):
            # A SHORT flag can carry its value attached and unseparated
            # (`-p<password>`, `-uroot`), and that form passes any
            # "looks like a flag" pattern — the leak this keeps out.
            # Only the letter survives; one character cannot be a secret.
            shape.append(f"-{t[1]}" if t[1:2].isalnum() else "-?")
            words = 99
        elif words < 2 and _SHAPE_WORD.match(t):
            shape.append(t)
            words += 1
        else:
            words = 99          # first operand ends the subcommand run
    return " ".join(shape)[:_SHAPE_MAX] or None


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


def _push_in_tokens(tokens: list) -> bool:
    """The argv-position predicate, in ONE home: a `git`/`gh` token plus
    a standalone `push` (or `--push`) token, minus the two exemptions.
    Both callers of it — the shlex path and the parse-failure path —
    share this scan so the token rule cannot grow two copies that drift
    apart. Contract is on ARGV POSITION, so it holds for any tokenizer
    that yields argv-shaped words."""
    if not any(t in ("git", "gh") for t in tokens):
        return False
    prev = ""
    seen_remote = False
    for t in tokens:
        if t == "remote":
            seen_remote = True
        if t == "push" and prev != "stash":
            return True
        if t == "--push" and not seen_remote:
            return True
        prev = t
    return False


def is_push_command(cmd: str) -> bool:
    """True iff the command actually invokes a push: a `git`/`gh` token
    plus a standalone `push` (or `--push`) token, split with shlex so
    QUOTED text — commit messages, quoted paths — never matches. The
    2026-08-01 false-fire class: a standing commit-message line ("rides
    the next code push") fired the reminder on every commit of a repo,
    and the same substring match would false-DENY a subagent's commit —
    a deny on legitimate work trains the override reflex.

    Two exemptions, each a token that reads as a push and is not one:

    - a `push` directly after `stash` — the purely-local `git stash push`.
    - a `--push` anywhere after a `remote` token — `git remote set-url
      --push` is a CONFIG WRITE, not a push. The `--push` arm exists for
      `gh pr create --push`; its only other real git referent is that
      set-url form, so before the exemption the arm denied a subagent's
      config write with a push-discipline message, and reminded the main
      session of a claim check for a command that publishes nothing.
      (What that command DOES warrant — it rewrites the shared config
      from a worktree — is the worktree skill's subject.) Scoped to the
      token, not the command: `git remote set-url --push … && git push`
      still matches on the later bare `push`.

    Unparseable quoting does NOT change the verdict class. An
    unbalanced apostrophe — in a commit message, in a heredoc body —
    makes shlex raise, and the command is then re-tokenized on
    WHITESPACE and put through the SAME argv-position predicate
    (_push_in_tokens), exemptions included. It is never substring
    matched: the old fallback turned a parse failure into a weaker
    matcher whose false fires were invisible to author and subject
    alike. The 2026-08-10 class it closes: `git commit -F -` with a
    heredoc body carrying both an apostrophe and the word pre-push was
    DENIED, because the apostrophe raised and the substring fallback
    then matched the literal pre-push (a hyphen is a word boundary to
    the regex, but is not a token break). Whitespace tokens keep their
    quote characters attached, so on that path a quoted word matches
    only when it would have matched bare.

    Scope (2026-12-20, hook review: two of five sampled denies hit
    text that only MENTIONED a push): heredoc BODIES are stripped first
    (text being written, the opener line kept), and the git/gh token
    and the push token must stand in ONE command of the chain —
    `git commit -qm x; echo push` is no push. Commands split at
    `; & | ( )` and newlines, on both paths.

    Accepted residue: unquoted standalone `push` words in the git
    command itself (`git log --grep push`) still match on both paths;
    deliberate obfuscation stays the session-cut check's net."""
    cmd = strip_heredoc_bodies(cmd)
    try:
        lex = shlex.shlex(cmd, posix=True, punctuation_chars=";&|()\n")
        lex.whitespace = " \t\r"
        lex.whitespace_split = True
        lex.commenters = ""
        tokens = list(lex)
    except ValueError:
        tokens = re.findall(r"[;&|()\n]+|[^\s;&|()]+", cmd)
    command: list = []
    for t in tokens + [";"]:
        if re.fullmatch(r"[;&|()\n]+", t):
            if _push_in_tokens(command):
                return True
            command = []
        else:
            command.append(t)
    return False


# ── Doctor (self-diagnosis; build dg-38) ──────────────────────────────────
# `python3 _dispatch_common.py --doctor` reports the three OPTIONAL site
# surfaces — site policy, the readiness register, the routing site
# overlay — so a fresh install reads as unconfigured-and-working rather
# than silently configured-with-someone-else's-bindings. Exit 0 always:
# this REPORTS, it never gates.


def _doctor_format_value(key: str, value) -> str:
    if key == "guard_modes":
        if not value:
            return "none overridden"
        return ", ".join(f"{g}: {m}" for g, m in sorted(value.items()))
    return repr(value)


def _doctor_site_policy() -> list:
    """Site policy surface. Reuses policy()'s own (sole) config read via
    _policy_meta() — no second open() of the config file."""
    meta = _policy_meta()
    cfg = policy()
    out = [
        "Site policy (dispatch-guards.json)",
        f"  path consulted: {meta['path']}",
    ]
    if not meta["read"]:
        out.append("  config file: not read (absent or unreadable)")
        out.append("  shipped defaults active:")
        for k in _DEFAULTS:
            out.append(f"    {k}: {_doctor_format_value(k, cfg[k])}")
    else:
        out.append("  config file: read")
        for k in _DEFAULTS:
            tag = "overridden" if cfg[k] != _DEFAULTS[k] else "default"
            out.append(f"    {k}: {_doctor_format_value(k, cfg[k])} ({tag})")
    return out


def _doctor_register() -> list:
    """Readiness register surface: whether the class register the
    dispatch skill points at exists."""
    out = ["Tier-readiness register (readiness.json)"]
    pfad = os.path.expanduser("~/.claude/readiness.json")
    out.append(f"  path consulted: {pfad}")
    if os.path.isfile(pfad):
        out.append("  register file: present")
    else:
        out.append("  register file: absent")
        out.append("  no certified classes — cheap-tier certification "
                    "unavailable, dispatches still run")
    return out


def _doctor_routing_overlay() -> list:
    """Routing site-overlay surface: whether routing.md's own
    `## Site overlay` section is present in THIS installed payload —
    resolved next to this file, never the caller's cwd, since hooks run
    from the installed plugin cache."""
    here = os.path.dirname(os.path.realpath(__file__))
    routing_path = os.path.normpath(os.path.join(
        here, "..", "skills", "dispatch", "references", "routing.md"))
    template_path = os.path.normpath(os.path.join(
        here, "..", "skills", "dispatch", "references",
        "routing-overlay-template.md"))
    out = ["Routing site overlay (dispatch skill references/routing.md)",
           f"  file consulted: {routing_path}"]
    try:
        with open(routing_path, encoding="utf-8") as f:
            present = "## Site overlay" in f.read()
    except OSError:
        out.append("  routing.md: not readable")
        present = None
    if present is True:
        out.append("  site-overlay section: present")
    elif present is False:
        out.append("  site-overlay section: absent — portable tier-role "
                    "rules only, no concrete lineup")
    out.append(f"  fill in your own bindings via: {template_path}")
    return out


def run_doctor() -> int:
    lines: list = []
    lines += _doctor_site_policy()
    lines.append("")
    lines += _doctor_register()
    lines.append("")
    lines += _doctor_routing_overlay()
    print("\n".join(lines))
    return 0



# ── Standing rules for agents (moved here from agent-model-gate,
# 2026-12-24): the gate records each dispatch, standing-rules-start.py
# delivers the rules at SubagentStart. ──

# The generic types that can write; the standing rules go to these.
RULED_TYPES = {"general-purpose", "claude", None, ""}
_RULES_PATH = os.path.normpath(os.path.join(
    os.path.dirname(os.path.realpath(__file__)),
    "..", "skills", "dispatch", "references", "agent-rules.md"))
_AGENTS_KEEP = 200


def standing_rules(payload: dict, name: str) -> str | None:
    """references/agent-rules.md with its placeholders filled, or
    None when the file cannot be read. Read at fire time, so the text
    has one home."""
    try:
        with open(_RULES_PATH, encoding="utf-8") as f:
            text = f.read().strip()
    except OSError:
        return None
    ids = remote_session_ids(payload)
    trailer = (f"and `Claude-Session: https://claude.ai/code/{ids[-1]}`."
               if ids else "and any other trailer you were given.")
    limit = policy()["max_message_chars"]
    if not isinstance(limit, int) or limit <= 0:    # as the payload gate
        limit = _DEFAULTS["max_message_chars"]
    return (text.replace("{max_chars}", f"{limit:,}")
            .replace("{agent_name}", name)
            .replace("{session_trailer}", trailer))


def agents_path() -> str:
    """Where the gate records name -> subagent_type per session. Under
    XDG state, never ~/.claude/ (every write there asks)."""
    if p := os.environ.get("CLAUDE_DISPATCH_GUARDS_AGENTS"):
        return p
    state = os.environ.get("XDG_STATE_HOME") or os.path.expanduser(
        "~/.local/state")
    return os.path.join(state, "claude", "dispatch-guards-agents.json")


def _read_agents() -> dict:
    try:
        with open(agents_path(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _update_agents(change) -> None:
    """Read-modify-write the record under an exclusive lock, so
    parallel dispatches in one message do not overwrite each other.
    Never raises."""
    try:
        import fcntl
        path = agents_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            d = _read_agents()
            types = d.get("types") if isinstance(d.get("types"), dict) else {}
            given = d.get("given") if isinstance(d.get("given"), list) else []
            change(types, given)
            out = {"types": dict(list(types.items())[-_AGENTS_KEEP:]),
                   "given": given[-_AGENTS_KEEP:]}
            tmp = f"{path}.{os.getpid()}.tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(out, f)
            os.replace(tmp, path)
    except (OSError, ValueError, ImportError):
        pass


def record_agent(payload: dict, name, subagent_type) -> None:
    """Note a dispatch's name and type, so SubagentStart (whose input
    carries a named agent's NAME as agent_type, never its type) can tell
    a writing agent from a read-only one. Keyed by name alone: whether
    SubagentStart sees the dispatcher's session_id is unprobed, and a
    `<model>-<slug>` name rarely repeats. A re-recorded name moves to
    the end, so the cut drops the oldest. Never fails the gate."""
    if not isinstance(name, str) or not name:
        return

    def change(types, given):
        types.pop(name, None)
        types[name] = subagent_type or ""
    _update_agents(change)


def ruled_agent(payload: dict) -> bool:
    """True when the agent starting now gets the standing rules: an
    unnamed generic agent (agent_type is its type), or a named one the
    gate recorded as a generic writing type. A name with no record gets
    them too: a missed rule costs more than one read-only agent reading
    rules it will not need."""
    agent_type = payload.get("agent_type") or ""
    if agent_type in RULED_TYPES:
        return True
    types = _read_agents().get("types") or {}
    return agent_type not in types or types[agent_type] in RULED_TYPES


def first_start(payload: dict) -> bool:
    """True the first time an agent_id starts; a SendMessage resume
    fires SubagentStart again (probe log 2026-12-24: the same agent_id
    twice), and the rules from the first start are still in context."""
    agent_id = payload.get("agent_id")
    if not agent_id:
        return True
    seen = []

    def change(types, given):
        seen.append(agent_id in given)
        if agent_id not in given:
            given.append(agent_id)
    _update_agents(change)
    return not (seen and seen[0])

if __name__ == "__main__" and "--doctor" in sys.argv:
    sys.exit(run_doctor())


if __name__ == "__main__" and "--test" in sys.argv:
    # Bite-test for the shared machinery itself (fire log, guard modes,
    # fire() routing). The per-guard files test their own lanes; this
    # block owns what they all share. Auto-discovered by the doctor's
    # content-based "--test" scan like every guard file.
    import contextlib
    import io
    import tempfile
    from pathlib import Path

    os.environ["CLAUDE_DISPATCH_GUARDS_CONFIG"] = "/nonexistent"
    _reset_policy_cache()

    with tempfile.TemporaryDirectory() as td:
        os.environ["CLAUDE_DISPATCH_GUARDS_FIRELOG"] = td + "/f/fires.jsonl"

        # ── guard_mode: defaults, site override, malformed values ──
        assert guard_mode("dispatch-guards/x") == "deny"
        assert guard_mode("dispatch-guards/x", default="warn") == "warn"
        with tempfile.NamedTemporaryFile("w", suffix=".json",
                                         delete=False, dir=td) as tf:
            tf.write('{"guard_modes": {"warn-gate": "warn",'
                     ' "push-gate": "bogus", "x-gate": "off"}}')
            cfg = tf.name
        os.environ["CLAUDE_DISPATCH_GUARDS_CONFIG"] = cfg
        _reset_policy_cache()
        assert guard_mode("dispatch-guards/warn-gate") == "warn"
        assert guard_mode("dispatch-guards/x-gate") == "off"
        # malformed value → shipped default, never silence
        assert guard_mode("dispatch-guards/push-gate") == "deny"
        assert guard_mode("dispatch-guards/unlisted") == "deny"

        # ── fire(): deny / warn / off routing, each logged ──
        def run_fire(default_mode="deny", source="dispatch-guards/warn-gate"):
            buf = io.StringIO()
            code = None
            with contextlib.redirect_stdout(buf):
                try:
                    fire("R" * 400, source=source,
                         payload={"session_id": "s1", "agent_id": "a1",
                                  "tool_name": "Bash"},
                         default_mode=default_mode)
                except SystemExit as e:
                    code = e.code
            return code, buf.getvalue()

        code, out = run_fire()  # warn-gate is warn per config above
        assert code == 0
        j = json.loads(out)
        assert "additionalContext" in j["hookSpecificOutput"], j
        assert "would DENY" in j["hookSpecificOutput"]["additionalContext"]
        assert "permissionDecision" not in j["hookSpecificOutput"]

        code, out = run_fire(source="dispatch-guards/unlisted")  # deny
        assert code == 0
        j = json.loads(out)
        assert j["hookSpecificOutput"]["permissionDecision"] == "deny"
        assert j["systemMessage"].startswith("[dispatch-guards/unlisted]")

        code, out = run_fire(source="dispatch-guards/x-gate")  # off
        assert code == 0 and out == "", (code, repr(out))

        # ── fire(event=...): the emitted hookEventName follows the
        # caller's event in BOTH the warn and the deny branch, and the
        # default stays PreToolUse (dg-10). Each branch is a pair: the
        # named event arrives, and the unnamed call still says
        # PreToolUse. The warn/deny sources are the config's own
        # (warn-gate = warn, unlisted = deny), so no mode is rebound.
        # (own fire log, so the five-line log assertion below stays
        # about the fires it counts)
        _main_log = os.environ["CLAUDE_DISPATCH_GUARDS_FIRELOG"]

        def run_fire_event(source, **kw):
            os.environ["CLAUDE_DISPATCH_GUARDS_FIRELOG"] = td + "/ev.jsonl"
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                try:
                    fire("R", source=source, payload={"session_id": "s1"},
                         **kw)
                except SystemExit as e:
                    assert e.code == 0
            os.environ["CLAUDE_DISPATCH_GUARDS_FIRELOG"] = _main_log
            return json.loads(buf.getvalue())["hookSpecificOutput"]

        for _src, _kind in (("dispatch-guards/warn-gate", "warn"),
                            ("dispatch-guards/unlisted", "deny")):
            _named = run_fire_event(_src, event="Stop")
            assert _named["hookEventName"] == "Stop", (_kind, _named)
            _dflt = run_fire_event(_src)
            assert _dflt["hookEventName"] == "PreToolUse", (_kind, _dflt)
        # the warn branch really was the warn branch, the deny the deny
        assert "additionalContext" in run_fire_event(
            "dispatch-guards/warn-gate", event="Stop")
        assert run_fire_event("dispatch-guards/unlisted",
                              event="Stop")["permissionDecision"] == "deny"

        # ── ask(): logged and emitting the dialog payload ──
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                ask("dialog?", source="dispatch-guards/model-gate",
                    payload={"session_id": "s2", "tool_name": "Agent"})
            except SystemExit as e:
                assert e.code == 0
        j = json.loads(buf.getvalue())
        assert j["hookSpecificOutput"]["permissionDecision"] == "ask"

        # ── deny(): a HARD deny is a fire and must reach the log ──
        # The fire-rate review reads the log; a lane that denies
        # without logging is invisible to it while its fire()-routed
        # siblings appear normally. Expectation from the log's own
        # declared contract ("Every guard fire — deny, ask, warn,
        # block — appends one JSONL line"), which deny() did not meet.
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                deny("hard no", source="dispatch-guards/some-gate",
                     payload={"session_id": "s3", "tool_name": "Agent",
                              "agent_id": "a9"})
            except SystemExit as e:
                assert e.code == 0
        j = json.loads(buf.getvalue())
        assert j["hookSpecificOutput"]["permissionDecision"] == "deny"

        # ── the log: one line per fire, fields + truncation ──
        lines = [json.loads(ln) for ln in
                 Path(td + "/f/fires.jsonl").read_text().splitlines()]
        assert len(lines) == 5, len(lines)
        modes = [ln["mode"] for ln in lines]
        assert modes == ["warn", "deny", "off", "ask", "deny"], modes
        assert lines[4]["guard"] == "some-gate"
        assert lines[4]["session_id"] == "s3"
        assert lines[4]["agent_id"] == "a9"
        assert lines[0]["guard"] == "warn-gate"
        assert lines[0]["agent_id"] == "a1"
        assert len(lines[0]["reason"]) == _REASON_MAX  # truncated
        assert lines[3]["guard"] == "model-gate"
        assert lines[3]["session_id"] == "s2"

        # ── fail-open: unwritable log path never raises or blocks ──
        os.environ["CLAUDE_DISPATCH_GUARDS_FIRELOG"] = "/proc/nope/f.jsonl"
        fire_log("dispatch-guards/x", "deny", "r", {})  # must not raise
        code, out = run_fire(source="dispatch-guards/unlisted")
        assert code == 0 and "deny" in out  # fire still denies unlogged

        del os.environ["CLAUDE_DISPATCH_GUARDS_FIRELOG"]
        os.environ["CLAUDE_DISPATCH_GUARDS_CONFIG"] = "/nonexistent"
        _reset_policy_cache()

    # ── command_shape: the discriminator, and the secrets it must not
    # carry. Expectations derived from what the fire-rate review needs
    # to ANSWER (which arm fired) and from what the log must never
    # become (a plaintext secret store) — not from the implementation.
    def S(cmd, tool="Bash"):
        return command_shape({"tool_name": tool,
                              "tool_input": {"command": cmd}})

    # (i) THE motivating case: the two records that were identical
    poison = "git remote set-url --push origin https://tok@host/r.git"
    assert S(poison) == "git remote set-url --push", S(poison)
    assert S("git push origin main") != S(poison)
    assert S("gh pr create --push") == "gh pr create --push"
    # (ii) operands dropped, flags kept, `=value` stripped
    assert S("git commit -m 'a long secret message'") == "git commit -m"
    assert S("git config --unset-all remote.origin.pushurl") == \
        "git config --unset-all"
    assert S("curl --header=Authorization:Bearer-xyz https://h/p") == \
        "curl --header"
    # (iii) SECRETS NEVER SURVIVE — the load-bearing claim, one case
    # per carrier shape. Each string below must be absent from the
    # shape entirely.
    for cmd, secret in [
        (poison, "tok"),
        ("git commit -m 'password is hunter2'", "hunter2"),
        ("mysql -phunter2 -u root", "hunter2"),
        ("curl -H 'Authorization: Bearer sk-abc123' https://h", "sk-abc123"),
        ("curl https://user:pw@host/path", "pw"),
        ("SECRET=abc123 git push", "abc123"),
        ("aws s3 cp /home/g/private/keys.txt s3://b", "keys"),
        ("git clone https://x-token:ghp_AAA@github.com/o/r", "ghp_AAA"),
        ("echo 'ssh-rsa AAAAB3Nza' >> ~/.ssh/authorized_keys", "AAAAB3Nza"),
    ]:
        got = S(cmd) or ""
        assert secret not in got, f"LEAK: {secret!r} survived in {got!r}"
    # (iii-b) PROPERTY, stronger than any case list: every emitted
    # token is a separator, a degraded marker, a safe word, or a
    # normalized flag. A secret can therefore only survive by BEING
    # one of those — which the case list above pins separately.
    _ok = {";", "?", "-?", "--?"}
    for cmd in [
        poison, "mysql -phunter2 -u root", "SECRET=abc123 git push",
        "curl -H 'Bearer sk-AAA' https://u:pw@h/p?t=SEKRET#frag",
        "psql 'postgres://u:p@h:5432/db' -c 'SELECT 1'",
        "docker run -e API_KEY=sk-XYZ img:tag /bin/sh -c 'echo $X'",
        "ssh -i ~/.ssh/id_ed25519 deploy@10.0.0.1 'sudo rm -rf /srv'",
        "openssl enc -aes-256-cbc -k Passw0rd! -in a -out b",
        "git -c http.extraHeader='Authorization: Basic QUJD' push",
        "find / -name '*.pem' -exec cat {} \\;",
        "printf '%s' \"$TOKEN\" | gh auth login --with-token",
    ]:
        for tok in (S(cmd) or "").split():
            assert (tok in _ok or _SHAPE_WORD.match(tok)
                    or _SHAPE_LONG_FLAG.match(tok)
                    or (len(tok) == 2 and tok[0] == "-"
                        and tok[1].isalnum())), \
                f"unconstrained token {tok!r} from {cmd!r}"
    # (iv) command position hardened: env prefixes and paths
    assert S("SECRET=abc123 git push").startswith("?")
    assert S("/usr/local/bin/git push") == "git push"      # basename
    # (v) sequencing preserved, so a fused command stays readable
    assert S("git commit -m x && git push") == "git commit -m ; git push"
    # (vi) non-Bash: dispatch tools report routing, others nothing
    assert command_shape({"tool_name": "Agent", "tool_input": {
        "subagent_type": "general-purpose", "model": "fable"}}) == \
        "general-purpose fable"
    assert command_shape({"tool_name": "Write",
                          "tool_input": {"file_path": "/secret/x"}}) is None
    assert command_shape({"tool_name": "SendMessage"}) is None
    # (vii) degenerate input never raises
    assert S("") is None
    assert S("git config --get x 'unterminated") is None   # unparseable
    assert command_shape({}) is None
    assert len(S("git " + " ".join(f"--flag{i}" for i in range(60))) or "") \
        <= _SHAPE_MAX

    # ── is_push_command: the verdict CLASS must not move with
    # PARSEABILITY. Expectations derived from what the guard's
    # consumers mean (does this command publish?), not from either
    # tokenizer: adding an apostrophe to a command changes how it
    # parses and must not change whether it is a push.
    P = is_push_command
    # (i) THE motivating case (2026-08-10): a commit whose heredoc body
    # carries an apostrophe AND the word pre-push. shlex raises on the
    # apostrophe; the old substring fallback then matched the literal
    # pre-push and DENIED a legitimate commit. Second line is the same
    # command minus the apostrophe — it parses, and was already False,
    # so the pair isolates the fallback as the cause.
    denied = "git commit -F - <<'EOF'\npre-push: the guard's fallback\nEOF"
    twin = "git commit -F - <<'EOF'\npre-push: the guard fallback\nEOF"
    assert not P(denied)
    assert not P(twin)
    assert not P("git commit -m 'the gate's false fire'")
    # (ii) the half that forbids answering a bare False on ValueError:
    # a GENUINE push wearing the same unbalanced apostrophe must still
    # be caught, or the guard opens a hole where it is load-bearing.
    assert P("echo 'it's fine' && git push")
    assert P("git push origin main # the lane's push")
    # (iii) ONE predicate, so both exemptions hold on the parse-failure
    # path exactly as on the parsed one — including the second red the
    # motivating case exposed: the old fallback's \bpush\b matched the
    # `--push` of a remote config write once an apostrophe was present.
    assert not P("git stash push -m 'wip's draft'")
    assert P("git stash push && git push # jane's")
    assert not P("git remote set-url --push origin /x # jane's")
    assert P("git remote set-url --push origin /x && git push # jane's")
    # (iv) an apostrophe cannot manufacture the git/gh token either
    assert not P("echo 'it's push time'")
    # (v) 2026-12-20: a heredoc body is text, and the git token and
    # the push token must share ONE command of the chain.
    assert not P("cat > n <<'EOF'\nrun git push later\nEOF")
    assert not P("git commit -qm x; echo push")
    assert not P("git commit -qm x; echo it's push")      # fallback path
    assert P("cat > n <<'EOF'\nbody\nEOF\ngit push")
    assert P("git commit -F - <<'EOF' && git push\nbody\nEOF")
    assert P("echo it's; git push")                       # fallback path

    print("_dispatch_common: all tests passed")
    sys.exit(0)

