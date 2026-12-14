#!/usr/bin/env python3
"""Doc-vs-mechanism drift check for this repo.

Every fact below is stated twice by design — once in a mechanism
(hooks.json, a skill directory, a hook constant) and once in prose a
human reads (README, plugin.json, the §2 report form). Duplication
that cannot be removed has to be checked, or it drifts silently: the
2026-08-06 review found the README missing a shipped guard and
plugin.json missing a shipped skill, both undetectable by any test in
the repo and both found only by reading.

This script is that reading, mechanized. It is the deliverable of
that manual pass — the pass finds the drift once, this finds it at
every run, without the reasoning that produced it.

Run: python3 tools/check-doc-drift.py
Exit codes: 0 clean, 1 drift found, 2 a check COULD NOT VERIFY (its
input was missing, unreadable, or carried no anchor to compare — the
third answer; a check that compared nothing never prints `[ok]`).
Consumers: the repo CLAUDE.md verify block, and any release.

NOT covered, deliberately: whether the prose is CORRECT, only whether
both sides name the same things. A row describing a guard wrongly
passes here and is a review question, not a computable one.
"""
from __future__ import annotations

import ast
import glob
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


class CouldNotVerify(Exception):
    """A check could not READ what it compares.

    Distinct from a finding: a finding says the two sides disagree, this
    says nothing was compared. Both are non-zero exits, because "0
    compared" printed as `[ok]` is the could-not-verify lie the
    three-answers rule forbids — the check has to NAME what is missing.
    """


def _read(*parts: str) -> str:
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def check_guards() -> list:
    """Every guard on disk is wired, and every wired guard is in the
    README table — the drift that shipped push-claim-reminder
    undocumented."""
    out = []
    wired = set()
    for event in json.loads(_read("plugin", "hooks", "hooks.json"))["hooks"].values():
        for matcher in event:
            for hook in matcher["hooks"]:
                wired.add(os.path.basename(hook["command"])[:-3])

    on_disk = {os.path.basename(p)[:-3]
               for p in glob.glob(os.path.join(ROOT, "plugin/hooks/*.py"))
               if not os.path.basename(p).startswith("_")}
    documented = set(re.findall(r"^\| `([a-z-]+)` \|",
                                _read("README.md"), re.M))

    for name in sorted(on_disk - wired):
        out.append(f"guard `{name}` exists but is not wired in hooks.json")
    for name in sorted(wired - on_disk):
        out.append(f"hooks.json wires `{name}` but no such file exists")
    for name in sorted(wired - documented):
        out.append(f"guard `{name}` is wired but missing from the README table")
    for name in sorted(documented - wired):
        out.append(f"README documents `{name}` but nothing wires it")
    return out


def check_skills() -> list:
    """Every shipped skill is named in plugin.json's description and in
    the README — the drift that shipped `executor` undocumented in
    both for three versions."""
    out = []
    skills = {os.path.basename(os.path.dirname(p))
              for p in glob.glob(os.path.join(ROOT, "plugin/skills/*/SKILL.md"))}
    description = json.loads(
        _read("plugin", ".claude-plugin", "plugin.json"))["description"]
    readme = _read("README.md")
    for name in sorted(skills):
        if name not in description:
            out.append(f"skill `{name}` ships but plugin.json's description omits it")
        if f"`{name}`" not in readme:
            out.append(f"skill `{name}` ships but the README omits it")
    return out


def check_config_schema() -> list:
    """Every policy key the guards actually read is documented in the
    README, and vice versa."""
    out = []
    common = _read("plugin", "hooks", "_dispatch_common.py")
    block = common.split("_DEFAULTS: dict = ", 1)[1]
    depth = 0
    for i, ch in enumerate(block):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                block = block[:i + 1]
                break
    keys = set(ast.literal_eval(block))
    if not keys:                      # instrument sanity: a pattern that
        out.append("check_config_schema found NO keys — parser broken, "
                   "not a clean result")
        return out
    documented = set(re.findall(r"^- `([a-z_]+)`", _read("README.md"), re.M))
    for key in sorted(keys - documented):
        out.append(f"policy key `{key}` is read by the guards but undocumented "
                   f"in the README")
    for key in sorted(documented - keys):
        out.append(f"README documents policy key `{key}` that no guard reads")
    return out


_APPEND_MARKER = "NEUE EINTRÄGE ANS DATEI-ENDE"
_LIVE_HEADING = "## Offen"
_DRAINED_HEADING = "## Abgeflossen"


