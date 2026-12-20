# This repo had NO legacy closure home. The absence was STATED at
# migration time (`--from-done NONE`), never inferred from a missing
# file: the archive below is empty because there was nothing to
# archive, which is a different fact from nothing having been read.

schema: 6

## dg-31
grade: DONE
requirement: PARKED 2026-09-12 — _dispatch_common.py flagged by the pre-commit x-bit/shebang guard: mode 100755, no shebang, and the guard claims hooks.json execs it directly — record: BACKLOG.md:1042
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:1042-1061
blocked-by: NONE
blocker-moot: regrade: fill goal, write-set, done-criterion and evidence, or drop
closed-reason: 2026-09-12 Resolved by a THIRD answer neither branch named: the guard was RIGHT by its own design. Direction B (exec bit, no shebang) deliberately sweeps every 0755 file under a payload root, per the docstring a drain-wave lane updated the same day, motivated by the measured 2026-08-17 incident where a lane copied THIS file's 0755-no-shebang pattern to a new library and hung a session on `./file --test`. So neither of the entry's branches held: hooks.json does not exec it (executed grep over the installed hooks.json: 16 entries, this file absent) AND the guard does not over-include. The mode was the defect; the file now carries 100644 and the guard goes green. Basis: LEDGER.md:180, judgment desk, 2026-09-12.
closed-ref: 69cead0

