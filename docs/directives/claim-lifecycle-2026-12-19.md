# Brief — writer-reservation claim lifecycle (dg-40, steps 1–3)

Status: READY to dispatch, not started (a lane was stopped before writing anything on 2026-12-19; the operator
picks this up in a later session). Model: opus (guard work). Design settled by
docs/audits/writer-reservation-fire-review-2026-12-19.md, "recommended order"; ITEMS.md dg-40.

Re-read on dispatch: CLAUDE.md "## Discipline" and "## Verify"; the audit; plugin/hooks/writer-reservation-gate.py
(docstring canonical), _dispatch_common.py, hooks.json. Check the working copy is clean and name its HEAD.

Implement:
1. LOGGING — every Stop/SubagentStop release decision logged (released or kept, and the dirty files that kept
   it); each fire row gains the holder's last-write time, the holder's written paths still dirty, and the commit's
   named paths.
2. CLAIM CONTENT — the claim stores the paths the holder actually wrote (Write/Edit targets, repo-relative) and is
   released when none of them is dirty; the TTL stays as a backstop.
3. PREDICATE — warn only when the commit's named paths intersect the holder's still-dirty written paths, or when
   the commit names no paths. The verb stays WARN (a narrowing, not a promotion); the staging record is carried
   forward in the docstring; the docstring names the verb and why.

Red-first arms in the hook's --test, each shown failing on the pre-change code: a finished holder whose files are
all committed does not fire; a commit naming a holder-dirty path fires; disjoint paths while the holder has other
dirty paths does not fire; a bare commit with a live dirty holder fires. tools/corpus/guards.jsonl gains replay
cases for the same arms. Version bump 0.12.2 → next patch in plugin/.claude-plugin/plugin.json, same commit.

Out of scope: DENY (step 4 — re-run the review on the new fields first); other guards; skill text.
Done: the whole ## Verify block green, counted against the block; one commit by explicit path; ITEMS.md dg-40
amended with the commit and step 4 open. The repo is public: no private names. The lane does not push.
