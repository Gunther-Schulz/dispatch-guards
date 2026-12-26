---
name: dispatch
description: Brief, report, and integration discipline for delegating work to subagents — what a brief must settle, git safety in a shared working copy, how reports come back, what to check before integrating, tier-readiness register, Codex routing. Use when dispatching or delegating work to another agent (Agent/Task/Workflow tools), writing a dispatch brief, running parallel agents or agent worktrees, booking a subagent's report, integrating or pushing agent commits, or certifying a recurring procedure for a cheaper tier. Not for deciding WHETHER to dispatch — the model-routing rules in the site's always-loaded corpus govern that.
---

# Dispatch: briefs, shared copies, reports

For the session that delegates, on any tier (graded for the Claude
5.5 generation, 2026-12). The executing side is the sibling
`executor` skill. Git mechanics of worktrees are the sibling
`worktree` skill.

Almost every recorded dispatch failure traced back to the brief, not
to the model that ran it. So the work is in settling decisions before
dispatch, not in writing more prompt.

## The brief

The agent starts with nothing but the brief and the repo's own
instructions. Give it:

- **Goal and reason.** What should be true afterwards, and what it is
  for. The reason lets the agent handle the case you did not foresee.
- **Done-criterion.** The outcome to observe and the check that shows
  it, not only the places to edit: a list of places reaches what
  somebody listed, the outcome also catches the one they missed. Make
  sure the check can pass inside the write boundary and in the
  agent's environment (no docker, no sudo).
- **Decisions already made**, including names, placement and what was
  ruled out. Anything left open is decided by the agent, so leave
  open only what you would accept either way.
- **Files to read**, named. Point at the source and let the agent
  read it. A paraphrase drifts and the agent cannot tell. For an
  external contract (API, schema, file format), name the raw document
  or a real sample, never a summary.
- **Write boundary.** A line `Working copy: <path>` (the dispatch log
  reads it) and the files it may change. Say when one is live
  on write (a hook, a watched config) and when a gate guards the
  path.
- **Commit plan**, if it commits: which commits, and any gate that
  will refuse them (a version bump: who makes it, in which commit).

State a fact about the repo only if you opened it while writing the
brief. Otherwise write "unverified", since the agent bends its work
to fit what the brief asserts. This holds most for expected results
and for anything taken from a backlog entry or an earlier report.

Agents below your own tier also get any house conventions the code
does not show. For a devbook or runbook procedure, where stopping at
a step that does not fit is what you want, add the line "load the
`dispatch-guards:executor` skill first". Ordinary work goes without
it: there the goal counts, not the step.

Three kinds of dispatch need less:

- **Fresh review or verification:** the artifact, its goal, the
  decisions it rests on and the maker's report. Leave out how it was
  made and what you suspect: that hands over your blind spot.
- **Lookup or sweep:** the facts to return and where to start. Ask
  for every hit to be accounted for, and name one hit the search must
  find, so that zero means zero.
- **Exhaustive comparison:** the enumeration form in
  `references/forms.md`.

A hook hands the standing rules (`references/agent-rules.md`:
report, gaps, commits) to every `general-purpose` and `claude` agent
at its start, beside the brief. Do not repeat them; the brief wins
where it says otherwise. Other agent types and forks do not get
them.

Name each dispatch `<model>-<slug>`, so the operator sees the model.
A name the hook has to repair changes the call, and auto mode then
refuses it once: the whole brief goes out twice.
Before choosing the model, read `references/routing.md`. For several
agents, say how many and on which model before you start them.

## Several agents at once

- Two changes to the same file go to one agent, or one after the
  other. Small unrelated changes also ride together, as separate
  commits: each agent pays its own start (system prompt,
  instructions, brief, report).
- Split read-only work when one agent would need more than about 30
  calls, because it re-reads its whole context on every call
  (`tools/lane-cost.py` in the source repo measures this). Late items
  in a long list also get checked less carefully than early ones.
- Check for overlap where the change is REALIZED. A view lives in its
  migration, a generated file in its template, a setting in the
  shared config file.
- Give parallel agents their own scratch file names. They share the
  scratch directory and pick the same obvious names.
- Review the integrated result once, not each agent's part.
- More than one wave, or more than two write lanes at once: plan
  it in the wave-plan form (`references/forms.md`) first.

## Shared working copy

Other sessions, the operator and your own agents write in the same
checkout. Each of these has destroyed or published somebody's work:

- **Commit by path:** `git commit -m "…" -- <files>`. The index is
  shared, so `git add` followed by a bare `git commit` carries
  whatever another writer staged in between. For a new file, run
  `git add -N <file>` first, with the file named, never a directory.
- **A path commit takes the whole file**, with the uncommitted lines
  of everybody who edited it. Two writers in one file take turns.
  That includes you: commit your own edits to the agent's files
  before you dispatch.
- **Never amend or reset by position.** HEAD moves between commands.
  Amend only a commit you made yourself, compared by hash; reset only
  to a named hash. Agents never amend.
- **A push publishes the branch, not your commits**, and a commit by
  hash brings its ancestors along. Read `git log @{u}..` first, then
  push in a second command, and stop at a commit you did not expect.
  The push check refuses a push that carries commits you have neither
  made nor been shown; it cannot see one that lands after it looked,
  so while another writer is live push the hash you read:
  `git push origin <sha>:refs/heads/<branch>`.