## dg-32
grade: DONE
requirement: 6 tracked file(s) still name the migrated carrier(s) `BACKLOG.md`. A consumer left pointing at a carrier nobody writes any more reads as current until someone notices, and nobody is scheduled to — record: the migration report
goal: tend
write-set: CLAUDE.md, LEDGER.md, dev-notes/dispatch-OBSERVATIONS.md, plugin/skills/dispatch/SKILL.md, plugin/skills/executor/SKILL.md, tools/check-doc-drift.py
done-criterion: no tracked file outside the migration's own outputs names `BACKLOG.md`, or each remaining one is recorded as a declared exemption
evidence: tracked files naming `BACKLOG.md` at migration time: CLAUDE.md, LEDGER.md, dev-notes/dispatch-OBSERVATIONS.md, plugin/skills/dispatch/SKILL.md, plugin/skills/executor/SKILL.md, tools/check-doc-drift.py
blocked-by: NONE
amend-reason: 2026-09-12 The migration's residue item named 6 consumers as one undifferentiated write-set. The executed sweep splits them: 4 need no payload change and are resolved or exempt here, and only the 2 published SKILL.md pointers remain — which is a different KIND of work (a gated skill edit + release), not a smaller amount of the same. Also records why BACKLOG.md is frozen rather than deleted: its blob is pinned by the report and 31 items cite line ranges into it, so it cannot be edited, and it cannot be deleted while published payload still points at it.
amended-write-set: 2026-09-12 plugin/skills/dispatch/SKILL.md:1099, plugin/skills/executor/SKILL.md:194 — plus the plugin.json version bump and the marketplace pin the release needs, and the deletion of BACKLOG.md once both pointers are retargeted
amended-done-criterion: 2026-09-12 both published SKILL.md pointers name ITEMS.md, the release has shipped, and BACKLOG.md is deleted — OR each remaining namer is a declared exemption in CLAUDE.md
amended-evidence: 2026-09-12 consumer sweep executed 2026-09-12 over the 6 tracked namers the migration listed. RESOLVED 4: CLAUDE.md retargeted to ITEMS.md in this same change; tools/check-doc-drift.py:376 is a DOCSTRING mention only — its glob is dev-notes/*OBSERVATIONS*.md and it never reads BACKLOG.md (executed: 7/7 [ok], no drift); LEDGER.md (2 hits) and dev-notes/dispatch-OBSERVATIONS.md (6 hits) declared exempt as historical — and 2 of those 6 name OTHER repos' files entirely (the cache-fix fork's BACKLOG.md at :1252, pbs-office's FEATURE-BACKLOG.md at :1827), i.e. substring false positives in the migration's own consumer list. REMAINING 2: the published payload pointers.
amended-blocked-by: 2026-09-12 decision this is a skill edit: CLAUDE.md Discipline requires a skill-craft invocation (pre-edit hook enforced) and a skill-craft:release-plugin release with an operator /reload-plugins handoff, which is a release act on the machinery desk's cadence, not a migration act
blocker-moot: this is a skill edit: CLAUDE.md Discipline requires a skill-craft invocation (pre-edit hook enforced) and a skill-craft:release-plugin release with an operator /reload-plugins handoff, which is a release act on the machinery desk's cadence, not a migration act
closed-reason: 2026-09-12 Both published pointers name ITEMS.md (50c40b6, released as 0.11.11) and BACKLOG.md is deleted (2fee60d) — the amended done-criterion's first branch, met in full. Citation resolution stays via the report-pinned blob bb93897 (git cat-file), recorded in CLAUDE.md's role entry.
closed-ref: 50c40b6, 2fee60d

## dg-38
grade: DONE
requirement: sane defaults for everything the plugin currently expects a new user to hand-create: ~/.claude/dispatch-guards.json site policy, ~/.claude/readiness.json register, the routing.md site overlay's lineup table. A fresh install today runs with those absent and the degradation is not designed: defaults should apply LOUDLY (doctor prints what is defaulted, gates state 'site policy absent, default X applied'), so deploying the stack or only parts of it is easy — absence loud or merely slower, never silently lossy (statiker's self-containment criterion, borrowed as the standard)
goal: tend
write-set: UNKNOWN
done-criterion: UNKNOWN — set at design: likely in-plugin default policy + doctor lines + a site-overlay template with UNSET markers
evidence: operator ask 2026-09-13 (statiker session 1b204567): 'dispatch guards should have sane defaults for the things it expects new users to set up manually so it is easy to deploy the stack or only parts of it'; the expected-manual set enumerated from SKILL.md §5 (site policy path) and §6 (readiness register) and references/routing.md (site overlay slots), reads of this date at the statiker desk
blocked-by: NONE
amend-reason: 2026-09-13 the design pass ran (sonnet probe, 2026-09-13): the plugin is already mostly sane-defaulted; the residual is doctor surfacing, an overlay template, and docs — decision made at the desk, item now READY
amended-write-set: 2026-09-13 plugin/hooks (doctor/defaulted-surfaces line),plugin/skills/dispatch/references/routing.md (site-overlay UNSET template),README or install docs (the three-surfaces section)
amended-done-criterion: 2026-09-13 the probe's facts (this date, lanes 8f5b4774/429039df) turned into three small builds: (1) the doctor prints a defaulted-surfaces summary — dispatch-guards.json absent means shipped defaults active, named per guard-mode; (2) the routing site overlay ships an UNSET-marker template beside the portable defaults, so a fresh install reads as unconfigured rather than configured-empty; (3) install docs name the three surfaces and each one's absence behavior. NOT needed, per the probe: new defaults machinery — dispatch-guards.json already fail-opens to shipped defaults (_dispatch_common.py:293-326) and readiness.json absence is already loud per-dispatch (brief-reminder.py:492-495); the gap was surfacing and template, never mechanism
amended-blocked-by: 2026-09-13 NONE
closed-reason: 2026-09-13 three builds landed: in-plugin --doctor (per-surface status, default/overridden marked), UNSET overlay template as sibling reference, README Optional-site-surfaces section; mechanism was already sane-defaulted, gap was surfacing
closed-ref: fd4cc33

## dg-41
grade: DONE
requirement: ship codex ROUTING DEFAULTS in the dispatch skill: fold the statiker codex certification's per-(role,model) results into references/codex-routing.md as shipped defaults: read-side mechanical PASS at sonnet parity; verify role SAFE-UNCOMPETITIVE (astra 3/9, terra 6/9 vs sonnet/haiku 8/9, zero fabrication all arms); reviewer role EXCLUDED by measurement (stage-2d plus R7 replication); sandbox bindings loud (danger-full-access required for commit-bearing work, workspace-write depresses suite counts, read-only cannot execute checks)
goal: general-maintenance
write-set: plugin/skills/dispatch/references/codex-routing.md,plugin/.claude-plugin/plugin.json
done-criterion: codex-routing.md carries the certified role table with per-role yield figures and the sandbox bindings, each entry citing the statiker certification record as provenance; ships in a version bump
evidence: operator ask 2026-09-13 (statiker session 1b204567): once the numbers are in, codex defaults get shipped; numbers now in: statiker dev-notes/codex-only-certification-2026-09-13.md at e4b33fa (results) and 833215c (transcript audit CLEAN, scores final)
blocked-by: NONE
amend-reason: 2026-09-13 predicate repair: defaults/models is a FILE, the booked ls-pipe grepped its filename and could never fire (proven silent against the already-landed register d000ddc); re-keyed to content grep for the verify-role entries this item waits on; stays blocked pending c8's per-tier luna rewrite
amended-blocked-by: 2026-09-13 evidence grep -qi 'verify' /home/g/dev/Gunther-Schulz/statiker/plugin/skills/statiker/defaults/models
amend-reason: 2026-09-13 sharpened: the verify grep fires already (register landed d000ddc) but the defaults should carry the full codex assignment table including the luna cells c8 is measuring now; luna's appearance in the register is the true unblock
amended-blocked-by: 2026-09-13 evidence grep -qi 'luna' /home/g/dev/Gunther-Schulz/statiker/plugin/skills/statiker/defaults/models
closed-reason: 2026-09-13 codex certification folded into codex-routing.md as shipped defaults: verify role two-figure SAFETY/YIELD with terra assignment and inversion recorded, reviewer exclusion second provenance, UNMEASURED cells explicit, sandbox bindings loud; bumped 0.11.18
closed-ref: e63ab6f

## dg-45
grade: DONE
requirement: agent-model-gate DENIES a generic dispatch whose `name` is missing or lacks the `<model>-` prefix even when the model itself is valid — a mechanically repairable call bounced back for full recomposition, 140 blocks all-time. Replace that deny with a REWRITE via PreToolUse updatedInput. Record: docs/directives/2026-09-15-guard-rewrite-arc.md item 1
goal: general-maintenance
write-set: plugin/hooks/agent-model-gate.py,tools/corpus/guards.jsonl,README.md
done-criterion: new --test bites (name missing → rewrite JSON carrying the computed name; wrong prefix → prefixed; missing or invalid model → still denies; slug stays within [A-Za-z0-9_-]) run RED against the OLD implementation and green against the new, with the baseline result stated; guards.jsonl extended and replay-bench green; docstring (canonical) + README guard-roster row amended; check-doc-drift green; the CLAUDE.md verify block green in full
evidence: Wave 0 probe record docs/audits/wave0-probe-record-2026-09-15.md — arm b2: updatedInput applies with no permissionDecision; arm b3: the permission flow still runs on a rewritten call. Fire-log 140 agent-model-gate blocks all-time as of 2026-09-15
blocked-by: NONE
amend-reason: 2026-09-15 2026-09-15 judgment-desk ruling on the lane's critique pass: the write-set narrowing that dropped replay-bench.py read narrower than its parent directive, whose item-1 Tests section already demanded bench expectations; value-discrimination added
amended-write-set: 2026-09-15 plugin/hooks/agent-model-gate.py,tools/corpus/guards.jsonl,tools/replay-bench.py,README.md
amended-done-criterion: 2026-09-15 new --test bites (name missing → rewrite JSON carrying the computed name; wrong prefix → prefixed; missing or invalid model → still denies; slug stays within [A-Za-z0-9_-]) run RED against the OLD implementation and green against the new, with the baseline result stated; replay-bench gains a 'rewrite' KIND and classify() maps updatedInput-without-permissionDecision to it AFTER the decision checks; guards.jsonl extended with at least one case asserting the rewritten VALUE (not merely that a rewrite occurred) plus a wrong-value red-first arm; docstring (canonical) + README guard-roster row amended, describing the lane as DELIVERING the rewrite and never as a compliance guarantee; check-doc-drift green; the CLAUDE.md verify block green in full
closed-reason: 2026-09-15 wave 1 of the guard-rewrite arc. agent-model-gate's missing-name and wrong-prefix denies are now a rewrite via updatedInput with no permissionDecision. Verified at the artifact by the dispatcher, not booked from the lane's claims: replay-bench 63/63 with catch 34/34 and zero false fires, all hook bites under a fresh XDG_DATA_HOME, check_devbook_form, worktree_doctor, check-doc-drift, manifests and wrap, zero skips. Discrimination independently re-proven by mutation against a green control copy: a wrong computed value and a short-circuited rewrite lane each go red. Docstring evidence framing corrected at integration (9b16c77). Two deviations surfaced by the lane and NOT fixed unilaterally: the description-derived slug does not strip a legacy model title prefix (booked dg-49, recommended for fixing), and a name carrying a different model's prefix is re-prefixed rather than stripped (recommended to stand)
closed-ref: df4a850

## dg-49
grade: DONE
requirement: agent-model-gate's description-derived slug does not strip a legacy '<model>: ' title prefix before slugifying, so a dispatch with description 'opus: Fix tests' and model opus is rewritten to name 'opus-opus-fix-tests'. The model is carried twice and the panel shows the doubling. The lane's own bite currently ENSHRINES this as the expected value, so fixing it means changing that expectation. Surfaced as a named deviation by lane sonnet-dg45-model-gate-rewrite, 2026-09-15, and confirmed by me in its test text. Record: dg-45 closing report slot (d), commit df4a850
goal: general-maintenance
write-set: plugin/hooks/agent-model-gate.py,tools/corpus/guards.jsonl
done-criterion: a description-derived slug strips a leading '<model>: ' (and '<model>-') before slugifying; the existing bite expectation is updated with the change and a red-first arm shows the old expectation failing against the new implementation; agent-model-gate --test and replay-bench green; the SIBLING case stays untouched by decision (a name already carrying a different model's prefix is re-prefixed, not stripped)
evidence: lane report slot (d); the expectation is visible in agent-model-gate.py's own --test text, which I read while mutation-testing it: check(...'opus: Fix tests') expects 'opus-opus-fix-tests'
blocked-by: NONE
amend-reason: 2026-09-15 2026-09-15 judgment-desk design, kept narrow for a zero-false-fire profile: only the call's own validated model word is stripped
amended-done-criterion: 2026-09-15 a description-derived slug strips a LEADING model prefix before slugifying ONLY when that word equals the call's VALIDATED model (case-insensitive, separator ':' or '-' plus whitespace); a leading DIFFERENT model word is information and STAYS, which keeps this consistent with the sibling case that was ruled to stand. The enshrining bite flips in the same change and is proven RED against the current implementation with the baseline stated; agent-model-gate --test and replay-bench green; zero false fires
promote-reason: 2026-09-15 decision answered in LEDGER.md this date; write-set, done-criterion and verifier already stated
promoted-by: 2026-09-15 dispatch-guards-bc (judgment desk, guard-rewrite arc)
blocker-moot: should the description-derived slug strip a legacy model title prefix, against the directive's literal spec (answered in the ledger before this item closed)
closed-reason: 2026-09-15 wave 2. compute_name_rewrite strips a leading model prefix from the description-fallback source only when it equals the call's validated model; a different model's prefix stays, per the sibling ruling. Verified at the artifact by the dispatcher: bites and bench green in my own run, and the sibling protection mutation-tested — widening the strip to any allowed model word goes RED against a green control. Residual booked as dg-50: the same doubling survives on the NAME-source path
closed-ref: f37862b

## dg-46
grade: DONE
requirement: brief-reminder's missing_tail lane DENIES a brief lacking the §2 tail block, forcing recomposition of a multi-kilotoken call — 171 denies all-time. Append the correct tail via updatedInput for the mechanically decidable class; the AMBIGUOUS class keeps the existing refusal. Record: docs/directives/2026-09-15-guard-rewrite-arc.md item 2 + judgment-desk ruling 1, 2026-09-15
goal: general-maintenance
write-set: plugin/hooks/brief-reminder.py,tools/corpus/guards.jsonl,README.md
done-criterion: the missing_tail lane is MODE-AWARE (decidable class rewrites under both deny and warn; ambiguous class takes the mode-aware exit; off = no rewrite and no deny); tail text read from the shipped forms.md at fire time — never a second copy in the hook — and a bite asserts the appended tail equals the forms.md tail under the same normalization the detector uses; channel line computed from name presence; docstring and README describe the lane as DELIVERING the tail into the effective prompt, never as a compliance guarantee; bites + guards.jsonl extended with the red-first arrangement and baseline stated; verify block green in full
evidence: Wave 0 probe record docs/audits/wave0-probe-record-2026-09-15.md — arms a7/a8: hook-injected prompt text reaches the subagent's effective prompt, control clean, and the agent QUOTED rather than obeyed it (delivery proven, obedience not). The lane's own deny text already computes the tail block, its source file and the name-decides-channel-line rule
blocked-by: NONE
amend-reason: 2026-09-15 2026-09-15 desk read of the tail-kind machinery during the wave-1 wait: the existing detector is circular at this lane's firing moment; one-directional rule proposed, ambiguous class preserved
amended-evidence: 2026-09-15 Wave 0 probe record docs/audits/wave0-probe-record-2026-09-15.md (a7/a8 delivery proven, control clean). TAIL-KIND FINDING, desk read 2026-09-15, PROPOSAL awaiting the judgment desk: _tail_kind() (brief-reminder.py:368-386) decides kind from _SECTIONS_ANCHOR ('closing report (mandatory', execution-tail text) and _READONLY_ANCHORS (read-only-tail text) — all of which live INSIDE the tail. When missing_tail fires the tail is absent by definition, so _tail_kind returns 'none' by construction and CANNOT serve the rewrite: the existing detector is circular at exactly this lane's firing moment. Proposed decidable class, ONE DIRECTION ONLY: a brief carrying a write-boundary marker (_WRITE_BOUNDARY_MARKERS, brief-reminder.py:340-341) or a commit-plan marker declares writes, so the EXECUTION tail is decidable; everything else stays AMBIGUOUS and keeps the mode-aware refusal. Read-only is NOT positively decidable when the tail is absent — 'no writes' is asserted nowhere outside the tail itself. The two errors are asymmetric, which is the whole argument: appending an execution tail to a genuinely read-only lane over-specifies it harmlessly, while appending a read-only tail to a writing lane strips the commit/pathspec discipline and tells it 'no repo writes' — actively wrong. Channel line stays computed from name presence per the directive.
amend-reason: 2026-09-15 2026-09-15 judgment-desk approval of the one-direction tail-kind rule with four riding requirements: substring residue named, fire log distinguishes outcomes, corpus cases value-asserted, missing_sections cited as precedent
amended-done-criterion: 2026-09-15 the missing_tail lane is MODE-AWARE (decidable class rewrites under both deny and warn; ambiguous class takes the mode-aware exit; off = no rewrite and no deny). DECIDABLE CLASS, approved one-direction-only: a brief carrying a write-boundary marker (_WRITE_BOUNDARY_MARKERS) or a commit-plan marker declares writes, so the EXECUTION tail is appended; everything else is AMBIGUOUS and keeps the refusal. Read-only is never positively decided. The docstring carries the ASYMMETRY as the basis (execution tail on a read-only lane over-specifies harmlessly; read-only tail on a writing lane strips commit discipline, actively wrong), NAMES as accepted residue that the markers are SUBSTRING matches so a read-only brief merely DISCUSSING write boundaries false-fires into the execution-append — which lands in the harmless direction, and that is why one-direction survives it — and CITES missing_sections as the precedent that already decides from these same markers, so the rule reads as the hook's existing idiom extended. The fire log DISTINGUISHES the two outcomes (execution-tail appended vs ambiguous refusal) so the fire-rate review can grade whether the ambiguous class earns further work. Tail text read from the shipped forms.md at fire time, never a second copy; a bite asserts the appended tail equals the forms.md tail under the detector's own normalization. Channel line computed from name presence. Corpus cases: a write-marker brief to rewrite with the appended tail VALUE-asserted, a marker-less brief to the mode-aware refusal, red-first with the baseline stated. Full verify block green
closed-reason: 2026-09-15 wave 2, the arc's headline mechanism. missing_tail is now mode-aware: a brief whose BODY declares writes gets the shipped forms.md EXECUTION tail appended via updatedInput under both deny and warn; the ambiguous class keeps a refusal, mode-aware for the first time via fire(); off silences both. Tail read from forms.md at fire time, never a pasted copy, with a never-silent fallback when it is unreadable. Verified at the artifact by the dispatcher: bench 64/64 catch 35/35 zero false fires, both hooks' bites, full verify block, zero skips. Discrimination mutation-tested against a green control: forcing the decidable predicate True goes RED, truncating the tail body goes RED. Accepted as built with the docstring naming the substring residue, the asymmetry basis, missing_sections as precedent, and the shared guard_modes key's three-lane entanglement
closed-ref: a0533fc

## dg-50
grade: DONE
requirement: the model-doubling dg-49 fixed on the description path survives on the NAME path: a dispatch with name 'opus: legacy title' under model opus still rewrites to 'opus-opus-legacy-title', because compute_name_rewrite only tests whether the name already starts with '<model>-' and a colon form does not match. The wave-2 lane read dg-49's criterion literally (description only), which was correct, and PINNED this case with a bite so the behaviour is visible and reversible rather than latent. Record: dg-46/dg-49 closing report gap 1, commit f37862b, bite at plugin/hooks/agent-model-gate.py
goal: general-maintenance
write-set: plugin/hooks/agent-model-gate.py,tools/corpus/guards.jsonl
done-criterion: either the strip extends to the name source under the same equals-the-validated-model test with the pinning bite flipped and red-first stated, or the docstring records why the name path deliberately keeps the doubling; no third state where the bite pins behaviour nobody decided
evidence: the lane's own bite asserting 'opus-opus-legacy-title' (read by me at agent-model-gate.py:548); dg-49's amended done-criterion says 'description-derived', which is what scoped the fix
blocked-by: NONE
promote-reason: 2026-09-15 decision answered in LEDGER.md this date; design, write-set and verifier already stated
promoted-by: 2026-09-15 dispatch-guards-bc (judgment desk, guard-rewrite arc)
blocker-moot: should the legacy-model-prefix strip extend to the name source as well as the description (answered in the ledger before this item closed)
closed-reason: 2026-09-15 wave 2b. The strip now applies to either slug source when the leading word equals the call's validated model; the canonical '<model>-' name short-circuits before the strip and a different model's word stays, asserted as a PAIR beside it so widening into the sibling case goes red. Red-first: green baseline, flipped expectation failed against the old implementation, green after. Both docstrings corrected in the same change — each had become false about its own behaviour. Verify block green in full, verified at the artifact by this desk
closed-ref: 186edbb

## dg-35
grade: DONE
requirement: The state-token rule covers CROSSED messages but not STANDSTILL: naming a peer a state as a barrier obliges an update when that state moves — record: dotfiles claude/BACKLOG.md:399-469 (frozen legacy carrier, blob 0e5fa2e2)
goal: general-maintenance
write-set: plugin/skills/dispatch/references/forms.md
done-criterion: the extended state-token clause fires on the motivating incident (a named blocker with no stated end) and stays silent on an ordinary fact message, plus a JOURNAL line in the same commit
evidence: RELOCATED from dotfiles df-102 under df-167 (operator decision 2026-09-12, relayed through judgment desk dotfiles-85 from drain desk dotfiles-49; relayed-under-standing-delegation, NOT first-hand at this desk). Source is 'operator' because the BOOKING is the operator's instruction (df-167: relocation only, none of the 12 executed in this pass), not because the operator authored the finding — the cost test's do-it-now veto is answered by that constraint, not waived. Premise RE-ASKED at this artifact 2026-09-12 and CONFIRMED LIVE: forms.md:251-270 states the crossing half only; a targeted sweep for any clause obliging an update when a named barrier-state MOVES returned zero, with 'ping' (3 hits) as positive control proving the instrument reached the file. Original requirement verbatim (German, quoted as provenance): 'die State-Token-Regel deckt gekreuzte Nachrichten, aber nicht den STILLSTAND: wer einem Peer einen Zustand als Schranke nennt, schuldet ihm die Aktualisierung, wenn der Zustand sich bewegt'.
blocked-by: NONE
closed-reason: 2026-10-07 State tokens passage of the forms reference extended in place: a named blocking state owes its end. Verifier pair read against the landed text: the motivating hold fires, a plain fact message stays silent. Journal line: dotfiles db353a5 (separate repo, so same session rather than same commit). Reaches sessions with the 0.11.27 release, which is the operator act.
closed-met: dg-37
closed-decided: none
closed-ref: 75450728f6bebc3e227c81f2cfad7e66760a8e30

## dg-36
grade: DROPPED
requirement: The dispatch skill leaves the 'an enumeration that already exists is not re-routed' step DERIVED rather than stated, so a reader reaches it only by inference — record: dotfiles claude/BACKLOG.md:1012-1021 (frozen legacy carrier, blob 0e5fa2e2)
goal: general-maintenance
write-set: plugin/skills/dispatch/references/forms.md
done-criterion: the dispatch skill STATES the step rather than leaving it derived: section 3b or 4 says in its own text that an enumeration which already exists is not re-routed, so a reader reaches it by reading rather than by inference. Red-first: a grep of the current skill text for that step returns nothing while the behaviour is nonetheless expected of dispatchers
evidence: RELOCATED from dotfiles df-125 under df-167 (operator decision 2026-09-12, relayed through judgment desk dotfiles-85 from drain desk dotfiles-49; relayed-under-standing-delegation, NOT first-hand at this desk). Source is 'operator' because the BOOKING is the operator's instruction (df-167: relocation only, none of the 12 executed in this pass), not because the operator authored the finding — the cost test's do-it-now veto is answered by that constraint, not waived. Premise RE-ASKED at this artifact 2026-09-12 and CONFIRMED LIVE — the item's own red-first reproduces: a sweep of plugin/skills/dispatch/ for 'already exists/enumerated' returned ZERO, with 'enumeration' (8 hits in forms.md) as positive control proving the instrument reached the text. Original body: dotfiles claude/BACKLOG.md:1012-1021.
blocked-by: NONE

## dg-51
grade: DROPPED
requirement: the lifecycle CLI auto-commits without an AI attribution trailer, so every "lifecycle: ledger decision" commit lands unattributed and the machine pre-push guard flags it as unbooked-without-a-mark. Observed 2026-09-15 on 494028d in this repo: author is the operator, trailer block EMPTY, guard could not determine who made it. The operator corpus requires explicit AI attribution on commits published under the operator accounts, so the tool produces the violation by construction rather than its caller slipping. Worse for the caller: the decision verb offers no --no-commit, unlike item add / item amend / item close, so a caller cannot take the commit over and attribute it. Record: push of 95cd0fb, guard-rewrite arc wave 2
goal: general-maintenance
write-set: /home/g/dev/Gunther-Schulz/lifecycle/plugin/cli/lifecycle
done-criterion: either the CLI writes the attribution trailer on its own commits, or every committing verb offers --no-commit so the caller owns the commit and its trailer; the pre-push attribution guard stops flagging lifecycle auto-commits
evidence: 494028d in this repo shows an empty trailer block and was flagged by the pre-push guard this date; the decision verb help lists no --no-commit flag while item add does
blocked-by: NONE

## dg-44
grade: DONE
requirement: replay-bench classify() folds a WARN into the 'context' bucket, the same as the ordinary reminder line, so no corpus case can assert a warn AS a warn — a staged lane's fire and its silence read identically to the bench. Distinct from the register-fixture gap and survives it. Add a warn kind to the bench vocabulary. Found by the G1 lane 2026-09-15, report slot (c)3
goal: general-maintenance
write-set: tools/replay-bench.py,tools/corpus/guards.jsonl
done-criterion: classify() distinguishes warn from context; at least one corpus case asserts kind=warn and goes red when the lane is silenced (red-first); existing 59 cases unchanged in verdict; bench selftest green
evidence: G1 report slot (c)3; classify() read by the lane; bench totals 59/59 this date
blocked-by: NONE
amend-reason: 2026-09-15 premise line added: the bench this entry cites moves in wave 1 of the guard-rewrite arc
amended-evidence: 2026-09-15 G1 report slot (c)3; classify() read by the lane; bench totals 59/59 this date. PREMISE MOVED 2026-09-15 (guard-rewrite arc wave 1): tools/replay-bench.py gains a 'rewrite' KIND and classify() maps updatedInput-without-permissionDecision to it, ordered after the decision checks. This entry was written against the PRE-rewrite-KIND bench, so its dispatcher re-reads classify() and KINDS before building — the warn-vs-context question stands, but the vocabulary it extends has moved.
closed-reason: 2026-10-07 classify() returns warn on the top-level staging marker; one case relabelled (report-form-gate, corpus line 20). Red shown by silencing that lane through guard_modes: expected warn, observed silent. Desk re-ran at the artifact: 67 of 67, selftest green.
closed-met: dg-43, dg-33
closed-decided: none
closed-ref: 2a770d39bb839f85038e249c7393f5bce9e6e714

## dg-43
grade: DONE
requirement: replay-bench cannot exercise the devbook-pin lane's FIRING direction: CLAUDE_DISPATCH_GUARDS_REGISTER is pinned to a per-index ABSENT path and the case schema has no register-fixture key, so under the bench that lane sits permanently in its could-not-verify branch and its corpus case can only guard false fires. Add a register key to the case schema (a fixture the bench materialises per case) so the lane's positive direction is bench-coverable. Found by the G1 lane 2026-09-15, report slot (c)2
goal: general-maintenance
write-set: tools/replay-bench.py,tools/corpus/guards.jsonl
done-criterion: a corpus case carrying a register fixture drives the pin lane to its WARN and the bench asserts it as a fire; the absent-register cases keep their could-not-verify silence; bench selftest green
evidence: G1 report slot (c)2 + the lane's read of the bench env pinning; the second corpus case (019e856) documents itself as false-fire-only
blocked-by: NONE
closed-reason: 2026-10-07 A case may carry a register fixture; corpus line 65 drives the devbook-pin lane to its warn and the bench asserts it. Red shown by deleting the fixture: expected warn, observed context. Line 63 keeps its could-not-verify silence.
closed-met: dg-44, dg-33
closed-decided: none
closed-ref: 0f69a5eb1ea9a83d27fe8373acf7881b033fed01

## dg-20
grade: DONE
requirement: READY 2026-08-11 — a Bash deny does not say that NOTHING in the command ran, and the compound-command case bites — record: BACKLOG.md:724
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:724-760
blocked-by: NONE
not-derivable: a re-grade is a judgment about this one entry's source body; no ledger line, audit or declaration settles it before the desk reads that body
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: was READY under the old carrier: READY is judged, never inherited (item dg-20)
blocker-moot: regrade: was READY under the old carrier: READY is judged, never inherited (item dg-20)
closed-reason: 2026-10-07 Overtaken before the migration: the chained-command note ships in the deny renderer (_dispatch_common.py:72, :155). Found built by the 2026-10-07 re-grade pass; the legacy carrier never recorded the closure.
closed-met: none
closed-decided: none
closed-ref: 1abe70a5e6d2d12f4e3f48bb462a56b156e72d52

## dg-2
grade: DONE
requirement: READY 2026-08-27 (judgment desk, from the wave-4 two-channel finding) — `brief-reminder` demands a SECTION PIN on any brief that names a class devbook — record: BACKLOG.md:56
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:56-75
blocked-by: NONE
not-derivable: a re-grade is a judgment about this one entry's source body; no ledger line, audit or declaration settles it before the desk reads that body
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: was READY under the old carrier: READY is judged, never inherited (item dg-2)
blocker-moot: regrade: was READY under the old carrier: READY is judged, never inherited (item dg-2)
closed-reason: 2026-10-07 Overtaken before the migration: the staged devbook-pin lane ships in brief-reminder (missing_devbook_pin, :691) since 0.11.22. Found built by the 2026-10-07 re-grade pass.
closed-met: none
closed-decided: none
closed-ref: 019e85629b11f07d385377326fe18d0e5f4324ff, 567a94002f0a7bc67c269248880c736b4b98166f

## dg-19
grade: DONE
requirement: READY 2026-08-11 — the §6 register consult has no mechanism at the moment it is owed, and the skill already records that this fails — record: BACKLOG.md:680
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:680-723
blocked-by: NONE
not-derivable: a re-grade is a judgment about this one entry's source body; no ledger line, audit or declaration settles it before the desk reads that body
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: was READY under the old carrier: READY is judged, never inherited (item dg-19)
blocker-moot: regrade: was READY under the old carrier: READY is judged, never inherited (item dg-19)
closed-reason: 2026-10-07 Overtaken before the migration: brief-reminder renders the readiness register rows at dispatch (register_lines, :843). Seen firing on this session's own dispatches 2026-10-07.
closed-met: none
closed-decided: none
closed-ref: 4e7f61a10d2272fdc21d19c87135e6981b0b0c49

## dg-15
grade: DROPPED
requirement: PARKED 2026-08-18 — a report-form lane for UNDISPOSITIONED skips: the count is computable, the disposition is not — record: BACKLOG.md:577
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:577-598
blocked-by: NONE
blocker-moot: evidence false  # the named missing evidence in the source body (the predicate exited 1 at this close: not arrived; this item was dropped)

## dg-17
grade: DROPPED
requirement: PARKED 2026-08-15 — `isolation: "remote"` is a lane cell the probe matrix never covered — record: BACKLOG.md:630
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:630-642
blocked-by: NONE
blocker-moot: evidence false  # the named missing evidence in the source body (the predicate exited 1 at this close: not arrived; this item was dropped)

## dg-21
grade: DROPPED
requirement: PARKED 2026-08-10 — writer-claims-gate cannot see shell-redirect writes, so its claims store has a hole of unknown size — record: BACKLOG.md:761
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:761-778
blocked-by: NONE
blocker-moot: evidence false  # the named missing evidence in the source body (the predicate exited 1 at this close: not arrived; this item was dropped)

## dg-22
grade: DROPPED
requirement: PARKED 2026-08-17 — the built half is gone; only the trigger is still parked — record: BACKLOG.md:779
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:779-787
blocked-by: NONE
blocker-moot: evidence false  # the named missing evidence in the source body (the predicate exited 1 at this close: not arrived; this item was dropped)

## dg-25
grade: DROPPED
requirement: PARKED 2026-08-06 — harvest deferred list: two §2/§4 corpus candidates — record: BACKLOG.md:890
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:890-898
blocked-by: NONE
blocker-moot: evidence false  # the named missing evidence in the source body (the predicate exited 1 at this close: not arrived; this item was dropped)

## dg-3
grade: DONE
requirement: PARKED 2026-08-27 (wave-4 peer desk) — this repo declares no `## Carve-outs` heading, so every session re-derives from scratch whether pushing it is an outward act — record: BACKLOG.md:76
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:76-100
blocked-by: NONE
amend-reason: 2026-10-07 the blocker was the migration placeholder (literal false); the missing confirmation it stood for arrived 2026-08-27 and is recorded in CLAUDE.md
amended-blocked-by: 2026-10-07 NONE
closed-reason: 2026-10-07 Overtaken before the migration: CLAUDE.md carries the Carve-outs heading (line 193) naming the venue, the two excluded acts and the operator decision. Found by the 2026-10-07 re-grade pass.
closed-met: none
closed-decided: none
closed-ref: 5ef5b32c1ca957236b29ec5d86d608c99683984d

## dg-30
grade: DONE
requirement: READY 2026-08-28 (wave-5 peer desk `dotfiles-a7`, found while verifying item S) — the 69-column wrap check in `CLAUDE.md` §Verify is VACUOUS once the work is committed — record: BACKLOG.md:1010
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:1010-1041
blocked-by: NONE
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: was READY under the old carrier: READY is judged, never inherited (item dg-30)
amend-reason: 2026-10-07 2026-10-07 re-grade pass: slots filled from the legacy body and a same-day premise check against the repo
amended-goal: 2026-10-07 general-maintenance
amended-write-set: 2026-10-07 CLAUDE.md
amended-done-criterion: 2026-10-07 Verifier: the check run twice on a clean tree — once as written against `HEAD`, once against a base that predates real edits — must give DIFFERENT results ... Done-criterion: the command names an explicit comparison base rather than `HEAD`, or it states could-not-verify when its diff is empty.
amended-evidence: 2026-10-07 RELAYED from the read-only lane sonnet-regrade-enum, 2026-10-07 (premise token PREMISE-LIVE): CLAUDE.md:179 `d=subprocess.run(['git','diff','-U0','HEAD','--',` and :185 `print(*bad,sep=chr(10)) if bad else print('wrap: clean')` - still HEAD-based with no zero-bytes branch. Not exercised (would need a committed-range plant). | RELAYED, adjacent record: LEDGER.md:178 records the same defect as OPEN-observed at the peer desk ('as written it diffs against `HEAD`, so with a clean tree it grades 0 bytes and prints `wrap: clean` vacuously') - no fix recorded. | Original body: BACKLOG.md blob bb93897, the line range in the first evidence line above.
amended-blocked-by: 2026-10-07 NONE
promote-reason: 2026-10-07 was READY under the old carrier and its premise is confirmed live today; the legacy body states design, verifier and write-set, now carried in the slots
promoted-by: 2026-10-07 dispatch-guards-99 (opus desk, operator-delegated 2026-10-07: all decisions as the desk recommends)
closed-reason: 2026-10-07 The wrap check names its base and reports how many lines it graded; zero reads NOT GRADED. Three arms run as written, incl. a planted 80-column line going red.
closed-met: dg-4
closed-decided: none
closed-ref: 3fe740578458838ea249c94e66ae9c49f0dcf390

## dg-4
grade: DONE
requirement: READY 2026-08-27 (wave-4 peer desk, lanes A and A2 independently) — the `forms.md` EXECUTION tail and its byte-fixture cannot be committed separately, and nothing says so — record: BACKLOG.md:101
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:101-121
blocked-by: NONE
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: was READY under the old carrier: READY is judged, never inherited (item dg-4)
amend-reason: 2026-10-07 2026-10-07 re-grade pass: slots filled from the legacy body and a same-day premise check against the repo
amended-goal: 2026-10-07 general-maintenance
amended-write-set: 2026-10-07 CLAUDE.md
amended-done-criterion: 2026-10-07 Verifier: the sentence is present and names both paths; a reader briefing that write set finds it before writing. Done-criterion: the sentence exists and names `references/forms.md` and `plugin/hooks/brief-reminder.py` together.
amended-evidence: 2026-10-07 RELAYED from the read-only lane sonnet-regrade-enum, 2026-10-07 (premise token PREMISE-LIVE): Python normalized-phrase search over CLAUDE.md: 'forms.md' 0 hits, 'EXECUTION_TAIL_BG' 0 hits, 'EXECUTION tail' 0 hits. Positive control: same file DOES contain '## Carve-outs' at :193 and 'Verify' section :122. Coupling itself still exists: tools/check-doc-drift.py:234 `def check_execution_tail_fixture`, :269 reads "EXECUTION_TAIL_BG", :438 registered; brief-reminder.py:1129 defines EXECUTION_TAIL_BG. | RELAYED, adjacent record: LEDGER.md:175 books the same coupling as 'Booked READY as a Verify-prose sentence' (the sentence itself is not in CLAUDE.md). | Original body: BACKLOG.md blob bb93897, the line range in the first evidence line above.
amended-blocked-by: 2026-10-07 NONE
promote-reason: 2026-10-07 was READY under the old carrier and its premise is confirmed live today; the legacy body states design, verifier and write-set, now carried in the slots
promoted-by: 2026-10-07 dispatch-guards-99 (opus desk, operator-delegated 2026-10-07: all decisions as the desk recommends)
closed-reason: 2026-10-07 The Verify prose names references/forms.md and plugin/hooks/brief-reminder.py together as one-commit coupled.
closed-met: dg-30
closed-decided: none
closed-ref: 3fe740578458838ea249c94e66ae9c49f0dcf390

## dg-6
grade: DONE
requirement: READY 2026-08-27 (operator decision, via the wave-3 judgment desk) — the observation carriers are English. THE BULK IS DONE (`437159c`, lane `sonnet-d2-carriers`); a NAMED residue of six lines remains — record: BACKLOG.md:137
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:137-190
blocked-by: NONE
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: was READY under the old carrier: READY is judged, never inherited (item dg-6)
amend-reason: 2026-10-07 2026-10-07 re-grade pass: slots filled from the legacy body and a same-day premise check against the repo
amended-goal: 2026-10-07 general-maintenance
amended-write-set: 2026-10-07 dev-notes/dispatch-OBSERVATIONS.md,dev-notes/worktree-OBSERVATIONS.md
amended-done-criterion: 2026-10-07 Verifier: `python3 tools/check-doc-drift.py` 7/7 `[ok]` INCLUDING "observations tail" and `--test` green - run before and after ... append-marker occurrence count per file is still exactly 1 ... Done-criterion: the only German remaining under `dev-notes/` is the three parsed literals named above, enumerated in the closing report - NOT a grep returning 0.
amended-evidence: 2026-10-07 RELAYED from the read-only lane sonnet-regrade-enum, 2026-10-07 (premise token PREMISE-LIVE): Python line read: dev-notes/dispatch-OBSERVATIONS.md:3132-3135 and dev-notes/worktree-OBSERVATIONS.md:306-309 each still carry `<!-- NEUE EINTRÄGE ANS DATEI-ENDE, UNTER "## Offen" — dies ist / die lebende Liste. Abgeflossenes steht OBERHALB. Der / doc-drift-Check erzwingt genau diese Reihenfolge, ... -->` (German lines 2-4 present). Marker occurrence count 1 per file (1 hit each for 'NEUE EINTR'). Line numbers differ from body's 2737-2740 (files grew). Not run: check-doc-drift.py. | RELAYED, adjacent record: LEDGER.md:177 books D2 (437159c) and the correction 'lines 2-4 in each of the two carriers, six lines in total, are ordinary German prose ... the wider sweep may translate freely' - residue not closed anywhere. | Original body: BACKLOG.md blob bb93897, the line range in the first evidence line above.
amended-blocked-by: 2026-10-07 NONE
promote-reason: 2026-10-07 was READY under the old carrier and its premise is confirmed live today; the legacy body states design, verifier and write-set, now carried in the slots
promoted-by: 2026-10-07 dispatch-guards-99 (opus desk, operator-delegated 2026-10-07: all decisions as the desk recommends)
closed-reason: 2026-10-07 Marker comments translated around the byte-identical parsed phrase in both carriers; drift check 7 of 7 before and after; only the three parsed literals remain German.
closed-met: none
closed-decided: none
closed-ref: 1ca4e0f210543724fc4efbbdb2d33c8555aff4c7

## dg-10
grade: DONE
requirement: READY 2026-08-20 — `_dispatch_common.fire()` hardcodes `hookEventName: "PreToolUse"`, so the next non-PreToolUse lane that reaches for it ships a guard whose injection never lands — record: BACKLOG.md:313
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:313-352
blocked-by: NONE
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: was READY under the old carrier: READY is judged, never inherited (item dg-10)
amend-reason: 2026-10-07 2026-10-07 re-grade pass: slots filled from the legacy body and a same-day premise check against the repo
amended-goal: 2026-10-07 general-maintenance
amended-write-set: 2026-10-07 plugin/hooks/_dispatch_common.py
amended-done-criterion: 2026-10-07 fire() takes the hook event as a parameter defaulting to PreToolUse; a bite asserts that a call naming another event emits that event in hookSpecificOutput.hookEventName and that the default is unchanged; replay-bench totals unchanged with 0 mismatch. The Stop-lane consumer the legacy verifier named was reverted (286484a), so no consumer change is in scope.
amended-evidence: 2026-10-07 RELAYED from the read-only lane sonnet-regrade-enum, 2026-10-07 (premise token PREMISE-LIVE): plugin/hooks/_dispatch_common.py:266 `def fire(reason: str, source: str = "dispatch-guards", payload: dict | None = None, default_mode: str = "deny")` - no `event` parameter; :284 `"hookEventName": "PreToolUse",` inside fire(); also :161 and :202 in the deny/ask payloads. handoff-report-gate.py missing (reverted at 286484a), so the 'local duplicate' half of the body is moot; the latent defect stands. | RELAYED, adjacent record: LEDGER.md:172 records handoff-report-gate reverted (0b666fc -> 286484a); no entry closes the fire() parameter. | Original body: BACKLOG.md blob bb93897, the line range in the first evidence line above.
amended-blocked-by: 2026-10-07 NONE
promote-reason: 2026-10-07 was READY under the old carrier and its premise is confirmed live today; the legacy body states design, verifier and write-set, now carried in the slots
promoted-by: 2026-10-07 dispatch-guards-99 (opus desk, operator-delegated 2026-10-07: all decisions as the desk recommends)
closed-reason: 2026-10-07 fire() and the deny payload take the hook event, default PreToolUse. Red first: the new bite failed on the unmodified file with an unexpected-keyword error. Desk re-ran: all 16 hook bite-tests exit 0, bench 73 of 73. The recorded limit stays in the docstring.
closed-met: dg-1, dg-26, dg-18, dg-28
closed-decided: none
closed-ref: 6677bdc6fecf223d0b851003b037e628c06a40f6

## dg-1
grade: DONE
requirement: READY 2026-08-27 (wave-4 peer desk, from lane `opus-lc44-48-49`'s finding on an instrument it does not own) — `report-form-gate` scores a message ABOUT a report as a report, and its obvious repair is unsafe — record: BACKLOG.md:10
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:10-55
blocked-by: NONE
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: was READY under the old carrier: READY is judged, never inherited (item dg-1)
amend-reason: 2026-10-07 2026-10-07 re-grade pass: slots filled from the legacy body and a same-day premise check against the repo
amended-goal: 2026-10-07 general-maintenance
amended-write-set: 2026-10-07 plugin/hooks/report-form-gate.py,tools/corpus/guards.jsonl
amended-done-criterion: 2026-10-07 Verifier: those five arms as gate-level payload tests (the real binary over stdin, not the predicate alone), plus the false-fire probe ... run the gate against its OWN docstring and against this entry's text; both must stay quiet. Done-criterion: the five arms pass at gate level, the two self-matching probes are quiet, and the existing report-form bites stay green.
amended-evidence: 2026-10-07 RELAYED from the read-only lane sonnet-regrade-enum, 2026-10-07 (premise token PREMISE-LIVE): Python read of plugin/hooks/report-form-gate.py -> line 55: `_SLOT_RE = re.compile(r"\(([a-h])\)")` (unchanged; body cited :55) and line 59 `return set(_SLOT_RE.findall(message))`. Positive control: same read found REPORT_MIN_SLOTS = 4 at :53. Designed replacement regex `(?:^|(?<=[.;:!?]\s))` has 0 hits in the file. Not exercised: I did not run the gate on the ping payload (read-only lane). | Original body: BACKLOG.md blob bb93897, the line range in the first evidence line above.
amended-blocked-by: 2026-10-07 NONE
promote-reason: 2026-10-07 was READY under the old carrier and its premise is confirmed live today; the legacy body states design, verifier and write-set, now carried in the slots
promoted-by: 2026-10-07 dispatch-guards-99 (opus desk, operator-delegated 2026-10-07: all decisions as the desk recommends)
closed-reason: 2026-10-07 Slot markers count only at line start or after sentence punctuation. Lane-run arms on the real hook: the ping and the four-letter prose mention fired before and are quiet now; the missing-slot reports still fire; the line-start-only alternative was shown losing the inline report. Residue (bare-space-joined reports) named in the docstring.
closed-met: dg-10, dg-26, dg-18, dg-28
closed-decided: none
closed-ref: b55da9543d23bbc242906be22dc23145c6d7273e, 8a614834b9d0fe74f0521772cd038bf5c1f5d3ff

## dg-26
grade: DONE
requirement: PARKED 2026-08-10 — replay-bench corpus does not cover writer-claims-gate (0 cases), and relief may not be expressible there at all — record: BACKLOG.md:899
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:899-924
blocked-by: NONE
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision the missing decision named in the source body: answer it, then re-grade (item dg-26)
amend-reason: 2026-10-07 2026-10-07 re-grade pass: slots filled from the legacy body and a same-day premise check against the repo
amended-goal: 2026-10-07 general-maintenance
amended-write-set: 2026-10-07 tools/replay-bench.py
amended-done-criterion: 2026-10-07 The bench carries a declared exclusion set (writer-claims-gate and writer-reservation-gate, each with its reason: stateful) and VERIFIES it: a hook under plugin/hooks with zero corpus cases that is not in the set fails the run, and so does a set member that has cases. Red-first: remove one member from the set and the bench goes red naming it.
amended-evidence: 2026-10-07 RELAYED from the read-only lane sonnet-regrade-enum, 2026-10-07 (premise token PREMISE-LIVE): tools/corpus/guards.jsonl: 67 cases, hook counts brief-reminder 17, subagent-push-gate 11, agent-model-gate 10, amend-gate 7, message-payload-gate 6, report-form-gate 6, dispatch-skill-gate 4, push-claim-reminder 3, worktree-config-gate 3 - 0 for writer-claims-gate and writer-reservation-gate. tools/replay-bench.py:14-17 now declares 'Boundary: STATELESS guards only. `writer-claims-gate` is EXCLUDED' (partial decision, prose docstring only; regex EXCLUDED|exclusion -> that 1 hit, so no code verifies it, and writer-reservation-gate is not named there). | Original body: BACKLOG.md blob bb93897, the line range in the first evidence line above.
amended-blocked-by: 2026-10-07 NONE
promote-reason: 2026-10-07 the missing decision is made: a declared exclusion the bench verifies. The bench already states the stateless boundary in its docstring, and extending the fixture model to seed gate state would rebuild what each gate's own --test already does
promoted-by: 2026-10-07 dispatch-guards-99 (opus desk, operator-delegated 2026-10-07: all decisions as the desk recommends)
closed-reason: 2026-10-07 The bench declares two stateful-excluded and four uncovered hooks and verifies the declaration against the hooks directory on every unfiltered run: 9 covered, 2 excluded, 4 declared. Its selftest shows a removed member, a phantom member and an undeclared file each named.
closed-met: dg-10, dg-1, dg-18, dg-28
closed-decided: none
closed-ref: 37f111692ceb49e3108bc2eb02e1fea8cc4a0a8c

## dg-18
grade: DONE
requirement: PARKED 2026-08-15 — report-enforcer asks the stopping agent a question it may not be able to answer: which LANE it is in — record: BACKLOG.md:643
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:643-679
blocked-by: NONE
amend-reason: 2026-10-07 2026-10-07 re-grade pass: slots filled from the legacy body and a same-day premise check against the repo
amended-goal: 2026-10-07 general-maintenance
amended-write-set: 2026-10-07 plugin/hooks/report-enforcer.py
amended-done-criterion: 2026-10-07 A probe records whether the SubagentStop hook input (or the stopping agent's own context) carries the dispatch name. If it does, the hook selects the lane branch itself and the self-classification text goes; if it does not, the docstring's soft-spot note states the probe and its result instead of calling the question unestablished. Either way a bite pins the outcome.
amended-evidence: 2026-10-07 RELAYED from the read-only lane sonnet-regrade-enum, 2026-10-07 (premise token PREMISE-LIVE): plugin/hooks/report-enforcer.py:17 `Known soft spot: the LANE judgment is delegated to the stopping` ... :20 `subagent can even observe its own lane is unestablished` - docstring still states the open question; :72 `If you are a NAMED/mailbox agent` and :83 `If you are an UNNAMED subagent` - branch still self-classified. The body's CORRECTION (vocabulary repaired, NAMED/mailbox vs UNNAMED) is visible at :5-10. Probe not run. | Original body: BACKLOG.md blob bb93897, the line range in the first evidence line above.
amended-blocked-by: 2026-10-07 NONE
promote-reason: 2026-10-07 the named missing evidence is a probe a lane can run, not a wait: the item now asks for the probe and for either outcome's repair
promoted-by: 2026-10-07 dispatch-guards-99 (opus desk, operator-delegated 2026-10-07: all decisions as the desk recommends)
closed-reason: 2026-10-07 report-enforcer computes the lane from the agent id shape and states only that lane's duty; an unrecognised shape still gets both. Shapes measured over the fire log by the lane (3760 named, 322 bare a+16 hex, correcting the brief). That SubagentStop input carries the same shape is derived, not measured.
closed-met: dg-10, dg-1, dg-26, dg-28
closed-decided: none
closed-ref: 1ecf003f7cc99c5426ef7d625291dbd0238649c0

## dg-28
grade: DONE
requirement: PARKED 2026-08-10 — neutralize the remaining `CLAUDE.md` mentions in HOOK docstrings and one runtime string for outside sharing — record: BACKLOG.md:966
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:966-979
blocked-by: NONE
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: fill goal, write-set, done-criterion and evidence, or drop (item dg-28)
amend-reason: 2026-10-07 2026-10-07 re-grade pass: slots filled from the legacy body and a same-day premise check against the repo
amended-goal: 2026-10-07 general-maintenance
amended-write-set: 2026-10-07 plugin/hooks/agent-model-gate.py,plugin/hooks/brief-reminder.py,plugin/hooks/discovery-volume-reminder.py,plugin/hooks/dispatch-log.py,plugin/hooks/push-claim-reminder.py,plugin/hooks/subagent-push-gate.py
amended-done-criterion: 2026-10-07 No hook docstring or runtime string names the operator's CLAUDE.md as if every site had one: each mention reads 'site corpus' (the skills' surviving term, dg-12) or names the file as this site's example. The runtime string at discovery-volume-reminder.py:85 changes with a bench or bite case pinning the new text; every hook --test and the bench stay green.
amended-evidence: 2026-10-07 RELAYED from the read-only lane sonnet-regrade-enum, 2026-10-07 (premise token PREMISE-LIVE): Python count of literal 'CLAUDE.md' per hook file: agent-model-gate 7, brief-reminder 8, discovery-volume-reminder 3, dispatch-log 1, push-claim-reminder 1, subagent-push-gate 1, all others 0 (six files now vs body's five). discovery-volume-reminder.py:85 `"context — the discovery-dispatch rule may apply (CLAUDE.md "` still in the runtime string. Trigger: this repo is PUBLIC per CLAUDE.md '## Carve-outs' (gh visibility claim recorded there; not re-run), which bears on the trigger but whether a 'decision to publish' was taken is judgment. | Original body: BACKLOG.md blob bb93897, the line range in the first evidence line above.
amended-blocked-by: 2026-10-07 NONE
promote-reason: 2026-10-07 its trigger (the plugin shared outside this site) has fired: the repo is public
promoted-by: 2026-10-07 dispatch-guards-99 (opus desk, operator-delegated 2026-10-07: all decisions as the desk recommends)
closed-reason: 2026-10-07 All 21 CLAUDE.md mentions in the hooks dispositioned: 11 changed to the site-corpus wording (three of them runtime strings, one pinned by a new bite), 10 kept as this repo's own file, an evidence pointer or fixture data.
closed-met: dg-10, dg-1, dg-26, dg-18
closed-decided: none
closed-ref: 63510ab04e60407e949337aee6974e16d00eb25c

## dg-47
grade: DONE
requirement: the dispatch SKILL.md is ~17k tokens (68500 bytes measured 2026-09-15) and is re-billed into the prefix of every session that loads it; a skill-craft Pareto pass to cut it. Operational corpus, so governed by CLAUDE-maintenance: a structural restructure lands first, then takes a fresh-context vet before push. Record: docs/directives/2026-09-15-guard-rewrite-arc.md item 3
goal: general-maintenance
write-set: plugin/skills/dispatch/SKILL.md
done-criterion: SKILL.md materially smaller with no rule lost — established by a section-level audit of what left, not by byte count alone; fresh-context vet passed before push
evidence: 68500 bytes measured 2026-09-15 (directive item 3); the re-billed-prefix cost is the operator corpus's session-depth rule
blocked-by: NONE
blocker-moot: a corpus-maintenance session with its own operator GO
closed-reason: 2026-12-14 cut to 1,852 words; fresh-context vet settled before push
closed-met: none
closed-decided: none
closed-ref: afe2e711bfff2dcb26a135a68c16c794d585fcce, 30a6b16dd386b1565284dfcb1f37855491f850e1

## dg-48
grade: DONE
requirement: deny() does not consult guard_modes, so brief-reminder's other three deny lanes (deny_text, tail_mode_mismatch, missing_sections) and push-claim-reminder's cannot be demoted by a site AT ALL. The hook's own main() comment states this and the Wave 0 probe confirmed it live (modes set to off did not stop the lane). This arc makes only missing_tail mode-aware, by ruling; whether deny() should consult the modes globally is open. Record: Wave 0 probe record finding 2 plus judgment-desk ruling 1 scope line, 2026-09-15
goal: general-maintenance
write-set: plugin/hooks/_dispatch_common.py,plugin/hooks/brief-reminder.py
done-criterion: each of the three lanes either gains a mode-aware exit or carries a stated reason in its docstring for staying hard
evidence: plugin/hooks/brief-reminder.py main() comment: the four deny() lanes are unaffected since deny() does not consult the modes at all; Wave 0 probe record finding 2 (live confirmation)
blocked-by: NONE
blocker-moot: should deny() consult guard_modes globally, given a fire-rate case for demoting any of the other three lanes
closed-reason: 2026-12-14 the three brief-reminder lanes are gone and the push check is mode-aware
closed-met: none
closed-decided: none
closed-ref: afe2e711bfff2dcb26a135a68c16c794d585fcce, 30a6b16dd386b1565284dfcb1f37855491f850e1

## dg-33
grade: DONE
requirement: `push-claim-reminder`'s REMINDER lane matches the raw command while the DENY lane strips heredoc bodies, so any commit whose MESSAGE mentions pushing draws a push advisory — record: dotfiles BACKLOG.md:2256-2293 (frozen legacy carrier, blob c95b4af2)
goal: general-maintenance
write-set: plugin/hooks/push-claim-reminder.py
done-criterion: Both lanes read the same stripped command; the red is demonstrated over a stated green baseline; every existing `--test` case stays green; released and pinned, since a hook change reaches running sessions only through a release.
evidence: RELOCATED from dotfiles df-61 under df-167 (operator decision 2026-09-12, relayed through judgment desk dotfiles-85 from drain desk dotfiles-49; authorization chain is relayed-under-standing-delegation, NOT stated first-hand at this desk). Premise RE-ASKED at this artifact 2026-09-12 and CONFIRMED LIVE: deny lane calls is_fused_push(strip_heredoc_bodies(cmd)) at push-claim-reminder.py:177, while the reminder lane's check() calls is_push_command(cmd) on the raw command — no strip. Original body: dotfiles BACKLOG.md:2256-2293.
blocked-by: NONE
blocker-exercise: 2026-10-07 live 1 | accept arm: the same test over the installed 0.11.26 directory exits 0 (run 2026-10-07); refuse arm: the predicate as written exits 1 today, 0.11.27 not being installed
amend-reason: 2026-10-07 the build landed; the entry now records its commit, which the earlier park left only in the commit history
amended-evidence: 2026-10-07 BUILT 2026-10-07 at 4c6adcab1e2e. MEASURED by the desk at the artifact: check() reads is_push_command(strip_heredoc_bodies(cmd)); bench 67 of 67, all hook bite-tests exit 0. RELAYED from lane sonnet-dg44-43-33 (report booked): red-first against the unmodified hook, the new bite asserted and corpus line 66 read expected silent, observed context. RECALLED from the earlier slot: relocated from dotfiles df-61, premise confirmed live 2026-09-12 at push-claim-reminder.py:177.
blocker-moot: evidence test -d $HOME/.claude/plugins/cache/dispatch-guards-marketplace/dispatch-guards/0.11.27  # built and verified; waits only on the 0.11.27 release reaching the installed plugin (operator act). A release that skips 0.11.27 needs this path edited (the predicate exited 0 at this close: the evidence arrived)
closed-reason: 2026-12-14 built 4c6adca; the lane itself is gone since 30a6b16
closed-met: none
closed-decided: none
closed-ref: 30a6b16dd386b1565284dfcb1f37855491f850e1

## dg-37
grade: DONE
requirement: enumeration and matrix briefs: the bucket field carries the BARE TOKEN and nothing else; all qualification goes in the evidence field. forms.md §3b declares closed vocabularies but never field-exclusivity, and the gap let a lane decorate the enum — the one real FAIL-OPEN in a 25-row matrix was invisible to every tally, caught by a Counter, invisible to a read — record: dotfiles claude/records/df151-matrices-2026-09-12.md
goal: general-maintenance
write-set: plugin/skills/dispatch/references/forms.md,plugin/.claude-plugin/plugin.json,LEDGER.md
done-criterion: forms.md §3b carries the bare-token sentence; ships in a version bump per the release flow; the JOURNAL line rides the same session in dotfiles per the dispatch-guards convention
evidence: 2026-09-12, df-151 discovery wave: lane B wrote its reasoning INTO the enum field under a brief that declared the vocabulary but not exclusivity; the carrier doctrine's open-vocabulary decay reproduced in a data file. Matrices and reading caveat preserved at dotfiles claude/records/. Booked by the judgment desk after the drainage desk's cost-test veto correctly refused a dotfiles-side booking (wrong reader path) and correctly refused --source operator on a desk's ask (testimony, not the decision). Write-set collides with dg-35/dg-36 — the three bundle into one forms.md release
blocked-by: NONE
blocker-exercise: 2026-10-07 live 1 | accept arm: the same test over the installed 0.11.26 directory exits 0 (run 2026-10-07); refuse arm: the predicate as written exits 1 today, 0.11.27 not being installed
amend-reason: 2026-10-07 the build landed; the entry now records its commit
amended-evidence: 2026-10-07 BUILT 2026-10-07 at 75450728f6be. MEASURED by the desk: section 3b Taxonomy carries the bare-token sentence; journal line at dotfiles db353a5. RECALLED from the earlier slot: df-151 discovery wave 2026-09-12, matrices at dotfiles claude/records/.
blocker-moot: evidence test -d $HOME/.claude/plugins/cache/dispatch-guards-marketplace/dispatch-guards/0.11.27  # built and verified; waits only on the 0.11.27 release reaching the installed plugin (operator act). A release that skips 0.11.27 needs this path edited (the predicate exited 0 at this close: the evidence arrived)
closed-reason: 2026-12-14 the enumeration form demands one bare label per item and an UNPARSEABLE bucket
closed-met: none
closed-decided: none
closed-ref: afe2e711bfff2dcb26a135a68c16c794d585fcce

## dg-56
grade: DONE
requirement: The global corpus drops its horizon mechanics (corpus-shrink arc, map rows I3b + F6c: dotfiles claude/records/corpus-shrink-map-2026-11-02.md); the dispatch skill section 4 is their home, and today section 4 still prescribes a bare background sleep the pre-shrink corpus forbade.
goal: general-maintenance
write-set: plugin/skills/dispatch/SKILL.md
done-criterion: SKILL.md section 4 carries the pre-shrink corpus clauses (git show corpus-pre-shrink-2026-11-02:plugin/modules/insurance.md in ethos: Dispatched work + Horizon sizing and firing; fixing.md: the silence-instrument sentences on delta baseline, per-pass anchor resolution, baseline shown at arming), each kept or dispositioned; the bare-sleep vs poll contradiction is resolved one way and stated.
evidence: MEASURED: SKILL.md section 4 reads "as its own background timer (a sleep <horizon> whose exit re-invokes the session)"; the pre-shrink corpus Insurance bullet reads "Never a bare background sleep". RELAYED: map graded PASS at the assessment desk 2026-11-02.
blocked-by: NONE
closed-reason: 2026-12-14 the bare background sleep is gone; the skill asks for a wake-up and the global corpus kept the poll form
closed-met: none
closed-decided: none
closed-ref: afe2e711bfff2dcb26a135a68c16c794d585fcce

## dg-5
grade: DROPPED
requirement: PARKED 2026-08-27 (wave-4 peer desk, lane A2 gap 3) — §1's `## Background` slot now states two overlapping demands in adjacent lines — record: BACKLOG.md:122
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:122-136
blocked-by: NONE
blocker-moot: dg-47 (the blocker closed before this item did)

## dg-11
grade: DROPPED
requirement: READY 2026-08-20 — two unlabeled restatements in the forms.md EXECUTION tail (corpus-harmony F7 + F13) — record: BACKLOG.md:353
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:353-404
blocked-by: NONE
amend-reason: 2026-10-05 lc-312: the migrated question was shared by every item of its branch, so one ledger answer cleared all of them; it now names this item
amended-blocked-by: 2026-10-05 decision regrade: was READY under the old carrier: READY is judged, never inherited (item dg-11)
amend-reason: 2026-10-07 2026-10-07 re-grade pass: slots filled from the legacy body and a same-day premise check against the repo
amended-goal: 2026-10-07 general-maintenance
amended-write-set: 2026-10-07 plugin/skills/dispatch/references/forms.md,plugin/hooks/brief-reminder.py
amended-done-criterion: 2026-10-07 Verifier: `python3 tools/check-doc-drift.py` green ... the 69-column wrap block ..., and a reader test — each labeled clause names the section it borrows from. Done when both labels are in the tail and the plugin is released.
amended-evidence: 2026-10-07 RELAYED from the read-only lane sonnet-regrade-enum, 2026-10-07 (premise token PREMISE-LIVE): git show 3150a14:plugin/skills/dispatch/references/forms.md: EXECUTION tail starts :281; skip-count clause :290-294 and pathspec/shared-index clause :322-332 carry no `(source: ...)` parenthetical (the only labels in the tail are :286 `(source: §2, the delivery binding)`, :334-335 `(source: §1 amend rule)`, :337-338 `(source: §4 ownership rule)`). The third item: forms.md:82 `An idle agent without a report gets the report demanded (SendMessage),` still present; 'demanded via SendMessage' 0 hits (normalized; control: 'the report demanded (SendMessage)' 1 hit). Line number is 82, not the body's 52 (file grew). Desk is editing the file concurrently; read is of 3150a14. | Original body: BACKLOG.md blob bb93897, the line range in the first evidence line above.
amended-blocked-by: 2026-10-07 NONE
promote-reason: 2026-10-07 was READY under the old carrier and its premise is confirmed live today; the legacy body states design, verifier and write-set, now carried in the slots
promoted-by: 2026-10-07 dispatch-guards-99 (opus desk, operator-delegated 2026-10-07: all decisions as the desk recommends)

## dg-16
grade: DROPPED
requirement: PARKED 2026-08-15 — the channel lanes read the PROMPT as a flat substring haystack, and three shapes slip through — record: BACKLOG.md:599
goal: UNKNOWN
write-set: UNKNOWN
done-criterion: UNKNOWN
evidence: BACKLOG.md:599-629
blocked-by: NONE
blocker-moot: external the next guard fire-rate review reads the channel lane's fires and rules whether a prose channel sentence stays an accepted form; tightening the predicate before that risks denying legitimate briefs (an external event is observed by no close; this item was dropped with the wait unanswered)

## Archive (pre-migration)


<!-- CLOSURES READ FROM THE `--from` CARRIER ITSELF (lc-18/lc-19). The
     design modelled closures as a separate `--from-done` FILE; a real
     carrier states them in its own `## Done` section or with a closure
     grade word. These bodies are VERBATIM from the source, at the line
     ranges named beside each one, and they are archived rather than
     written as items: a closure that migrates back as open work is the
     one migration defect that is silent. -->

<!-- BACKLOG.md:1064-1092 — §4 row 1 + lc-18: ungraded, under the carrier's own closure heading — the heading is the closure statement, and the body is archived verbatim -->
- 2026-08-20 — **the machine doctor leaked guard-bite fires into the
  real fire log; found here, fixed in dotfiles, verified here.** Booked
  as cross-repo RESIDUE the same day and discharged the same day.
  The incident: two new bites in this repo appended 33 records to
  `~/.local/share/claude/dispatch-guards-fires.jsonl`, 24 of them on a
  lane that had never run against real work — corrupting the exact
  instrument the warn→deny promotion reads. This repo's half (per-bite
  `CLAUDE_DISPATCH_GUARDS_FIRELOG` pin plus an `XDG_DATA_HOME` pin on
  the CLAUDE.md sweep loop) protects this repo's verify block only.
  The machine-wide half was `bootstrap/doctor.py`'s `_hook_test_env`,
  which redirected `XDG_STATE_HOME` and nothing else while the fire log
  resolves from `XDG_DATA_HOME` — so every doctor sweep across every
  repo with a firing bite leaked. Ours was the repo that noticed; the
  exposure was machine-wide.
  Fixed by the dotfiles desk (`818329c`: `XDG_DATA_HOME` and
  `XDG_CACHE_HOME` pinned into the same throwaway root beside
  `XDG_STATE_HOME`).
  **Verified HERE by executing their function, not by booking their
  report** — the peer's "done" is a claim like any other: called
  `_hook_test_env(<temp root>)` and confirmed all three XDG roots
  resolve inside the throwaway, then resolved the fire-log path under
  that env and confirmed it is not the real log. Their own evidence
  (full doctor run, record count 2380 before and after, delta 0) is
  consistent with it and is theirs, not re-run here.
  Standing check retained for the next release, since a fix verified
  once is not a fix verified forever: fire-log record count before and
  after a full doctor run; a non-zero delta with null session ids is
  the leak returning.


<!-- BACKLOG.md:1093-1104 — §4 row 1 + lc-18: ungraded, under the carrier's own closure heading — the heading is the closure statement, and the body is archived verbatim -->
- 2026-08-20 — **0.11.3 release-train grab-bag** (booked READY
  2026-08-17): both halves shipped in `78ea1e5`, which the 0.11.3
  pass's own ledger line says it carried ("Done-Kriterium lautet
  wörtlich 'landet mit dem nächsten Version-Bump' und dieser Pass
  ist der Bump"). Verified against the world, not the ledger:
  `agent-model-gate.py:114` names
  `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` as the governing knob, and
  README:161-168 carries the "A spawn-depth cap" bullet. The entry
  outlived its own build by three days — the stale-stored-brief
  class, caught by re-reading premises against the source before
  dispatching it.


<!-- BACKLOG.md:1105-1122 — §4 row 1 + lc-18: ungraded, under the carrier's own closure heading — the heading is the closure statement, and the body is archived verbatim -->
- 2026-08-17 — **three READY items built in the retirement pass**,
  each with its own checks (doc-drift green, skill_lint exit 0
  blocking=0, every added line ≤69 cols):
  (a) the untracked-outputs clause now covers ANY file written under
  a shared scratch root, not only tool-DEFAULTED names — the
  agent-CHOSEN name is the one that slipped, because a rule about
  defaults reads as not applying to it;
  (b) §1 gained the compose-time twin of the executor-side
  outward-facing prohibition: a verifier that cannot pass inside the
  write set grants what it needs in words, or the criterion is
  replaced. STALE PREMISE in that entry, recorded because it is the
  class this pass amended §1 about: it located the prohibition in §1,
  while a governed-set scan puts it in the executor skill — the
  design was unaffected, the citation was not;
  (c) the section map now states that §§2, 3, 3b are headings of
  references/forms.md, so every "§2" citation resolves without
  guessing. That entry also showed the census defect below.


<!-- BACKLOG.md:1123-1180 — §4 row 1 + lc-18: ungraded, under the carrier's own closure heading — the heading is the closure statement, and the body is archived verbatim -->
- 2026-08-17 — **first maintenance pass over
  `dev-notes/dispatch-OBSERVATIONS.md`**: closes the READY
  2026-08-14 entry below. Every live entry got an exit — applied,
  already-applied with its basis, discarded with a reason, or (three
  entries) marked RESIDUUM because their target file is the
  guard-checker-bau devbook in dotfiles, which this working copy does
  not own. DEVIATION from the stored design, in the cheap direction:
  the planned CUTOFF rule for the 15 pre-form entries was not needed —
  each was graded individually against the current corpus, and five of
  them turned out already applied, one discarded on a hypothesis
  refuted at the source. Stale premise in the entry itself, worth
  recording: it said "27 entries, none ever drained", while four had
  drained on 2026-08-15. The pass also found what the entry's verifier
  predicted it would test — the `## Abgeflossen` branch — plus one
  live contradiction between two shipped skills (the reader-worktree
  removal clause) and one broken mechanism dependent (brief-reminder's
  read-only anchor). Realized: this commit series.

  - **READY 2026-08-14 — first maintenance pass over
  `dev-notes/dispatch-OBSERVATIONS.md`: 27 entries, none ever
  drained.** The quota banner shipped this day (dotfiles `b485ec7`,
  FB 112) and its first real run named this carrier:
  `maintenance pass owed: dev-notes/dispatch-OBSERVATIONS.md — booked
  ~8 vs drained ~0 over the last +30% stretch (8 commits)`. The
  sibling `worktree-OBSERVATIONS.md` stays silent (~1 vs ~0), so the
  banner discriminates rather than flagging every carrier.
  Design: an enumeration over the carrier ran the same day and its
  result decides the CUT, so the pass is a mechanical join, not a
  judgement sweep. The form's four slots reach back only to
  2026-08-12, the day the form was minted — all 12 entries from that
  date on carry a named target file, all 15 before it carry none.
  Two halves, and only the first is mechanical: (1) the 12
  form-conforming entries apply or get discarded with a one-line
  reason, clustered by target — class devbook (`CLAUDE.md
  §Registered procedure`) ×3, dispatch SKILL.md §1/§2/§4 ×8,
  executor SKILL.md ×1; (2) the 15 pre-form entries need a CUTOFF
  rule rather than 15 judgements, the shape `ENVELOPE_CUTOFF`
  already uses in `dotfiles/git/hooks/pre-commit` — a pass that
  reds the whole file gets worked around instead of followed.
  One entry sits outside both halves: the one at line 410 carries no
  date in its heading, so no date-based rule reaches it at all. It
  has a sibling at line 683 on the same mechanism and probably
  merges there; decide at the body, not the title.
  ⚠ Do NOT open this together with a class-devbook change: 3 of the
  12 target the very section a withdrawn attempt touched on 2026-08-14
  (pbs-office FB 133, parked with named missing evidence). Same
  paragraph twice in one round is what made that the day's most
  expensive lane.
  Verifier: after the pass, the banner goes silent for this carrier —
  and that silence is only evidence once a `## Abgeflossen` section
  actually exists, since none does anywhere yet and the drain branch
  is fixture-covered only (FB 112's own honest residue). So the pass
  is also the first real test of that branch.
  Done when every one of the 27 has an exit — applied with its commit
  ref, discarded with a one-line reason, or covered by the stated
  cutoff rule — and the count of open entries is stated, not implied.



<!-- BACKLOG.md:1181-1196 — §4 row 1 + lc-18: ungraded, under the carrier's own closure heading — the heading is the closure statement, and the body is archived verbatim -->
- 2026-08-15 — **the §2 channel rules, settled by the controlled
  re-probe**: closes the PARKED 2026-08-08 item, whose named missing
  evidence was that probe. Outcome INVERTED the entry's own proposal:
  the `run_in_background` axis it was built on does not exist (Agent
  tool schema lists no such parameter), the live axis is `name`, and
  for an UNNAMED dispatch the completion notification delivers the
  final text verbatim — so the sync line is TRUE there and the
  proposed background-line default would have been wrong in the other
  direction. Root defect was the predicate: `is_background()` read a
  key the harness stopped supplying and was constant-true. Realized:
  forms.md §2 channel block + binding, SKILL.md ×2, `mailbox_lane()`
  in brief-reminder, agent-model-gate docstring, README roster,
  doc-drift labels, six replay-corpus cases (the guard had zero).
  Probe matrix and evidence in the OBSERVATIONS resolution of the
  same date.


<!-- BACKLOG.md:1197-1204 — §4 row 1 + lc-18: ungraded, under the carrier's own closure heading — the heading is the closure statement, and the body is archived verbatim -->
- 2026-08-11 — **commit-plan origin-basis + who-bumps, and the
  state-token convention**: realized cfdbc6e (dispatch §1 bullet +
  skeleton slot + brief-reminder warn text; forms.md §2 paragraph;
  executor §1.7 — both sides audited per the corpus rule). Booked
  and realized same day (504b2fc the booking); incident lineage in
  the entry bodies at that ref.



<!-- BACKLOG.md:1205-1217 — §3.1: `DONE` is the closed vocabulary's own word — a closure MOVES to the done home; it never enters the open carrier, and it never inherits a grade the source did not carry -->
- **DONE 2026-08-06 — fire-log blindness: the `shape` field.**
  Parked on the secrets-vs-usefulness decision; operator chose (b),
  the shape digest. `_dispatch_common.command_shape` now records a
  secret-free discriminator on every fire — verbs and flags only,
  operands dropped. The absence claim is pinned two ways: a case
  list per secret-carrier shape, and a property that constrains the
  OUTPUT ALPHABET (every emitted token is a separator, a degraded
  marker, a safe word, or a normalized flag), so a secret can only
  survive by being one of those. Both went red first — the case
  list caught `mysql -phunter2`, where the attached short-flag
  value passes any looks-like-a-flag pattern.

## dg-40
grade: READY
requirement: decide the one-writer default flip: lanes isolated-by-default in worktrees with a typed shared-copy escape (the noodle AllowPrimaryCheckout shape, inverted) vs the current warn-gradient on a shared copy; record: statiker dev-notes/grokbot-space-comparison-2026-09-13.md, steal item 3
goal: general-maintenance
write-set: plugin/skills/dispatch/SKILL.md, plugin/hooks/, dev-notes/
done-criterion: decision recorded with the reservation-gate fire tally since 2026-08-06 as its basis (absorption-class incidents caught vs missed vs silent); either the ladder default flips or the warn-gradient is re-affirmed with that tally cited
evidence: writer-reservation-gate.py docstring: per-copy WARN, granularity rationale, motivating absorption incident 2026-08-06; comparison doc steal item 3
blocked-by: evidence the next guard-set design pass opens (maintenance batches to a consuming seam) and the fire tally is computed there
amend-reason: 2026-09-13 operator sharpened the question mid-review: the noodle shape (isolation always, typed escape) is the heavy pole; our stack wants a per-lane discriminator between heavy and light, and the item now asks for that design rather than a binary flip
amended-requirement: 2026-09-13 design the lane-isolation DISCRIMINATOR, not a default flip (operator steer 2026-09-13: heavy machinery vs light needs a discriminator, never always-type-X): name the computable per-lane properties that route a lane to worktree isolation (heavy) vs shared copy under the warn-gradient (light). Candidate inputs the design weighs: write-set overlap with a live writer (the existing ladder trigger), shared-FILE overlap (already worktree-mandatory, no safe form exists), co-writer class on the copy (peer session, operator, scheduled job), lane duration. Record: statiker dev-notes/grokbot-space-comparison-2026-09-13.md steal item 3
amended-done-criterion: 2026-09-13 discriminator recorded with the reservation-gate fire tally since 2026-08-06 as evidence (absorption-class incidents caught vs missed vs silent); the ladder text re-keyed to the discriminator; each routing outcome carries a named basis, no unconditional default in either direction
amend-reason: 2026-09-15 2026-09-15 blocker examined at the judgment desk's request; the repair it authorized was NOT executed, see the ledger line of this date
amended-evidence: 2026-09-15 writer-reservation-gate.py docstring: per-copy WARN, granularity rationale, motivating absorption incident 2026-08-06; comparison doc steal item 3. MEASURED 2026-09-15 (dispatch-guards-c2, while checking this entry's blocker at the judgment desk's request): the fire log HAS the raw tally — 751 writer-reservation-gate rows, ALL mode=warn, 2026-08-10 to 2026-09-15, none before 08-10 (command: read ~/.local/share/claude/dispatch-guards-fires.jsonl, count by the 'guard' field — note the field is 'guard', NOT 'source'; a filter on 'source' returns a false ZERO, which is how this was nearly mis-measured). CONSEQUENCE FOR THIS ENTRY'S BLOCKER: the raw half of the named missing evidence is computable NOW and is not waiting on any design pass. What is NOT derivable from a fire log is the half the done-criterion actually asks for — absorptions MISSED and SILENT — because a fire log records fires and never non-fires, so that half needs a different instrument, not a later seam. The blocker's broken predicate therefore hides a live measurement plus a genuine instrument gap
amend-reason: 2026-10-07 the blocker was prose that the shell could not run (exit 2), and the measurement it waited for exists: both halves now have a first reading, so what is left is the design itself
amended-evidence: 2026-10-07 MEASURED 2026-10-07 by the desk over the fire log (~/.local/share/claude/dispatch-guards-fires.jsonl, key guard): 908 writer-reservation-gate rows, all mode warn, 2026-08-10 to 2026-10-07 (484 in August, 365 in September, 59 in October), 132 distinct sessions; the gate has never blocked. DERIVED, a lower bound from a keyword scan of dev-notes/dispatch-OBSERVATIONS.md (absorb / swept up / rode out under, beside co-writer / uncommitted / hunk), not a classification: 4 dated entries describe an absorption-class incident since the gate went live (2026-08-07, 2026-08-11, 2026-08-13, 2026-09-13), two of them with the gate named in the entry. So the gate warns about 900 times for a handful of recorded incidents, and what a fire log cannot show (absorptions with no warn) has the observation carrier as its only instrument. RECALLED from the earlier slot: writer-reservation-gate.py docstring (per-copy WARN, granularity rationale); statiker dev-notes/grokbot-space-comparison-2026-09-13.md steal item 3; operator steer 2026-09-13 (a per-lane discriminator, never always-isolate).
amended-blocked-by: 2026-10-07 NONE
amend-reason: 2026-12-19 fire-rate review run on the operator's request (middle path: decide promotion with numbers): promotion now would block ~80 good commits per hazard; the claim lifecycle is the defect
amended-evidence: 2026-12-19 docs/audits/writer-reservation-fire-review-2026-12-19.md — 1,207 WARN rows 2026-08-10..12-18 (desk recount 1,207); derived from holder transcripts: 481 of 1,198 fires named an ENDED holder (68% of subagent-held); hazard proxy 15 fires (1.3%, ~7 episodes, upper bound, proxy untested on a positive). Recommended order: log release decisions and dirty paths; store holder-written paths in the claim and release when none is dirty; warn (later deny) only on intersection of commit paths with the holder's still-dirty paths; re-run the review on the new fields.
closed: 2026-12-20 DROPPED — moot: writer-reservation-gate and writer-claims-gate were cut (f0240e6, 89f87ae) on the hook review of 2026-12-20 (dotfiles claude/records/hook-review-2026-12-20.md); isolation is tested instead by the worktree mode of dotfiles tools/build-loop
