# Edit Audit Template (working file, not delivered to the author)

Copy this template to `/app/work/edit_audit.md` and fill it during the run. Keep entries concise and traceable to evidence IDs.

## 1. Brief and scope lock

- case_id:
- question_id:
- task summary:
- required output mode/language/format:
- materials read (exact material ids + resolved paths):
- editable scope:
- locked/verbatim/translation passages:
- missing materials or instructions:

## 2. Evidence ledger

| ID | Tag ([QUESTION]/[DESIGN]/[RESULT]/[NEGATIVE]/[LIMIT]/[SCOPE]/[FUTURE]/[TENTATIVE]) | Material id | Short exact quote or observed fact |
|---|---|---|---|
| E1 | | | |
| E2 | | | |
| E3 | | | |
| E4 | | | |

## 3. Boundary register

| Boundary ID | B-code (B1–B14) | Material / evidence anchor | Exact source basis | Where it must remain (P#) | Status (keep/renamed/uncertain) |
|---|---|---|---|---|---|
| BR1 | | | | | |
| BR2 | | | | | |

## 4. Candidate decisions

| # | Location | Short draft span | Function labels | H-code | B-code | Evidence anchors | Verdict (PROTECT/KEEP/REMOVE/REWRITE) | Action and rationale |
|---|---|---|---|---|---|---|---|---|
| 1 | P1.S1 | | | | | | | |
| 2 | | | | | | | | |
| 3 | | | | | | | | |

## 5. Change-admission check (fill for each REMOVE/REWRITE)

| # | Invariant: Fact | Quantity | Design/boundary | Strength | Citation/quote | Language/structure | Scope | Decision (accept/revert) |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | |

## 6. Adversarial second pass (after complete revised draft)

| Question | Finding | Correction made |
|---|---|---|
| Residual empty defense/hedge? | | |
| Boundary lost (B1–B14)? | | |
| Claim strength increased? | | |
| Fact/number/citation/quote changed? | | |
| Accurate sentences over-edited? | | |
| Locked/out-of-scope text touched? | | |
| Complete manuscript and output format ready? | | |

## 7. Machine validation log

- Command run: `validate_result.py ...`
- Errors:
- Warnings and manual resolution:

## 8. Final checklist

- [ ] R1: H1–H20 candidates properly classified; redundant defenses removed/rewritten; no fixed deletion quota used.
- [ ] R2: all facts, comparisons, negative results, genuine limitations, scope conditions, and future suggestions preserved.
- [ ] R3: every claim calibrated to evidence; no causal/universal upgrade; citations/attributions correct.
- [ ] R4: complete revised manuscript; readable; valid JSON with evidence and changes.
- [ ] Scope/locked/quotes/translations/structure preserved.

