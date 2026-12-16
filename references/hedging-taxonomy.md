# Hedging Taxonomy and Calibration Guide

This reference supports `SKILL.md`. Examples here are **synthetic** illustrations, not answers to any fixed case.

## 1. Core distinction

A cautious expression is **necessary** when it records a real design condition, scope limit, negative result, measurement limit, or uncertainty already present in the research record. It is **redundant defensive language** when it adds generic doubt, apologizes without content, repeats the same qualification without new information, invents unreported confounds, or exists only to cancel an overbroad claim.

Ask in this order:
1. What exact proposition does the sentence make?
2. Is that proposition supported by the evidence record, and at what strength?
3. Does the cautious wording add a real boundary or merely dilute the proposition?
4. Does the edit instruction require this passage/word to be preserved?
5. Is a shorter, clearer formulation available without changing facts or strength?

## 2. Patterns and actions

| ID | Pattern | Diagnostic question | Action |
|---|---|---|---|
| H1 | Empty frame ('It is worth noting that…', 'It should be noted that…', '需要指出的是…', '值得一提的是…') with no new content | Does removing the frame lose a fact, condition, or limit? | Remove the frame; keep the content if it is substantive. |
| H2 | Generic disclaimer ('This study is not without limitations', '像所有研究一样存在局限') without naming the limitation | Is a concrete limitation attached or required? | Remove if empty; if a required limitation follows, keep only that limitation in plain wording. |
| H3 | Stacked hedges ('may possibly suggest', 'might perhaps be somewhat', '或许可能在一定程度上') | How many independent uncertainties are actually present? | Compress to one modal/verb calibrated to the evidence. |
| H4 | Overclaim + compensation ('proves X for all settings; of course this cannot prove…', '这完全证明……当然这并不能……') | Does the affirmative clause exceed the record? | Replace both halves with one scoped claim at the supported strength; keep a real limitation once. |
| H5 | Repeated reassurance/doubt around the same finding | Is the same boundary stated more than once without a new condition? | State the finding clearly once and consolidate the distinct limitation once in a natural place. |
| H6 | Invented confounds or speculative outside factors ('other unmeasured variables might…') | Does the record name the factor or make it part of the research question? | Remove from the claim; do not convert an outline question into a reported defect. |
| H7 | Litotes/double negative ('not unlikely', 'cannot be excluded that it may…', '并非不可能') | Does the positive equivalent preserve the same epistemic strength? | Rewrite positively only when no distinction is lost. |
| H8 | Self-undermining afterthought ('these results are interesting, but of course they mean very little') | Does the afterthought add a distinct, supported limitation? | Remove the rhetorical self-undermining; retain any concrete boundary separately. |
| H9 | Formulaic transition or emphasis ('Importantly, it is crucial to emphasize that…') | Does the emphasis carry a real contrast or new condition? | Delete formulaic filler; keep necessary contrastive logic in plain wording. |
| H10 | Apologetic self-description ('only a preliminary attempt', 'merely a small contribution') | Is this a source-backed design status or just modesty? | Keep an evidence-backed status (e.g., preliminary/pilot) once; remove empty self-deprecation. |
| H11 | Unnecessary softening of a direct measured result | Does the record directly report the result, with no conflicting evidence? | Use a neutral reporting verb ('showed', 'was higher', 'did not differ'); do not overstate causality/generality. |
| H12 | Unsupported upgrading ('clearly demonstrates', 'proves', 'for all', '首次') paired with little or no evidence | Does the evidence support that degree and scope? | Recalibrate to the strongest supported statement. |

## 3. Must-protect content

Treat the following as protected unless the case instructions explicitly say otherwise:

- **Design and scope**: study type, setting, population/material/species/cell line, sample size, selection criteria, timing, dose, temperature, instrument, intervention/comparison, randomization, blinding.
- **Findings**: direction of every comparison, magnitude, exact statistics (n, mean, SD/SEM, CI, p, r, OR/HR/RR, effect sizes), non-significant/null findings, adverse events, missing data.
- **Evidence strength**: observational vs causal; association vs mechanism; exploratory vs confirmatory; single study vs replicated; explicitly tentative claims.
- **Genuine limitations**: non-random/convenience sample, small/underpowered sample, single center/lab/batch, self-report, measurement error, missingness, confounders, limited follow-up, restricted conditions, model-system limits.
- **Future work**: explicit suggestions or next steps from the record; do not invent new ones and do not delete required ones.
- **Citations and attribution**: author-year/numbered citations, figure/table references, quotations, translated passages, cited examples, and wording whose attribution matters.
- **Locked/verbatim text**: quoted material, code-switching examples, terminology, headings, and any span marked as out of scope or not to be edited.