def check_observations_tail() -> list:
    """An observations carrier that has a drained section ends with its
    LIVE section, and no structural section opens after the append
    marker.

    What this does NOT assert, because the two would contradict: that
    the marker is the file's last line. Appending happens at EOF, so
    entries legitimately come to sit BELOW the marker; only a `## Offen`
    or `## Abgeflossen` section opening there is a finding.

    Not a style rule — a measured failure, twice in one day and from
    opposite directions. The carrier first had `## Abgeflossen` in the
    middle while entries appended at EOF: five live entries sat under
    the drained heading and read as drained by position. Moving the
    drained section to the end inverted it: within the hour a peer
    session appended a new observation at EOF and it landed INSIDE
    `## Abgeflossen`, disposition-less, reading as already drained.

    Whoever appends writes at end-of-file — that is the invariant, and
    no convention outranks it. So the live section goes last and the
    marker names the file's end as the live list. A carrier with no
    drained section yet is skipped: it has no way to strand anything.

    Every predicate below is written against a state that was
    CONSTRUCTED and measured green under a weaker one (`--test` carries
    them all as arms; a fresh-context vet built the first four):
    the LAST drained heading decides, never the first, or a second
    drained section opened after the live one passes — and that is the
    next maintenance pass's own shape, `## Abgeflossen (Wartungs-Pass
    <date>)`, which a literal-equality test also misses; headings match
    at any level and any indentation, since one leading space made
    `startswith("## ")` skip an entire broken file; and the marker is
    sought in the last non-empty LINES rather than the last
    blank-line-delimited paragraph, which a file with no blank line
    satisfies from the top. The could-not-verify exit is a file that
    cannot be READ — the only third answer this check actually has.

    SCOPE, stated because it is narrower than the class: the
    name-keyed, non-recursive glob covers the observations carriers
    only. BACKLOG.md shares the hazard (its `## Done` sits last, so an
    EOF append lands among closed items) and is deliberately NOT
    covered here — whether that file inverts is a convention decision,
    not a drift finding.
    """
    out = []
    drained_re = re.compile(r"^\s*#{2,}\s*Abgeflossen\b")
    live_re = re.compile(r"^\s*#{2,}\s*Offen\b")
    for path in sorted(glob.glob(os.path.join(ROOT, "dev-notes",
                                              "*OBSERVATIONS*.md"))):
        rel = os.path.relpath(path, ROOT)
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except OSError as exc:
            raise CouldNotVerify(f"{rel} could not be read: {exc}")
        lines = text.split("\n")
        # The HEADING, never the string: the form template names
        # `## Abgeflossen` in its prose while carrying no such section,
        # and firing on it would be a fire on a non-defect.
        drained = [i for i, ln in enumerate(lines) if drained_re.match(ln)]
        if not drained:
            continue                      # nothing drained, nothing to strand
        live = [i for i, ln in enumerate(lines) if live_re.match(ln)]
        if not live:
            out.append(f"{rel}: carries a drained section but no "
                       f"{_LIVE_HEADING!r} — an appended entry has no live "
                       f"section to land in")
        elif live[-1] < drained[-1]:
            out.append(f"{rel}: the last drained section (line "
                       f"{drained[-1] + 1}) opens AFTER the last live one "
                       f"(line {live[-1] + 1}) — an entry appended at EOF "
                       f"lands in a drained section and reads as drained")
        # No STRUCTURAL section follows the marker — the invariant a
        # line-window test only approximates: a window is meaningless on
        # a short file, and this marker spans several lines itself. What
        # must hold is that no section opens after it.
        # "Structural" is load-bearing and was learned by over-firing:
        # an earlier `ln.startswith("#")` counted ENTRY headings too, and
        # this carrier writes its entries as `## <date> — <title>`, so
        # the very append the marker instructs fired the check. An entry
        # after the marker strands nothing; a section does.
        marks = [i for i, ln in enumerate(lines) if _APPEND_MARKER in ln]
        headings_all = [i for i, ln in enumerate(lines)
                        if drained_re.match(ln) or live_re.match(ln)]
        if not marks:
            out.append(f"{rel}: no append marker — the next writer has "
                       f"nothing telling them EOF is the live list")
        elif headings_all and marks[-1] < headings_all[-1]:
            out.append(f"{rel}: the append marker (line {marks[-1] + 1}) is "
                       f"followed by a section heading (line "
                       f"{headings_all[-1] + 1}) — it no longer names the "
                       f"file's end")
    return out


CHECKS = (
    ("guard roster", check_guards),
    ("observations tail", check_observations_tail),
    ("skills", check_skills),
    ("config schema", check_config_schema),
)


def main() -> int:
    failures = 0
    unverified = 0
    for label, fn in CHECKS:
        # A check whose input is missing, unreadable, or anchorless
        # compared NOTHING. That is neither a pass nor a drift, and it
        # must never print like a clean run: it reports could-not-verify
        # and names what is missing (exit 2).
        try:
            findings = fn()
        except CouldNotVerify as exc:
            unverified += 1
            print(f"[?????] {label}: COULD NOT VERIFY — {exc}")
            continue
        except OSError as exc:
            unverified += 1
            print(f"[?????] {label}: COULD NOT VERIFY — unreadable input: "
                  f"{exc}")
            continue
        if findings:
            failures += len(findings)
            print(f"[DRIFT] {label}:")
            for f in findings:
                print(f"   - {f}")
        else:
            print(f"[ok]    {label}")
    if unverified:
        print(f"\n{unverified} check(s) COULD NOT VERIFY — named above. A "
              f"check that compared nothing is not a clean run; restore "
              f"the missing input or repair the check.")
    if failures:
        print(f"\n{failures} drift(s). Doc and mechanism disagree; fix the "
              f"side that is wrong — both are shipped.")
        return 1
    if unverified:
        return 2
    print("\nno drift: prose and mechanism name the same things.")
    return 0


