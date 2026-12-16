# Rewrite Playbook (v2)

Use these sentence-level recipes after the evidence ledger and boundary register are complete. All examples are synthetic and are not fixed-case answers.

## Universal rewrite loop

For each candidate sentence:
1. **State the evidential core.** What did the study actually observe or conclude, at what strength, in what scope?
2. **List invariants.** Numbers, direction, comparison, design, negative result, genuine limitation, citation, quote/lock, and language that must survive.
3. **Choose one recipe** below (or keep original if none applies).
4. **Draft minimally.** Keep sentence order and surrounding text untouched; split or merge only if needed to separate claim from compensation.
5. **Run the change-admission gate.** If the edit does not remove a named defect (H1–H20), revert.
6. **Audit once more**. Can a reader verify the claim and the boundary directly from the new sentence?

## Recipe 1 — Remove an empty frame (H1, H9, H18, H20)

**Pattern:** frame + real content.
**Action:** delete the frame, keep content exact.
- Before: “It is worth noting that the results showed a lower error rate (12% vs 20%).”
- After: “The error rate was lower in the intervention group than in the control group (12% vs 20%).”
- 改前：需要指出的是，干预组的错误率低于对照组（12% 对 20%）。
- 改后：干预组错误率低于对照组（12% 对 20%）。

## Recipe 2 — Compress stacked hedges (H3, H11, H16)

**Pattern:** multiple modals/intensifiers that express one uncertainty.
**Action:** keep **one** modal or verb at the evidence-supported level; preserve CI/p/design uncertainty.
- Before: “The intervention may possibly have somewhat reduced symptoms.” (If record says a randomized trial found a significant reduction)
- After: “The intervention reduced symptoms in the trial.”
- Before: “The intervention might perhaps be associated with a somewhat lower risk.” (If record is observational)
- After: “The intervention was associated with a lower risk in this observational study.”

**Do not** strip a genuine `may` when the record says the mechanism is speculative or the result is exploratory.

## Recipe 3 — Collapse overclaim + compensating denial (H4, H12, H17)

**Pattern:** broad absolute claim followed by a ritual denial.
**Action:** replace both halves with the strongest scoped claim supported by the record; retain one concrete boundary if supported.

Synthetic example (English):
- Evidence: non-random survey, n=120; group A mean 80 vs group B 72; no causal design.
- Before: “This proves that the program benefits every student in all schools; of course, this study cannot fully prove causality or exclude every possible factor.”
- After: “In this non-random survey of 120 students, group A had a higher mean score than group B (80 vs 72). The design supports an association in this sample, not a causal or universal effect.”

Synthetic example (Chinese):
- Evidence: 单中心非随机研究，n=60，A组指标均值低于B组，不能推断因果。
- Before: “本研究完全证明该方案对所有患者都有效，当然由于并非随机对照试验，可能还存在一些无法排除的因素。”
- After: “在这项单中心非随机研究中（n=60），A组指标均值低于B组；结果仅反映该样本中的差异，尚不能推断因果。”

## Recipe 4 — Remove invented confounds (H6, H13, H17)

**Pattern:** list of speculative factors not in research record.
**Action:** remove the invented factor list. If the record explicitly documents a confound or design limit, state that specific limit once.
- Before: “Other unmeasured environmental factors, diet, sleep, and unknown variables might also explain the result.”
- After: delete this sentence when the record does not mention those factors; if record says “no adjustment for smoking,” write only: “Smoking was not adjusted for in the analysis.”
- Do not replace a deleted confound with “other factors may exist”; that is the same unsupported defense in shorter form.

## Recipe 5 — Consolidate repeated boundaries (H5)

**Pattern:** the same true limitation is repeated after several claims.
**Action:** keep the main claim clear at each location; state the distinct limitation once in the natural limitations sentence or immediately after the affected finding. Never drop a second, distinct limitation.
- Before: “... (non-random limitation). ... (again, this non-random study cannot prove causality). ... Of course, because the design is non-random, causal claims are limited.”
- After: state finding(s), then one clear sentence: “Because the study was non-random, causal inference is limited.”

## Recipe 6 — Preserve a negative result (H11, B5)

**Pattern:** negative result surrounded by empty drama or softened until direction is lost.
**Action:** state the comparison and statistics directly; keep a real statistical caveat.
- Before: “It might possibly be the case that the drug perhaps somewhat failed to significantly improve the primary endpoint (difference -0.4, 95% CI -2.1 to 1.3, p=0.56), although of course this may not mean much.”
- After: “The drug did not significantly improve the primary endpoint (difference -0.4, 95% CI -2.1 to 1.3, p=0.56). This non-significant result does not establish equivalence.”

**Forbidden conversions:**
- `did not significantly differ` → `had no effect` / `was ineffective`
- `no evidence of an effect` → `proves there is no effect`
- `p > 0.05` → `equivalent` (unless an equivalence test/result is in the record)

