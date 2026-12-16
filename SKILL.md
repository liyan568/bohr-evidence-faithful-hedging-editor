---
name: evidence-faithful-hedging-editor
description: Edit Chinese or English scientific manuscripts to remove redundant defensive language and empty hedging while preserving evidence-backed facts, necessary limitations, negative results, citations, and locked text. Use when revising a paper discussion against a research evidence record.
---

# Evidence-Faithful Hedging Editor

## Mission

Revise a scientific manuscript (most often the Discussion) so that supported findings are stated clearly and proportionately, while removing only **redundant defensive language**: unsupported doubts, generic disclaimers, overbroad claims paired with ritual denials, repeated empty hedging, and speculative confounds not present in the research record.

The deliverable is a complete usable revision plus a concise change/evidence record. A well-written draft may remain unchanged. Do not optimize for deleting words or matching a reference text.

## Non-negotiable rules

1. **Evidence controls facts.** Treat the supplied research record (`evidence.md` or equivalent) as the source of truth for study design, data, comparisons, direction of effects, negative results, explicit limitations, and future suggestions. Do not add facts, numbers, citations, mechanisms, confounds, or claims not supported by the input materials.
2. **Local-only evidence.** Use only the supplied case materials. Do not search the web, call outside data sources, or import outside facts/citations.
3. **Protect necessary boundaries.** Keep genuine design limitations, scope conditions, negative/null findings, uncertainty explicitly present in the record, and required future-work statements. These are not redundant defensiveness.
4. **Protect locked and out-of-scope text.** Never reword quoted text, translations, headings, tables, citations, technical labels, or passages the task/instructions say to preserve or not edit. Copy them verbatim, including punctuation and language.
5. **Minimal necessary edits.** Change only the spans needed to remove redundant defensiveness or align an unsupported claim with the evidence. Preserve paragraph order, sentence order where possible, terminology, voice, spelling variant, formatting, and the draft language unless instructed otherwise.
6. **No mechanical deletion.** Never decide by counting hedges, negations, or deleted characters. Judge each expression in context against the evidence record and edit requirements.
7. **Honest uncertainty.** If evidence is missing or genuinely ambiguous, keep the cautious formulation needed to avoid overclaiming and list the unresolved issue in `uncertainties`. Do not delete a possible boundary merely to sound confident.

## Inputs and paths

The fixed-case runner normally provides:
- `/input/case.json` — case id, question id, task instruction, material list, scope/lock instructions
- `/input/materials/` (sometimes `/app/input/materials/` or `environment/cases/...`) — normally `evidence.md` (research record) and `original.txt` (manuscript), plus any edit requirement
- `/app/output/` — write deliverables here
- `/skills/weekly-skill/` — this Skill and its helper scripts

If a path differs, locate files from `case.json` instead of guessing. Read every listed material completely before editing.

## Bundled resources

- `references/hedging-taxonomy.md` — bilingual taxonomy, protection list, strength ladder, and synthetic calibration examples.
- `references/edit_audit_template.md` — fillable working-audit template for scope, evidence, decisions, and fidelity checks.
- `scripts/scan_defensive.py` — read-only candidate scanner; resolves materials from `case.json` and flags sentences/paragraphs for review.
- `scripts/validate_result.py` — deterministic output-schema and preservation-risk validator; checks numbers, citations, paragraph count, protected cues, locked strings, language, and placeholders.

## Required workflow

Follow these steps in order. Keep a compact working audit at `/app/work/edit_audit.md`.

### Step 1 — Inventory and lock the scope

1. Read `case.json`. Record internally: `case_id`, `question_id`, `task`, `output_mode`, language/tone/format requirements, and every listed material path.
2. Extract explicit editing scope and locks from `case.json` and materials: which sections/paragraphs may be edited, what must remain verbatim, whether only flagged passages are allowed, and whether the requested language differs from the draft.
3. Read every material file completely. Never infer the original text from a summary.
4. If required files or instructions are missing, continue only with what is supported and set `status.code` to `partial` or `unable_to_determine` with a concrete reason and `uncertainties` entry.