- **Agents commit, you push**, after checking. Another session's push
  can still publish an agent's unchecked commit: where that matters,
  give the agent a worktree.
- **Undo a local edit from a copy**, never with `git checkout --`,
  `git restore` or `git stash`: they take everybody's uncommitted
  work in those files.
- **A red suite may be somebody else's.** If a hook runs the whole
  suite, another writer's half-finished state blocks your push.
  Report it, and never reach for `--no-verify`.

Put the base commit in the brief, read when you write it. The
standing rules make the agent compare it on arrival and stop on
foreign changes to its files.

## Worktrees

Give each write lane its own worktree whenever more than one writer
commits in the repo during the lane's life: another session, another
agent, or the operator. Disjoint files do not change this. The
index, the branch tip and the shared carriers (ledger, backlog) are
shared anyway. A single lane in a copy nobody else writes needs
none. A reader needs one only for a frozen state. A worktree is the
wrong tool when the work reaches outside its repo (a sibling
checkout, an installed copy), because the tests then silently run
against the wrong side.

Load the `worktree` skill before the first `git worktree add`: remote
settings are shared with the main clone, and an improvised push block
has disabled pushing there. A worktree cut by the harness can start
from an older commit than local HEAD and always belongs to the
session's own repo, so state the base. For another repo, cut the
worktree yourself and leave the isolation option off. Integrate with
`cherry-pick` after checking. Remove the worktree last, after your
questions are answered: an agent whose worktree is gone cannot be
resumed.

## While it runs

- The final message arrives by itself, for named and unnamed agents
  alike, cut after 4,000 characters (measured over harness 2.1.251 to
  2.1.341). Ask for detail in a file when you expect more.
- A message you send may reach the agent only when its turn ends. Put
  what it needs into the brief. To change its course now, stop it and
  dispatch again with what it has found.
- Set yourself a wake-up for the time you expect it back. A dead
  agent looks exactly like a working one. When it passes, check the
  task list, then resume the agent with a narrower request before
  starting over, since a fresh start pays for the context again.
- Its files stay its own until it has reported. After that, do not
  build through old agents: any message resumes one, so a new
  decision goes into a new brief, and an agent you stopped gets no
  message. Once the report is checked, send a named agent
  `{"type": "shutdown_request"}`. It does not end by itself: it
  sits idle, and the operator's panel counts its time.
- If your session ends first, write down for the successor what is
  running, its brief, and how to tell from the repo whether it
  landed.

## When it comes back

- **Check the result, not the report.** Run the tests and read the
  diff yourself before you push or publish. Compare the number of
  SKIPPED checks with the baseline too: an agent's own new test may
  never have run.
- Attribute commits by trailer: `Claude-Session:` names the session,
  `Claude-Agent:` the agent, `Co-Authored-By:` only a model. Where
  they are missing, ask whoever might own the commit.
- Open a claim about anything outside the agent's own work before you
  repeat it, or pass it on as "the agent reports, unverified".
- Where the agent departed from the brief for a good reason, correct
  the item the brief came from as well. Otherwise the next agent
  chases the old criterion.
- If the result is not good enough, redo it one tier up rather than
  iterating on the same tier. Judgment is reviewed by a tier at least
  as high as the one that made it, up to the site's reviewer default.
- An agent that needs a higher tier returns the question. You decide
  and dispatch.

## Handing a whole run to another session

Nothing comes back by itself. Name in the handoff where reports go
(`REPORT-CHANNEL: SendMessage <name>`), how often, and whether the
run is meant to build or to discover. A build run closes at least as
many items as it opens. Plan it as waves in the wave-plan form
(`references/forms.md`), written before wave 1.

## Recurring procedures

A procedure that recurs can be certified once for a cheaper tier and
then runs there by default. Check `~/.claude/readiness.json` before
choosing the model for such work. How certification works, and what
resets it: `references/tier-readiness.md`.

## Guards

The plugin's hooks block pushes by agents, pushes of commits you
have not seen, dispatches without a model, and oversized messages.
Each hook's docstring (`hooks/`, wiring in `hooks.json`) is
the authority on what it does. After a deny, fix what it names. If it
fired on legitimate work, report that instead of working around it. A
permission dialog is the operator's veto on a decision you have
already made and stated, not a place to leave the decision.

## Maintenance

Codex is used only where `command -v codex` succeeds and the site has
not switched it off: `references/codex-routing.md`.

Write a gap in this skill to `dev-notes/dispatch-OBSERVATIONS.md` in
the source repo (github.com/Gunther-Schulz/dispatch-guards). Where
the skill is deployed as an operator's corpus half, edits follow
`~/.claude/CLAUDE-maintenance.md`.

Texts written before 2026-12-14 cite section numbers. §1 is now "The
brief" to "Worktrees"; §2 is `references/agent-rules.md`; §3 and §3b
are in `references/forms.md`; §4 is "While it runs" and "When it
comes back"; §5 is "Guards"; §6 is `references/tier-readiness.md`; §7
is `references/codex-routing.md`.