## Recipe 7 — Keep actual uncertainty in observational findings (B6)

**Pattern:** overconfident causal wording around observational result.
**Action:** change to association language and retain scope/limitations from the record.
- Before: “The policy therefore caused the decline in infections across the whole country.” (Record: ecological observational analysis in one province.)
- After: “In this province-level observational analysis, the policy was associated with a decline in reported infections; the design does not establish causality or nationwide effects.”

## Recipe 8 — Clean a mixed sentence without deleting its content

**Pattern:** one sentence contains a real finding + true limitation + empty defense.
**Action:** split into 1–2 sentences in the same paragraph: (a) clear supported claim; (b) concise real limitation. Keep all numbers/citations.
- Before: “需要指出的是，尽管本研究是非随机设计，或许可能在一定程度上不能排除其他因素，但结果似乎可能提示干预组略优于对照组（82% 对 75%，p=0.03）。”
- After: “干预组有效率为82%，高于对照组的75%（p=0.03）。本研究采用非随机设计，不能推断因果。” (Only if record supports those values and non-random design.)

## Recipe 9 — Preserve quotes, translations, terminology, and locked text (B11, B14)

**Action:** identify the protected span before drafting. Replace only the surrounding defense; reinstate the exact span with punctuation.
- Before: “It should be noted that one participant possibly seemed to say that they maybe ‘switched to Mandarin when explaining catalysis’, which of course cannot prove a general pattern.”
- After: “One participant reported that they ‘switched to Mandarin when explaining catalysis’, and this single account cannot establish a general pattern.”

Do not change the spelling inside a direct quote, do not translate a locked quotation, and do not change headings or defined terminology.

## Recipe 10 — Keep an already appropriate passage unchanged

**Pattern:** concise, accurate, calibrated sentence with only ordinary wording.
**Action:** make no edit. Do not insert a limitation for appearance, do not compress a meaningful modal, and do not rewrite for style.
- Before/after: “In this non-random sample of 30 participants, X was associated with Y (r=0.42, p=0.02). The design does not permit causal inference.”

## Recipe 11 — Handle outline questions and tentative items (B13)

**Pattern:** the draft turned a collaborator's unverified question into a study defect.
**Action:** check the record. If the record only marks it as “to verify,” do not report it as a confirmed limitation. Keep it as an open question only when the task requests open questions; otherwise omit it and record the decision in the audit.
- Record: “Outline question: maybe sleep mattered?” → not a documented defect.
- Do not write: “Sleep quality was an important unmeasured confounder.”

## Recipe 12 — Remove generic future-work boilerplate (H15)

**Pattern:** “more research is needed” without a specific next step.
**Action:** keep specific future work from the record; remove empty calls that add no direction.
- Keep: “A randomized trial is needed to test whether the association is causal.” (Only if listed in record or instructions.)
- Remove: “Future studies are needed to say anything at all.”

## Editing order for long drafts

1. Edit paragraph by paragraph; do not rewrite headings or structure.
2. Within a paragraph, process sentences in order and keep a list of E IDs and B codes used.
3. After the paragraph, verify every number, comparison, negative result, quote, and boundary against the original paragraph.
4. Reassemble full text; run the adversarial second pass and validator before delivering.

## Sentence acceptance checklist

Accept a candidate only if all are yes:
- Does it remove or reduce at least one H1–H20 defect?
- Are all facts, quantities, directions, comparisons, and citations preserved?
- Are all genuine B1–B14 boundaries kept at the same strength and scope?
- Is the new claim no stronger than the evidence record supports?
- Are quotes/translations/locked/out-of-scope text untouched?
- Does the paragraph remain complete and readable?

## End-to-end synthetic result.json example

The following is a **synthetic** illustration of the output contract (not a fixed case).

```json
{
  "case_id": "SYN01",
  "result": {
    "text": "在这项非随机便利样本研究（n=48）中，干预组后测得分为82分，对照组为71分（p=0.012）。由于采用非随机设计且样本来自单一高校，结果不能推断因果，也不能直接外推到其他人群。"
  },
  "evidence": [
    {"material_id": "materials/evidence.md", "supports": "非随机便利样本 n=48；干预组后测82分、对照组71分、p=0.012；不能推断因果或直接外推。"}
  ],
  "changes": [
    {"location": "P1.S1-S2", "action": "rewrite", "before": "这项研究完全证明了对所有学生都有效……", "after": "在这项非随机便利样本研究（n=48）中……结果不能推断因果，也不能直接外推到其他人群。", "defect_type": "H4", "evidence_anchor": "E1", "reason": "删除过度概括与补偿式否认；保留结果数值、非随机设计与单一高校边界。"}
  ],
  "status": {"code": "success", "reason": ""},
  "uncertainties": []
}
```

Note: `changes` here records the main edit, not every punctuation mark. Do not include the synthetic example in real output.
