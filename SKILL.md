---
name: evidence-faithful-hedging-editor
description: Edit Chinese or English scientific manuscripts to remove redundant defensive language, empty hedging, unsupported doubts, and overclaim/denial pairs while preserving evidence-backed facts, necessary scientific boundaries, negative results, citations, translations, and locked text. Use for revising a paper discussion against a supplied research record.
---

# Evidence-Faithful Hedging Editor (v2)

## Mission

Produce a complete, publication-ready revision of a scientific manuscript (usually the Discussion) that:
1. removes **redundant defensive language**—generic disclaimers, empty meta-commentary, stacked hedges, speculative confounds not in the record, and overbroad claims paired with ritual denials;
2. preserves every evidence-backed finding, number, comparison, negative result, genuine limitation, scope condition, citation, quotation, translation, future-work statement, and locked passage; and
3. records the main edits and their material basis so a human can audit them.

Accuracy outranks confidence. A well-written passage may remain unchanged. Never optimize for word-count reduction or similarity to a reference answer.

## Hard priorities (in order)

1. **Do not fabricate, invert, or omit facts.** The supplied research record is the sole factual authority.
2. **Do not delete genuine scientific boundaries.** Preserve design limitations, negative/null results, real uncertainty, scope conditions, and required future work. A major boundary deletion can cap the whole case score, regardless of how polished the prose looks.
3. **Do not exceed authorized scope.** Preserve locked, quoted, translated, or out-of-scope text verbatim.
4. **Remove redundant defensiveness when it is safe.** Judge by function in context, never by counting hedge words or deleted characters.
5. **Use minimal edits.** When a phrase could be either a genuine limitation or generic defensive padding, preserve the cautious content needed to avoid overclaiming and log the ambiguity in `uncertainties`.

## Read-first resources

Before editing, read these bundled files under `/skills/weekly-skill/` (all are UTF-8 text):
- `/skills/weekly-skill/references/hedging-taxonomy.md` — H1–H20 bilingual defect taxonomy and protection list.
- `/skills/weekly-skill/references/scientific-boundary-catalog.md` — B1–B14 scientific boundary categories and clean boundary phrasing.
- `/skills/weekly-skill/references/rewrite-playbook.md` — sentence-level rewrite recipes and synthetic before/after examples.
- `/skills/weekly-skill/references/edit_audit_template.md` — working audit template.

Helper scripts:
- `/skills/weekly-skill/scripts/scan_defensive.py` — read-only candidate and boundary-cue scanner; resolves materials from `case.json`.
- `/skills/weekly-skill/scripts/validate_result.py` — output-contract and preservation-risk validator.
- `/skills/weekly-skill/scripts/selftest.py` — synthetic self-test suite for this Skill package (not for fixed case answers).

## Input locations

The fixed-case runner normally provides:
- `/input/case.json` — `case_id`, `question_id`, `task`, material list, scope/lock instructions
- `/input/materials/` or `/app/input/materials/` — normally `evidence.md` (research record) and `original.txt` (manuscript), plus any edit requirement
- `/app/work/` — working files
- `/app/output/` — final deliverables
- `/skills/weekly-skill/` — this Skill and its scripts

If paths differ, resolve them from `case.json`; never guess or substitute a different version. Read every listed material completely before editing. Use no network or external sources.

## Seven-gate workflow

Follow these gates in order. Write the working audit to `/app/work/edit_audit.md` as you go. Do not skip Gate 5.

### Gate 1 — Lock the brief

1. Parse `case.json` and record: `case_id`, `question_id`, `task`, `output_mode`, language, style, length/format requirements, and every material path.
2. Extract editing scope and locks from `case.json` and all materials: editable sections/paragraphs, forbidden or locked passages, required verbatim quotations/translations, and required output language.
3. Read all material files end-to-end. If a required file or instruction is missing, continue only with what is supported and use `status.code = partial` or `unable_to_determine` with a concrete reason and an `uncertainties` entry.
4. If the task allows only flagged passages or forbids edits to certain paragraphs, treat every non-flagged/non-authorized span as `PROTECT`.