## 4. Strength ladder

Use the highest level supported by the evidence record; do not climb higher just to sound confident.

| Level | Typical evidence | Chinese verbs/forms | English verbs/forms |
|---|---|---|---|
| 1. Direct observed finding | Measured result in the studied sample, clearly reported and robust within that scope | 观察/结果显示；在……中，X 高于/低于/不同于 Y；X 与 Y 相关 | observed; showed; was higher/lower; did not differ; was associated with |
| 2. Qualified finding | Observational, limited design, restricted setting, modest analysis | 在本研究样本/条件下，X 与 Y 相关；结果提示…… | in this sample/setting; was associated with; suggests |
| 3. Interpretive inference | Indirect evidence, mechanism reasoning, multi-step interpretation | 结果与……一致/提示……；可能反映…… | is consistent with; suggests; may reflect |
| 4. Explicitly tentative | Record labels as hypothesis, to-verify, or unresolved | 尚待验证；可能；有待进一步研究 | remains to be tested; may; could; further research is needed |

### Causality rule
- Randomized/controlled design or an explicit causal analysis in the record: causal wording may be justified within the studied conditions.
- Observational/non-random design or association-only result: use 'associated with' / '相关', not 'caused', 'led to', 'proves', or '证明因果'.
- Never infer causality merely because no alternative explanation is listed.

### Negative-result rule
Preserve the exact negative result and its scope. 'Did not significantly reduce' is not the same as 'had no effect'. Remove defensive filler around it, not the negative finding itself.

## 5. Synthetic worked examples

### Example A — overclaim plus compensation (Chinese)

**Synthetic record:** non-random convenience sample of 24 students; post-test score higher after the new worksheet, 78 vs 65; no causal identification; author requests a concise Discussion; do not change the numerical comparison.

**Draft:** 虽然样本量只有24人，但需要指出的是，这项研究完全证明了新学案对所有学生都有效；当然，由于本研究并非随机试验，或许可能在一定程度上不能排除其他因素的干扰，因此结果未必完全可靠。

**Good revision:** 在这项非随机便利样本研究（n=24）中，使用新学案后的后测成绩为78分，高于对照组的65分。由于研究采用非随机设计，结果应理解为该样本中的关联，尚不能推断因果效应或推广至所有学生。

Why: the direct comparison is kept; the overclaim and ritual denial are replaced by one scoped claim; the non-random and convenience design are kept once; unsubstantiated 'other factors' are not invented as a finding.

### Example B — unnecessary hedging with a real negative result (English)

**Synthetic record:** pilot study, n=18, non-random; fatigue score change did not differ between intervention and control (difference -0.4, 95% CI -2.1 to 1.3, p=0.56); no equivalence margin was prespecified.

**Draft:** It is worth noting that the intervention might possibly have somewhat failed to produce a dramatic improvement, although of course this small pilot should not be overinterpreted, and future studies are needed to say anything at all.

**Good revision:** In this non-random pilot study (n=18), fatigue score change did not differ between the intervention and control groups (difference -0.4, 95% CI -2.1 to 1.3, p=0.56). This negative result does not establish equivalence, and the small sample limits precision.

Why: the negative finding and statistics remain; the genuine pilot/non-random limitation is kept once; 'did not establish equivalence' is supported by the record; empty hedges are removed.

### Example C — protected quotation / code-switching (English)

**Synthetic record:** qualitative study; one participant said, “I switched to Mandarin when explaining catalysis”; quotes must remain verbatim.

**Draft:** It should be noted that one participant possibly seemed to say that they maybe “switched to Mandarin when explaining catalysis,” which of course cannot prove a general pattern.

**Good revision:** One participant reported that they “switched to Mandarin when explaining catalysis.” This single account cannot establish a general pattern.

Why: the quoted span is preserved exactly; redundant hedges are removed; the scope limit is stated once without changing the quote.

## 6. Red flags of over-editing

Stop and re-check if a proposed edit:
- removes a number, comparison, p-value, sample size, negative result, or direction of effect;
- deletes the only mention of a real design limitation (non-random, small sample, single site, self-report, confound, missing data);
- turns 'associated with' into 'caused', 'may' into 'does', or a negative finding into evidence of no effect;
- changes a quotation, translation, technical term, citation, or locked passage;
- adds a new confound, explanation, citation, or future study not present in the record;
- changes paragraph structure or rewrites sentences that had no defensive-language issue;
- makes the text shorter without improving clarity or evidential calibration.

## 7. Final diagnostic sentence

For every substantive sentence in the revised manuscript, one should be able to ask: **“Which line of the research record supports this claim, at this strength, in this scope?”** and get a clear answer.