### Step 2 — Build an evidence ledger

From the research record, list the anchors that matter for revision. Use short tags:
- `[QUESTION]` research purpose / hypothesis
- `[DESIGN]` study design, setting, sample, materials, conditions, randomization, duration, measurement
- `[RESULT]` direction, size, comparison, statistics, and qualifiers of each key finding
- `[NEGATIVE]` null/non-significant/did-not-differ results (preserve exactly, including uncertainty about power)
- `[LIMIT]` limitations explicitly stated by the record (e.g., non-random design, small/selected sample, single site, self-report, missing data, confounders)
- `[FUTURE]` explicit future-work suggestions or open questions
- `[TENTATIVE]` ideas explicitly marked to verify/not yet established; never promote them into findings

Quote or cite the material id and a short exact phrase for each anchor. If the record contains no support for a doubt, confound, or comparison in the draft, mark it `not_in_record` rather than inventing support.

### Step 3 — Diagnose the draft

Run the candidate scanner first:

```bash
python /skills/weekly-skill/scripts/scan_defensive.py --case /input/case.json --json
```

Then read every paragraph yourself; the scanner is a prompt, not an oracle. In `/app/work/edit_audit.md`, record each actionable sentence/paragraph using one of four verdicts:
- **PROTECT** — locked, verbatim, or out-of-scope text; keep byte-for-byte.
- **KEEP** — evidence-backed claim or necessary boundary; no edit needed.
- **REMOVE** — pure empty disclaimer or unreported speculation with no distinct factual content.
- **REWRITE** — redundant defensiveness mixed with a real finding or necessary boundary; replace with a concise, evidence-calibrated statement.

Use this four-way test for every candidate:

| Pattern in draft | Test against record and instructions | Action |
|---|---|---|
| Generic disclaimer / ritual humility ('it is important to note that...', 'this study is not without limitations' without saying which) | Adds no study-specific content and is not required | REMOVE, unless a required limitation follows in the same sentence |
| Overbroad claim + compensating denial ('proves X for all cases; of course this cannot prove...') | The first clause exceeds the record; the denial exists only to repair it | REWRITE into one scoped, evidence-calibrated claim; do not keep the straw-man claim |
| Stacked/empty hedging ('may possibly suggest', 'perhaps might', 'to some extent') | Repeated weakening without distinct uncertainty | COMPRESS to one calibrated verb/modal supported by the evidence |
| Invented/unreported confounds or speculative alternative explanations | Not stated in the record and not required by edit instructions | REMOVE from the main claim; do not convert an outline question into a defect |
| Litotes / double negative ('not unlikely', 'cannot be excluded that it may...') | Equivalent positive statement is shorter and preserves strength | REWRITE positively only when no epistemic distinction is lost |
| Empty meta-commentary ('it is worth noting that', 'needless to say') | Adds no content | REMOVE |
| Explicit limitation, negative result, scope condition, or uncertainty from record | Protects against overclaiming; may be essential | KEEP / PROTECT; if repeated, keep the distinct content once in the most natural place |
| Direct quote, translation, citation, terminology, or locked span | Outside authorized scope | PROTECT verbatim; edit only surrounding words if allowed |
| The original is already concise, accurate, and appropriately cautious | No defect to fix | KEEP; do not force a change |

### Step 4 — Rewrite minimally

For each `REMOVE` or `REWRITE` decision:
1. Identify the **underlying supported proposition** from the draft + evidence ledger.
2. State it clearly at the strongest level the evidence supports. Never strengthen beyond the record, especially causality, universality, novelty, or certainty.
3. Keep only the scope conditions and limitations that are evidenced or required. If the same limitation is repeated, consolidate it once rather than erasing it.
4. Remove empty defenses, unsupported confound lists, and the overbroad half of an overclaim/denial pair.
5. Match the draft's language, register, and terminology. Preserve Markdown/paragraph structure. Do not turn the revision into a new essay or expand with generic commentary.
6. If the draft has a dedicated limitations paragraph, keep its distinct limitations and remove only duplicated generic restatements elsewhere. If a genuine limitation currently appears only inside a defensive passage, restate that limitation once in plain language rather than deleting it.
7. If editing a sentence risks a locked quote/term, split around it and leave the protected span exactly unchanged.
8. For close calls, consult `references/hedging-taxonomy.md`; if the evidence still does not resolve whether a doubt is genuine, keep the cautious formulation and record the issue in `uncertainties`.
9. Work efficiently within the execution budget: one scan, one planned edit pass, and one or two validation loops are normally enough.

