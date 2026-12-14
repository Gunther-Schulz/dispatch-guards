# Dispatch forms: roadmap and enumeration

Reference of the `dispatch` skill. Open it when a brief hands over a
procedure or an exhaustive comparison. The standing rules every agent
gets are in `agent-rules.md`.

## 3. The roadmap form

For a procedure a cheaper tier executes:

    Source:       <where this procedure is normative>
    Steps:        1. … 2. … (numbered, each checkable)
    Limits:       <what the agent must NOT decide or touch>
    Verification: <the command that proves each step>

## 3b. The enumeration brief

For "every X in Y against Z". The agent lists, you judge: a cheaper
tier can enumerate reliably when it cannot leave anything out
silently. Work where noticing needs judgment (design fit, statistics)
stays with the reviewing tier.

    Scope:       <every X in Y against Z>. List every difference;
                 what matters is the dispatcher's call.
    Labels:      a closed set, one bare label per item, qualifiers in
                 the evidence field (for text: ABSENT / REWORDED /
                 WEAKENED / RELOCATED / ADDITION / TAIL-DIFF). Items
                 that fit none go under UNPARSEABLE, never dropped.
    Known noise: an exact pattern; excluded items are still listed,
                 separately.
    Coverage:    items walked and counts per label, zeros included;
                 the counts add up to the total.
    Exactness:   compare bytes with cmp or a hash, never by reading.
    Reference:   the frozen source copy; it is never edited.
    Quotes:      both sides, copied verbatim, per item.
    Data file:   <path>. The final message carries the path, the
                 counts, and the file's real key set read from the
                 file itself.

Before opening the file, recompute a count yourself, then check a
sample of quotes against the source.