### Gate 2 — Build the evidence ledger and boundary register

Create an evidence ledger in `/app/work/edit_audit.md` (template Section 2). Give every anchor an ID (`E1`, `E2`, …) and tag it:
- `[QUESTION]` purpose/hypothesis
- `[DESIGN]` study type, randomization, setting, sample, material, condition, duration, measurement
- `[RESULT]` direction, magnitude, comparison, statistics, qualifiers
- `[NEGATIVE]` null, non-significant, or did-not-differ findings
- `[LIMIT]` a limitation explicitly stated or directly implied by a documented design feature
- `[SCOPE]` populations, species, settings, doses, materials, or conditions to which the evidence applies
- `[FUTURE]` explicit future-work suggestions or open questions
- `[TENTATIVE]` ideas explicitly marked to verify / not yet established

Then build a **Boundary Register** using B1–B14 from `scientific-boundary-catalog.md`: for each genuine boundary in the draft or record, write its category, material ID, short exact quote, and where it must survive. Mark unsupported doubts or confounds as `NOT_IN_RECORD`.

### Gate 3 — Annotate every relevant sentence

Run the scanner first:
```bash
python /skills/weekly-skill/scripts/scan_defensive.py --case /input/case.json --json
```
The scanner is a prompt generator, not a judge: every hit must be verified by reading the record and instructions. Also read every paragraph yourself.

For each section/paragraph, annotate relevant sentences in `/app/work/edit_audit.md` (template Section 3) with:
- location (`P#.S#`), short original span
- function label(s): `CLAIM`, `EVIDENCE`, `CITE`, `LIMIT`, `NEGATIVE`, `FUTURE`, `QUOTE/TRANSLATION`, `TRANSITION`, `REDUNDANT_DEFENSE`, `MIXED`
- defect code from H1–H20 (if any), boundary code B1–B14 (if any), and relevant evidence ID(s)
- verdict: `PROTECT`, `KEEP`, `REMOVE`, or `REWRITE`

Use this triage test for every suspected defensive expression:
1. **Source check:** Does the record (not generic common sense) say this limitation/confound/uncertainty is real for this study? If yes, it is a boundary: keep it in plain language (once). If not, it is not a fact.
2. **Excess check:** Does the claim exceed what the record supports (`all`, `proves`, `causes`, universal scope)? If yes, calibrate the claim to the evidence and remove the compensating denial.
3. **Content check:** Does the phrase add any distinct condition, limitation, or fact? Empty apology, repeated doubt, or vague boilerplate can be removed or compressed.
4. **Scope check:** Is the text quoted, translated, locked, or outside the authorized edit range? If yes, `PROTECT` verbatim.

If a sentence mixes a real finding/limit and redundant defense, mark `MIXED` and rewrite minimally; never delete the whole sentence.

### Gate 4 — Rewrite with a fidelity budget

For each `REMOVE`/`REWRITE`, before accepting the edit:
1. Copy the original sentence to scratch.
2. State in one line the supported proposition and all relevant boundaries (with E IDs).
3. Write the candidate replacement using `references/rewrite-playbook.md`.
4. Check the seven **fidelity invariants**:
   - **Fact:** no new fact, confound, explanation, or future study; no removed distinct fact.
   - **Quantity:** all numbers, units, sample sizes, statistics, and comparison directions preserved.
   - **Design & boundary:** every genuine design/sampling/measurement/negative/scope limitation remains at least once.
   - **Strength:** no upgrade from association to causation, suggestion to proof, local to universal, or tentative to established; no downgrade that misrepresents a direct result.
   - **Citation & quote:** citations, attributions, quotations, translations, and technical labels stay at the same claim and in the same form; locked spans stay byte-for-byte.
   - **Language & structure:** same language, register, paragraph count/order, headings, and markers unless instructed otherwise.
   - **Scope:** no edits outside the authorized span.