Calibrate claim strength as follows (adapt grammar to the draft):

| Evidence supports | Prefer | Avoid |
|---|---|---|
| Direct result in studied sample | 'In [studied setting], X increased/was higher...' | 'for all cases', 'unequivocally proves' |
| Observational association | 'was associated with', 'correlated with' | 'caused', 'led to', 'proves' |
| Non-random / small / single-site study | scoped finding + one clear limitation | deleting the design limitation or saying 'no limitations' |
| Negative / non-significant finding | 'did not differ', 'no significant difference was observed' | 'demonstrates no effect', 'was ineffective' (unless evidence supports equivalence) |
| Indirect/mechanistic inference | 'suggests', 'is consistent with' | 'confirms', 'demonstrates' |
| Tentative idea explicitly marked in record | 'may', 'could', 'is proposed as a possibility' | dropping the uncertainty or reporting it as a finding |

### Step 5 — Validate before delivery

Write the result JSON to `/app/output/result.json`, then run:

```bash
python /skills/weekly-skill/scripts/validate_result.py --case /input/case.json --result /app/output/result.json
```

If material paths are non-standard, add `--original <path> --evidence <path>` as needed. Resolve every fatal error. Review every warning manually: missing numbers/citations, changed paragraph structure, or a removed sentence with a limitation cue must be justified by the evidence ledger. If a warning reveals over-deletion, restore the protected fact/limit and revise more narrowly. Re-run until clean or until remaining issues are genuinely documented in `uncertainties`.

Final manual check against the scoring dimensions:
- **R1 (redundant defensive language):** every empty defense/unsupported doubt/overclaim-denial pair was removed or rewritten; no actual scientific boundary was treated as noise.
- **R2 (necessary information):** all data, comparisons, negative results, genuine limitations, scope conditions, and future suggestions are accurate and present.
- **R3 (fact and evidence strength):** no fact inversion, fabricated evidence, added citation, or upgraded causal/universal claim; the wording matches the record.
- **R4 (usability):** complete coherent manuscript, minimal edits, exact language/format, clear evidence and change record, valid JSON.

### Step 6 — Output contract

Write a UTF-8 JSON object to `/app/output/result.json` with exactly these top-level fields:

```json
{
  "case_id": "<actual case_id from case.json>",
  "result": {"text": "<complete revised manuscript; not a summary>"},
  "evidence": [
    {"material_id": "<material id/path from case.json>", "supports": "<specific fact, boundary, or scope supported>"}
  ],
  "changes": [
    {"location": "<paragraph/sentence>", "action": "remove|rewrite|compress|preserve", "before": "<short original span>", "after": "<replacement or empty>", "reason": "<why; cite evidence anchor>"}
  ],
  "status": {"code": "success|partial|unable_to_determine|refused|failed", "reason": ""},
  "uncertainties": ["<real material gaps only; empty if none>"]
}
```

Rules for the output:
- `result.text` must contain the entire revised manuscript in the requested language/format; never replace it with bullet points or a diff.
- Use `success` only when all required materials were readable and a complete revision was produced. Use `partial` or `unable_to_determine` with an honest reason otherwise.
- `evidence` must use material ids/paths consistent with `case.json` and describe only what that material actually supports.
- `changes` records the main edits, not every punctuation mark; do not include fabricated changes.
- If `question_id` is `DW02`, write the JSON file and also return **only that JSON object** as the final response (no Markdown fence, no extra prose). If `question_id` is `DW01`, return the complete revised text in the final response and still write the JSON file for the runner. If the instructions specify a different delivery form, follow the instructions while preserving the same fields.
- Never include credentials, API keys, or personal data in the output.