def _test() -> int:
    """Bite-test for check_observations_tail.

    Every arm below is a state that was green under a WEAKER version of
    the predicate — four constructed by a fresh-context vet, the rest
    while repairing it. The pair that matters is (good, swapped): the
    check must be silent on one and fire on the other, or it
    discriminates nothing. The graduation rule: this began as a
    throwaway probe run twice, so it lives here instead.
    """
    import tempfile, textwrap                              # noqa: E401
    global ROOT
    marker = _APPEND_MARKER
    def run(body: str) -> list:
        global ROOT
        td = tempfile.mkdtemp()
        os.makedirs(os.path.join(td, "dev-notes"))
        with open(os.path.join(td, "dev-notes", "x-OBSERVATIONS.md"),
                  "w", encoding="utf-8") as fh:
            fh.write(textwrap.dedent(body))
        keep, ROOT = ROOT, td
        try:
            return check_observations_tail()
        finally:
            ROOT = keep

    good = f"# t\n\n## Abgeflossen\n\ndrained\n\n## Offen\n\nlive\n\n{marker}\n"
    arms = [
        ("good order", good, False),
        ("sections swapped", f"# t\n\n## Offen\n\nl\n\n## Abgeflossen\n\nd"
                             f"\n\n{marker}\n", True),
        ("second drained section after the live one",
         f"# t\n\n## Abgeflossen\n\no\n\n## Offen\n\nl\n\n## Abgeflossen"
         f"\n\nn\n\n{marker}\n", True),
        ("next pass's dated drained heading at the tail",
         f"# t\n\n## Abgeflossen\n\no\n\n## Offen\n\nl\n\n## Abgeflossen "
         f"(Wartungs-Pass 2026-09-01)\n\nn\n\n{marker}\n", True),
        ("one leading space on the headings",
         f"# t\n\n ## Abgeflossen\n\nd\n\n ## Offen\n\nl\n", True),
        ("deeper-level drained heading at the tail",
         f"# t\n\n## Abgeflossen\n\no\n\n## Offen\n\nl\n\n### Abgeflossen"
         f"\n\nn\n\n{marker}\n", True),
        ("marker missing", "# t\n\n## Abgeflossen\n\nd\n\n## Offen\n\nl\n",
         True),
        ("marker present but not at the end (no blank lines)",
         f"# t\n{marker}\n## Abgeflossen\nd\n## Offen\nl\n", True),
        # The FALSE-FIRE control, and the reason this predicate was
        # narrowed: this carrier's own dominant entry form is
        # `## <date> — <title>`, so an entry appended at EOF — exactly
        # what the marker instructs — put a `#` line after it. Under
        # `ln.startswith("#")` that fired on legitimate work (measured
        # 2026-08-20 on a peer's appended entry). Only a STRUCTURAL
        # section opening after the marker strands anything.
        ("heading-form entry appended after the marker — legitimate",
         f"# t\n\n## Abgeflossen\n\nd\n\n## Offen\n\nl\n\n{marker}\n\n"
         f"## 2026-08-20 — ein neuer Eintrag\n\nbody\n", False),
        ("drained section opened after the marker — still fires",
         f"# t\n\n## Abgeflossen\n\nd\n\n## Offen\n\nl\n\n{marker}\n\n"
         f"## Abgeflossen (Wartungs-Pass 2026-09-01)\n\nn\n", True),
        ("no drained section — skipped, not a finding",
         "# t\n\n## Offen\n\nlive only\n", False),
        ("prose naming the drained section without having one",
         "# t\n\nDer `## Abgeflossen`-Abschnitt nimmt Einträge auf.\n", False),
    ]
    bad = 0
    for label, body, must_fire in arms:
        fired = bool(run(body))
        if fired != must_fire:
            bad += 1
            print(f"FAIL [{label}]: expected "
                  f"{'a finding' if must_fire else 'silence'}, got "
                  f"{'a finding' if fired else 'silence'}")
    # could-not-verify is a REAL exit here, not a decorative branch
    td = tempfile.mkdtemp()
    os.makedirs(os.path.join(td, "dev-notes"))
    p = os.path.join(td, "dev-notes", "y-OBSERVATIONS.md")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("## Abgeflossen\n")
    os.chmod(p, 0o000)
    keep, ROOT = ROOT, td
    try:
        check_observations_tail()
        if os.geteuid() != 0:            # root reads anything; skip there
            bad += 1
            print("FAIL [unreadable carrier]: expected CouldNotVerify")
    except CouldNotVerify:
        pass
    finally:
        ROOT = keep
        os.chmod(p, 0o600)
    print("check-doc-drift: all tests passed" if not bad
          else f"check-doc-drift: {bad} FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(_test() if "--test" in sys.argv else main())