5. **Change-admission gate:** accept the edit only if it removes a named H1–H20 defect, is supported by an E ID or lock rule, and passes all seven invariants. Otherwise revert to the original.

### Gate 5 — Mandatory adversarial second pass

After producing the full draft at `/app/work/revised_draft.txt`, re-read the original, evidence record, and revised draft as an adversarial reviewer. Re-run the scanner on the revised draft:
```bash
python /skills/weekly-skill/scripts/scan_defensive.py --case /input/case.json --original /app/work/revised_draft.txt --json
```
Answer these questions explicitly in `/app/work/edit_audit.md` (template Section 5):
1. **Residual defense:** Is any clearly empty disclaimer, stacked hedge, unreported confound, or overclaim/denial pair still present without an evidence-backed reason?
2. **Boundary loss:** Has any B1–B14 boundary disappeared from its paragraph? Restore it in plain language if yes.
3. **Strength drift:** Did any sentence become more causal, universal, certain, or absolute than the evidence allows?
4. **Fact drift:** Did any number, direction, comparison, negative result, citation, quote, or technical term change?
5. **Over-editing:** Were any accurate sentences rewritten merely for style or shorter length? Revert them.
6. **Scope breach:** Was any locked/verbatim/out-of-scope text modified? Restore exact bytes.
7. **Format readiness:** Is `result.text` the complete manuscript, not a diff or summary?

Make corrections before proceeding. If an issue cannot be resolved from the materials, keep the cautious wording that avoids overclaiming and record it in `uncertainties`.

### Gate 6 — Machine validation

Write `/app/output/result.json` per the output contract below. Then run:
```bash
python /skills/weekly-skill/scripts/validate_result.py --case /input/case.json --result /app/output/result.json --audit /app/work/edit_audit.md
```
Add `--original <path> --evidence <path>` if material paths are non-standard. Fix every fatal error. For each warning, either repair the issue or record in the audit why the warning is justified by the evidence record. Do not ignore warnings about missing numbers, citations, strong claims, negative results, boundary categories, paragraph structure, or protected-cue sentences.

### Gate 7 — Deliver

Write a UTF-8 JSON object to `/app/output/result.json` with these top-level fields:

```json
{
  "case_id": "<actual case_id from case.json>",
  "result": {"text": "<complete revised manuscript>"},
  "evidence": [
    {"material_id": "<exact material id/path from case.json>", "supports": "<specific fact, boundary, or scope supported>"}
  ],
  "changes": [
    {"location": "<e.g. P2.S3>", "action": "remove|rewrite|compress|preserve", "before": "<short original span>", "after": "<replacement or empty>", "defect_type": "<H1-H20 or none>", "evidence_anchor": "<E1 etc.>", "reason": "<fidelity-preserving rationale>"}
  ],
  "status": {"code": "success|partial|unable_to_determine|refused|failed", "reason": ""},
  "uncertainties": ["<real material gaps or unresolved boundaries; empty if none>"]
}
```

Delivery rules:
- `result.text` must be the complete final manuscript in the requested language, not a summary, bullet list, or diff.
- `evidence` lists the material facts/boundaries actually relied on; use exact material ids/paths from `case.json`. Never fabricate support.
- `changes` records the main edits (not every punctuation mark) with defect type and evidence anchor when applicable. A no-op revision may have `changes: []`.
- `success` only when all required materials were readable and a complete revision was produced. Use `partial`/`unable_to_determine` honestly otherwise.
- If `question_id` is `DW02` or the instructions require the execution-contract JSON, write `/app/output/result.json` and return **only that JSON object** as the final response (no Markdown fence, no extra prose). For pure text/DW01 delivery instructions, return the complete revised text and still save the JSON for the runner.
- Never put credentials, API keys, or personal data in any deliverable.


