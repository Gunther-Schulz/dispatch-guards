# Tier-readiness: certifying a recurring procedure

Reference of the `dispatch` skill. Open it to certify a procedure for
a cheaper tier, or to read the register. One-off work is simply
dispatched.

What gets certified is a procedure CLASS (guard builds, document
renders), not one repo's instance. The certificate holds in every
repo whose devbook conforms. A class is ready when all four hold:

1. **Documented** as a devbook (form: `executor` skill, §3) that a
   fresh context on the target tier can follow without making a
   design or placement decision.
2. **Judgment points converted** into a check, or into a named STOP
   that says who decides.
3. **Probed** on at least one real case on the target tier, graded by
   a tier at least as high as the producer's. The entry's `probe_bar`
   records what the evidence showed: pass@k (at least one of k runs)
   or pass^k (all k). One green run is pass@1.
4. **Not excluded.** A procedure whose failure would be silent AND
   outward-facing is never certified.

**Registers.** `~/.claude/readiness.json` holds one entry per class:
target tier, status (`ready`, `eval-open`, `excluded`), probe
evidence with date, probe bar, and the fingerprint of the devbook
section. A repo's `READINESS.json` holds only its exclusions and
deviations. No register means no certified classes; dispatches still
run.

**Reset.** A changed devbook section (fingerprint mismatch) or a new
model lineup sets `ready` back to `eval-open`.

**Pinning a brief.** A brief under a registered class names the
devbook section and its current sha256, computed from the FILE, from
its `## ` heading to the next `## ` line or the end (lines kept with
their endings, joined, utf-8). The agent compares it with the file it
reads: the copy injected at session start can be older. A probe
without this pin is booked as undetermined.

**First run in a new repo:** grade its output, one sentence in the
booking. A failed grade becomes a deviation entry.
