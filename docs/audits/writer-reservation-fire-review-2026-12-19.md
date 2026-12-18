# Writer-reservation gate: fire-rate review, 2026-12-19

Question: promote `writer-reservation-gate` from WARN to DENY, or fix
the claim lifecycle first? Method and caveats are at the end. Labels:
OBSERVED = read directly from the fire log or a transcript;
DERIVED = computed from observed rows by a stated rule;
INFERRED = a reading that no executed check settles.

## Verdict

Do not promote. Fix the claim lifecycle and the log first.
In the log's whole period, 98.7% of fires have no hazard candidate
under the best available proxy, so DENY would have blocked about
1,180 legitimate commits to stop at most 15 (upper bound, unverified).

## 1. Volume (OBSERVED)

- 1,207 rows with `guard == writer-reservation-gate`, all
  `mode: warn`, 2026-08-10 to 2026-12-18 (log: 7,455 rows).
- 1,198 parse as real fires. 5 are probe runs in `/tmp` scratch
  repos, 4 did not match the reason pattern (not inspected).
- 33 distinct repo path strings (a few are subpaths of one repo),
  163 committing sessions. Holder TTL is 90 min in every row.
- Heaviest repos: repo A 245, repo B 214, statiker 132,
  repo C 129, wan2gp 95, lifecycle 96 (private repos as letters).
- Holder kind: 782 main sessions, 416 subagents. Committer kind: 846
  main, 352 subagents.
- Claim age shown in the warning (minutes since the holder's last
  Write/Edit refreshed the claim): median about 19, p90 about 70.
  929 of 1,198 are 5 min or older, 678 are 15 min or older, 457 are
  30 min or older, 196 are 60 min or older.
- The 2026-12-18 session: 96 fires, all in repo C, 67 with a
  subagent holder (why-stop-short 36, design-flow 23, primary-docs 8)
  and 29 with a main-session holder.

## 2. Holder active at fire time?

The log and the claim record cannot tell. The record holds
`{session_id, agent_id, claimed_at, ttl_seconds}` and `claimed_at` is
only the last Write|Edit. Reads, Bash and thinking do not refresh it.
Nothing records the holder's stop, or why a release was skipped.

DERIVED instead, from the holder's own transcript under
`~/.claude/projects/` (all 1,198 holders' transcripts were found):
ACTIVE = any transcript entry within 5 min before or after the fire;
ENDED = no entry at or after the fire; IDLE-RESUMED = neither.

| scope | n | active | ended | idle-resumed |
|---|---|---|---|---|
| whole log | 1,198 | 646 | 481 | 71 |
| subagent holders | 416 | 129 | 282 | 5 |
| main-session holders | 782 | 517 | 199 | 66 |
| 2026-12-18 | 96 | 16 | 56 | 24 |

So 40% of all fires (68% of subagent-held ones) name a holder whose
transcript has already ended: the lingering-claim pattern is real
and is the majority case for subagents. On 2026-12-18, 56 of 96 fires
(58%) named an ended holder, 24 an idle main session (all
main-session holders; they were waiting on lanes, INFERRED), 16 an
active one.

Caveat: ENDED means "transcript has no later entry", not "released".
Release is gated on a clean copy, so an ended holder's claim lingers
by design when the copy is dirty at its stop. The gate's dirty test
is copy-wide, so another writer's uncommitted files keep a finished
holder's claim alive. That reading fits the Dec 18 pattern (several
writers in one copy) but is INFERRED: no release decision is logged.

## 3. Real hazard

Not recorded: no row says what the commit absorbed. DERIVED proxy,
per fire: the holder's Write/Edit paths (from its transcript) that
were written before the fire and not named by any commit between the
write and the fire = holder-dirty paths. Hazard candidate = the next
commit in that repo within 120 s touches one of them.

- Holder-dirty paths existed at 158 of 1,196 fires (13%).
- Hazard candidates: 15 fires (1.3%), about 7 episodes (repeat fires
  within a minute): repo D 2026-08-11, repo A 08-14 and
  08-20, repo E 08-18, wan2gp 08-23, 09-09, 09-13, repo B 09-13.
- On 2026-12-18: 0 under the 120 s rule. A wider 5-minute scan found
  1: a main-session commit (8e2e619, message names the file) took the
  why-stop-short subagent's research file. A deliberate hand-over,
  not a stray absorption.
- Upper bound, unverified: the proxy cannot tell whether the next
  commit was the committing writer's or the holder's own, and
  Bash-mediated writes are invisible to it. It can also miss a hunk
  in a shared file (LEDGER.md) that both writers touched and the
  holder never wrote through Write/Edit. Per the brief, no commit
  absorbed foreign hunks on Dec 18 (path-scoped and checked); this
  data does not contradict that.

## 4. Recommendation

1. Do not promote to DENY now. By the proxy, a deny would have
   blocked 1,198 commits in the period (96 on Dec 18) and stopped at
   most 15. A guard that blocks 80 legitimate commits per hazard
   trains the override reflex. The module's own gate (WARN stays
   until the rate is measured) is now answered: the rate is too
   false.
2. Fix first, in this order:
   a. Log the lifecycle: on every Stop/SubagentStop, one row with
      the release decision (released / kept-dirty / could-not-verify)
      and the dirty file list. Add holder `last_write_at` and the
      committing command's paths to each fire row. These are the
      recordings that would make section 2 and 3 observed.
   b. Make the dirty test holder-attributable: store the holder's
      written paths in the claim, and release when none of them is
      dirty. This addresses the copy-wide dirty test above
      (mechanism INFERRED, not executed).
   c. Warn (later deny) only when the commit's paths intersect the
      holder's recorded dirty paths. That is the actual absorption
      condition, and the proxy says it holds for about 1% of fires.
      The spec's reason against path granularity concerned a
      path-granular LOCK; this is a path check at commit time on top
      of the copy-level claim. Design suggestion, unverified.
   d. A shorter idle expiry is a weaker fix. At a 15 min expiry,
      677 fires still stand and 478 of those have a non-active
      holder; the 25 with holder-dirty paths would also drop.
3. Re-run this review after (a) lands, on the observed fields.

## Method and limits

- Fire log: `~/.local/share/claude/dispatch-guards-fires.jsonl`,
  filtered on the guard name; reason text parsed for repo, holder,
  claim time, age. The reason field is cut at 300 characters in the
  log (OBSERVED), so path lists in the warning are not available.
- Transcripts: main `<project>/<session>.jsonl` and
  `<session>/subagents/agent-<id>.jsonl`, entry `timestamp` fields.
- Commits: `git log --all --since=2026-08-09` per repo toplevel; two
  repos could not be resolved (probe dirs) and were skipped.
- Scripts were run from the scratchpad, not kept in the repo. Not
  done: no known-positive probe of the hazard proxy (a constructed
  absorption run through it), so its 15 is unproven for recall.
  The gate hook's docstring was read to line 150 only.
- No hook, skill or dev-notes file was touched; nothing committed.
