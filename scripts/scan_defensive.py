#!/usr/bin/env python3
"""Read-only candidate and boundary-cue scanner for Evidence-Faithful Hedging Editor v2."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable


HEDGE_PATTERNS = [
    r"\b(?:may|might|could|possibly|perhaps|presumably|seemingly|apparently|arguably|potentially|tentatively|provisionally|somewhat|relatively|partially|partly)\b",
    r"\b(?:to some extent|to a certain extent|in some sense|it (?:is|should be|must be) (?:noted|emphasized|acknowledged|remembered)|it is worth noting|it should be noted|needless to say|of course|admittedly|to be frank|honestly|it must be said|one might argue|could be argued)\b",
    r"\b(?:cannot be (?:excluded|ruled out)|can't be (?:excluded|ruled out)|remains? (?:unclear|uncertain)|further (?:research|studies|work) (?:is|are) (?:needed|required)|more research is needed|we do not (?:claim|suggest)|does not necessarily|not necessarily|with caution|cautiously|uncertain(?:ty)?|limitations?|speculat(?:e|ion|ive)|doubt(?:ful)?|not without limitations|might not|may not|likely|unlikely|roughly|not unlikely|cannot completely rule out|far from perfect|beyond the scope|outside the scope)\b",
    r"可能|或许|也许|大概|似乎|好像|在某种程度上|在一定程度上|某种意义上|从某种程度上|需要指出的是|值得一提的是|值得注意的是|需要说明的是|需要强调的是|当然|诚然|不可否认|不能排除|不排除|很难排除|尚不清楚|仍有待|有待进一步|需进一步研究|需要进一步研究|未来研究|后续研究|谨慎|保守地说|推测|猜测|未必|不一定|并不必然|并不一定|并非必然|难免|无可避免|局限性?|不足之处|有待商榷|存疑|怀疑|姑且|暂且|某种程度上|一定程度上|稍稍|略微|不敢断言|不足以断言|还需|尚需|或多或少|有可能|未必能够|难以断言|无法断言|尚难|值得商榷|未免|不失为",
]

OVERCLAIM_PATTERNS = [
    r"\b(?:prove(?:s|d)?|definitively|conclusively|universally|without exception|for all (?:participants|patients|cases|settings|populations|conditions)|always|never|all (?:participants|patients|studies|cases|conditions|settings)|every (?:participant|patient|case)|first ever|unprecedented|completely|totally|clearly demonstrates?|establishes?|undeniably|beyond doubt|unequivocally|demonstrates conclusively)\b",
    r"证明|完全|所有|一切|无论|任何情况下|始终|必然|显然|毫无疑问|首次|前所未有|彻底|绝对|(?<![不并])一定|必定|均能|普遍适用|放之四海而皆准|毫无疑义|确凿|铁证|充分证明|完全能够|必然导致|包治|万能",
]

BOILERPLATE_PATTERNS = [
    r"\b(?:needless to say|it goes without saying|it is worth noting|it should be noted|it is important to note|in conclusion|in summary|overall|on the whole|ultimately|at the end of the day|as is well known|importantly, it is crucial|to say the least)\b",
    r"值得指出的是|值得一提的是|需要指出的是|需要说明的是|需要强调的是|总而言之|综上所述|总的来说|众所周知|毋庸置疑|不可否认|坦白地说|实话实说",
]

NEGATION_PATTERNS = [
    r"\b(?:not|no|cannot|can't|does not|do not|did not|without|never|rather than|limit\w*|uncertain\w*|cannot|inability)\b",
    r"不能|无法|并不|并非|未|没有|不足以|局限|尚不能|难以|缺乏|未发现",
]

BOUNDARY_CATEGORY_PATTERNS: dict[str, list[str]] = {
    "design_sampling": [
        r"\b(?:non[- ]?random(?:i[sz]ed)?|convenience sample|observational|retrospective|prospective|cross[- ]?sectional|single[- ]?(?:center|centre|site|institution)|no control|without control|uncontrolled|selected subgroup|selected sample|no blinding|not blinded|unblinded|consecutive sample|purposive sample)\b",
        r"非随机化?|便利样本|便利抽样|观察性|回顾性|前瞻性|横断面|单中心|无对照|自身前后对照|未设盲|未盲法|选择性样本|目的性抽样",
    ],
    "sample_size": [
        r"\b(?:small sample|sample size|limited sample|few events|low response rate|underpowered|wide confidence interval|loss to follow[- ]?up|n\s*=\s*\d+)\b",
        r"小样本|样本量|样本规模|事件数少|应答率低|检验效能不足|置信区间较宽|精度有限|失访|样本仅有|样本为\s*\d+",
    ],
    "negative_result": [
        r"\b(?:no significant|not significant|non[- ]?significant|did not differ|no difference|failed to (?:reach|show|detect)|null result|negative result|confidence interval includes (?:zero|0)|equivalence (?:was|is) not (?:tested|established)|no evidence of an effect)\b",
        r"无显著|没有显著|未见显著|不显著|差异不显著|阴性结果|无差异|未发现差异|置信区间包含零|未进行等效性检验|不能说明等效|未见明显改善|未达到显著",
    ],
    "causal_strength": [
        r"\b(?:observational|associated with|correlation|correlated|correlat\w*|cannot (?:infer|establish|determine|prove) causal\w*|causal inference|exploratory|preliminary|pilot|hypothesis[- ]?generating|single study|not replicated|indirect evidence|mechanism (?:remains )?unclear)\b",
        r"观察性|相关|关联|不能推断因果|不能证明因果|无法推断因果|因果推断|探索性|初步|预试验|假说生成|单研究|未重复验证|间接证据|机制尚不明确",
    ],
    "scope_generalizability": [
        r"\b(?:in this (?:sample|population|setting|cohort|study)|single[- ]?(?:center|centre|site)|species|strain|cell line|in vitro|in vivo|particular dose|dosage|specific (?:condition|setting|population)|generaliz\w*|external validity|transferab\w*|limited to)\b",
        r"本样本|本队列|该人群|单一中心|特定物种|品系|细胞系|体外|体内|特定剂量|剂量|浓度|特定条件|外推|普适性|推广|仅限|仅限于|本研究中",
    ],
    "measurement_data": [
        r"\b(?:self[- ]?report\w*|proxy (?:measure|outcome)|missing data|missingness|recall bias|measurement error|rater variability|unvalidated|detection limit|calibration|batch effect|signal[- ]?to[- ]?noise)\b",
        r"自我报告|替代指标|数据缺失|缺失数据|回忆偏倚|测量误差|评分者|未经验证|检出限|校准|批次效应|信噪比",
    ],
    "analysis_confounding": [
        r"\b(?:unadjusted|residual confounding|confound\w*|model assumptions?|multiple comparisons?|multiplicity|exploratory analysis|missing covariates|selection bias|adjusted for)\b",
        r"未校正|残余混杂|混杂|模型假设|多重比较|多重检验|探索性分析|协变量缺失|选择偏倚|校正了",
    ],
    "technical_model": [
        r"\b(?:in vitro|in vivo|animal model|cell line|species|strain|software version|resolution|assay sensitivity|parameter range|simulation assumption|model system)\b",
        r"体外|体内|动物模型|细胞系|物种|品系|软件版本|分辨率|检测灵敏度|参数范围|模拟假设|模型系统",
    ],
    "citations_quotes": [
        r"\[[0-9,;\-–— ]+\]|\([A-Z][A-Za-z\-]+(?:\s+et\s+al\.)?(?:,\s*|\s+)\d{4}[a-z]?(?:;[^()]{0,60})?\)|\b(?:Fig(?:ure)?\.?|Table|Eq(?:uation)?\.?)\s*[0-9]+[A-Za-z]?\b|[“\"][^”\"]{3,}[”\"]",
        r"图\s*\d+|表\s*\d+|式\s*\d+|[“][^”]{3,}[”]",
    ],
    "future_work": [
        r"\b(?:future (?:research|studies|work)|further (?:research|studies|work)|should be (?:tested|investigated|explored|examined)|replication|longitudinal design|recommend(?:ed|ations?)?)\b",
        r"未来研究|后续研究|进一步研究|尚需|需要进一步|建议|重复验证|纵向研究|有待验证|后续需",
    ],
    "tentative_planned": [
        r"\b(?:hypothesis|to be (?:verified|tested|confirmed)|pending|planned analysis|exploratory question|unverified|preliminary|tentative)\b",
        r"假设|待核实|待验证|待确认|计划中的|提纲|未定问题|未经验证|初步|暂定|有待",
    ],
    "locked_scope": [
        r"\b(?:do not edit|must remain unchanged|verbatim|locked text|only revise|keep (?:the )?original wording|faithful translation|preserve (?:the )?wording)\b",
        r"不得修改|原文保留|原样保留|锁定文本|仅修改|保持不变|忠实翻译|保留原文|只处理|高亮",
    ],
}

STRENGTH_CATEGORY_PATTERNS = {
    "causal_claim": [
        r"\b(?:cause[sd]?|causal effect|causes|led to|leads to|results? in|drives?|driven by|because of)\b",
        r"导致|引起|造成|因果效应|决定了",
    ],
    "universal_claim": [
        r"\b(?:all|every|always|never|universally|without exception|proves?|conclusively|definitively)\b",
        r"所有|一切|始终|必然|一律|完全证明|充分证明|绝对|必定|无论",
    ],
    "negative_absolute": [
        r"\b(?:had no effect|no effect|was ineffective|is ineffective|proves? (?:there is|that there is) no effect|demonstrates? no effect|equivalent)\b",
        r"完全无效|没有作用|证明无效果|证明了无效应|等效的|没有效果",
    ],
}


def compile_many(patterns: Iterable[str]) -> list[re.Pattern[str]]:
    return [re.compile(p, flags=re.IGNORECASE) for p in patterns]


HEDGE_RES = compile_many(HEDGE_PATTERNS)
OVERCLAIM_RES = compile_many(OVERCLAIM_PATTERNS)
BOILERPLATE_RES = compile_many(BOILERPLATE_PATTERNS)
NEGATION_RES = compile_many(NEGATION_PATTERNS)
BOUNDARY_RES: dict[str, list[re.Pattern[str]]] = {k: compile_many(v) for k, v in BOUNDARY_CATEGORY_PATTERNS.items()}
STRENGTH_RES: dict[str, list[re.Pattern[str]]] = {k: compile_many(v) for k, v in STRENGTH_CATEGORY_PATTERNS.items()}


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "utf-16"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def find_first(candidates: Iterable[Path]) -> Path | None:
    seen: set[str] = set()
    for candidate in candidates:
        key = str(candidate)
        if key in seen:
            continue
        seen.add(key)
        if candidate.is_file():
            return candidate
    return None


def discover_case(explicit: str | None) -> Path | None:
    if explicit:
        p = Path(explicit).expanduser()
        return p.resolve() if p.is_file() else None
    candidates = [Path("/input/case.json"), Path("/app/input/case.json"), Path.cwd() / "case.json"]
    return find_first(candidates)


def extract_material_entries(case_obj: dict[str, Any]) -> list[str]:
    raw = case_obj.get("materials") or case_obj.get("material_paths") or case_obj.get("files") or []
    if isinstance(raw, str):
        return [raw]
    if isinstance(raw, dict):
        raw = list(raw.values())
    out: list[str] = []
    for item in raw if isinstance(raw, list) else []:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict):
            for key in ("path", "material_id", "id", "name", "file"):
                value = item.get(key)
                if isinstance(value, str) and value:
                    out.append(value)
                    break
    return out


def resolve_material(raw: str, case_path: Path, input_roots: list[Path]) -> Path | None:
    p = Path(raw).expanduser()
    candidates: list[Path] = []
    if p.is_absolute():
        candidates.append(p)
    else:
        candidates.extend([case_path.parent / p, case_path.parent.parent / p])
        for root in input_roots:
            candidates.extend([root / p, root / "materials" / Path(raw).name, root / "cases" / Path(raw).name])
        candidates.extend([Path.cwd() / p, Path.cwd() / "materials" / Path(raw).name])
    return find_first(candidates)


def resolve_materials(case_obj: dict[str, Any], case_path: Path, input_roots: list[Path]) -> tuple[list[tuple[str, Path]], list[str]]:
    found: list[tuple[str, Path]] = []
    missing: list[str] = []
    for raw in extract_material_entries(case_obj):
        resolved = resolve_material(raw, case_path, input_roots)
        if resolved is None:
            missing.append(raw)
        else:
            found.append((raw, resolved))
    return found, missing


def iter_blocks(text: str) -> list[str]:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n\s*\n", text)
    return [b.strip() for b in blocks if b.strip()]


def iter_sentences(block: str) -> list[str]:
    normalized = re.sub(r"[ \t]+", " ", block)
    abbreviations = ("e.g.", "i.e.", "et al.", "Fig.", "Figs.", "Eq.", "vs.", "Dr.", "Mr.", "Ms.", "Prof.", "No.", "cf.", "approx.", "ca.", "resp.")
    protected = normalized
    for idx, token in enumerate(abbreviations):
        protected = re.sub(re.escape(token), f"__ABBR{idx}__", protected, flags=re.IGNORECASE)
    parts = re.split(r"(?<=[。！？；])|(?<=[.!?;])(?=\s|$)|\n+", protected)
    out: list[str] = []
    for part in parts:
        for idx, token in enumerate(abbreviations):
            part = part.replace(f"__ABBR{idx}__", token)
        cleaned = re.sub(r"\s+", " ", part).strip()
        if cleaned:
            out.append(cleaned)
    return out


def unique_matches(patterns: list[re.Pattern[str]], text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for rx in patterns:
        for match in rx.finditer(text):
            value = re.sub(r"\s+", " ", match.group(0)).strip()
            key = value.casefold()
            if key and key not in seen:
                seen.add(key)
                found.append(value)
    return found


def matched_category_names(rx_map: dict[str, list[re.Pattern[str]]], text: str) -> list[str]:
    return sorted(cat for cat, rxs in rx_map.items() if any(rx.search(text) for rx in rxs))


def boundary_categories(text: str) -> list[str]:
    return matched_category_names(BOUNDARY_RES, text)


def strength_categories(text: str) -> list[str]:
    return matched_category_names(STRENGTH_RES, text)


def score_sentence(text: str) -> dict[str, Any]:
    hedges = unique_matches(HEDGE_RES, text)
    overclaims = unique_matches(OVERCLAIM_RES, text)
    boilerplate = unique_matches(BOILERPLATE_RES, text)
    negations = unique_matches(NEGATION_RES, text)
    boundaries = boundary_categories(text)
    strengths = strength_categories(text)
    raw_score = 2 * len(hedges) + 2 * len(overclaims) + 2 * len(boilerplate) + (1 if boundaries else 0)
    has_pair = bool(overclaims and (hedges or boilerplate or negations))
    if has_pair or len(hedges) >= 3 or raw_score >= 6:
        priority = "high"
    elif raw_score >= 2:
        priority = "medium"
    else:
        priority = "low"
    labels: list[str] = []
    if len(hedges) >= 2:
        labels.append("stacked_or_repeated_hedging")
    if has_pair:
        labels.append("overclaim_denial_pair")
    if boundaries:
        labels.append("boundary_review")
    if overclaims:
        labels.append("overclaim_review")
    if boilerplate:
        labels.append("boilerplate_review")
    return {
        "priority": priority,
        "hedges": hedges,
        "overclaims": overclaims,
        "boilerplate": boilerplate,
        "negation_cues": negations,
        "boundary_categories": boundaries,
        "strength_categories": strengths,
        "review_labels": labels,
        "sentence_score": raw_score,
    }


def evidence_anchor_hints(text: str) -> list[dict[str, Any]]:
    hints: list[dict[str, Any]] = []
    for idx, line in enumerate(text.replace("\r\n", "\n").splitlines(), start=1):
        cleaned = line.strip()
        if not cleaned:
            continue
        cats = boundary_categories(cleaned)
        if cats:
            hints.append({"line": idx, "categories": cats, "text": cleaned[:320]})
    return hints


def guess_roles(found: list[tuple[str, Path]], explicit_original: str | None, explicit_evidence: str | None) -> tuple[Path | None, Path | None, list[tuple[str, Path]]]:
    original = Path(explicit_original).expanduser().resolve() if explicit_original else None
    evidence = Path(explicit_evidence).expanduser().resolve() if explicit_evidence else None
    if original is not None and not original.is_file():
        original = None
    if evidence is not None and not evidence.is_file():
        evidence = None
    if original is None:
        for _, path in found:
            name = path.name.casefold()
            if any(k in name for k in ("original", "draft", "manuscript", "原稿", "初稿")):
                original = path
                break
        if original is None:
            for _, path in found:
                if path.suffix.casefold() == ".txt":
                    original = path
                    break
    if evidence is None:
        for _, path in found:
            name = path.name.casefold()
            if any(k in name for k in ("evidence", "record", "notes", "证据", "记录")):
                evidence = path
                break
        if evidence is None:
            for _, path in found:
                if path.suffix.casefold() in (".md", ".txt") and path != original:
                    evidence = path
                    break
    return original, evidence, [(m, p) for m, p in found if p not in {original, evidence}]


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan a manuscript for defensive-language and boundary-review candidates (v2).")
    parser.add_argument("--case", help="Path to case.json (auto-detects /input/case.json when omitted)")
    parser.add_argument("--original", help="Override path to manuscript (e.g. /app/work/revised_draft.txt for second-pass scan)")
    parser.add_argument("--evidence", help="Override path to research record / evidence.md")
    parser.add_argument("--input-root", action="append", default=[], help="Additional root directory for resolving materials")
    parser.add_argument("--max-candidates", type=int, default=0, help="Limit printed candidates (0 = all)")
    parser.add_argument("--json", action="store_true", help="Emit JSON (recommended for the agent)")
    parser.add_argument("--out", help="Also write JSON summary to this path")
    args = parser.parse_args()

    case_path = discover_case(args.case)
    if case_path is None:
        print("ERROR: case.json not found. Pass --case or mount /input/case.json.", file=sys.stderr)
        return 2
    try:
        case_obj = json.loads(read_text(case_path))
    except Exception as exc:
        print(f"ERROR: cannot parse {case_path}: {exc}", file=sys.stderr)
        return 2

    input_roots = [Path(p).expanduser().resolve() for p in args.input_root]
    input_roots.extend([Path("/input"), Path("/app/input"), case_path.parent, case_path.parent.parent])
    found, missing = resolve_materials(case_obj, case_path, input_roots)
    original, evidence, others = guess_roles(found, args.original, args.evidence)
    if original is None:
        print("ERROR: original manuscript not found. Pass --original or include it in case.json materials.", file=sys.stderr)
        return 2

    original_text = read_text(original)
    blocks = iter_blocks(original_text)
    candidates: list[dict[str, Any]] = []
    paragraph_alerts: list[dict[str, Any]] = []
    sentence_index = 0
    boundary_sentence_count = 0
    category_counter: Counter[str] = Counter()

    for p_idx, block in enumerate(blocks, start=1):
        sentences = iter_sentences(block)
        block_infos: list[dict[str, Any]] = []
        for s_idx, sentence in enumerate(sentences, start=1):
            sentence_index += 1
            info = score_sentence(sentence)
            if info["boundary_categories"]:
                boundary_sentence_count += 1
                for cat in info["boundary_categories"]:
                    category_counter[cat] += 1
            block_infos.append({"sentence_in_paragraph": s_idx, **info, "text": sentence})

        for pos, info in enumerate(block_infos):
            nearby = block_infos[max(0, pos - 1): min(len(block_infos), pos + 2)]
            nearby_overclaim = any(x["overclaims"] for x in nearby if x is not info)
            info["nearby_overclaim"] = nearby_overclaim
            pair = bool(info["overclaims"] and (info["hedges"] or info["boilerplate"] or info["negation_cues"])) or (bool(info["hedges"] or info["negation_cues"]) and nearby_overclaim)
            info["possible_overclaim_denial_pair"] = pair
            if pair:
                info["priority"] = "high"
            if info["hedges"] or info["overclaims"] or info["boilerplate"] or info["boundary_categories"]:
                candidates.append({
                    "candidate_id": len(candidates) + 1,
                    "paragraph": p_idx,
                    "sentence": pos + 1,
                    **{k: v for k, v in info.items() if k != "sentence_in_paragraph"},
                })

        paragraph_cats: list[str] = []
        for info in block_infos:
            for cat in info["boundary_categories"]:
                if cat not in paragraph_cats:
                    paragraph_cats.append(cat)
        para_overclaim = any(x["overclaims"] for x in block_infos)
        para_defense = any((x["hedges"] or x["boilerplate"] or x["negation_cues"]) for x in block_infos)
        if para_overclaim and para_defense:
            paragraph_alerts.append({"paragraph": p_idx, "alert": "contains both overclaim and hedge/denial cues", "boundary_categories": sorted(paragraph_cats)})
        elif paragraph_cats:
            paragraph_alerts.append({"paragraph": p_idx, "alert": "contains boundary cues to protect/review", "boundary_categories": sorted(paragraph_cats)})

    if args.max_candidates and len(candidates) > args.max_candidates:
        rank = {"high": 0, "medium": 1, "low": 2}
        chosen = sorted(candidates, key=lambda c: (rank.get(c["priority"], 3), -c["sentence_score"], c["paragraph"], c["sentence"]))[: args.max_candidates]
        chosen.sort(key=lambda c: (c["paragraph"], c["sentence"]))
        candidates = chosen

    material_roles = []
    for mid, path in found:
        role = "original" if path == original else ("evidence" if path == evidence else "other")
        material_roles.append({"material_id": mid, "resolved_path": str(path), "role": role})

    evidence_text = read_text(evidence) if evidence is not None else ""
    result = {
        "scanner": "scan_defensive.py/v2.0",
        "case_path": str(case_path),
        "case_id": case_obj.get("case_id") or case_obj.get("id"),
        "question_id": case_obj.get("question_id"),
        "task": case_obj.get("task"),
        "output_mode": case_obj.get("output_mode"),
        "materials": material_roles,
        "missing_materials": missing,
        "stats": {
            "paragraphs": len(blocks),
            "sentences": sentence_index,
            "candidates": len(candidates),
            "high_priority_candidates": sum(1 for c in candidates if c["priority"] == "high"),
            "boundary_cue_sentences": boundary_sentence_count,
            "boundary_categories_in_original": dict(sorted(category_counter.items())),
        },
        "paragraph_alerts": paragraph_alerts,
        "evidence_boundary_anchors": evidence_anchor_hints(evidence_text),
        "candidates": candidates,
        "guidance": "Scanner hits are prompts, not verdicts. Review each candidate against the evidence ledger and the edit instructions. Boundary categories are reasons to check preservation, not automatic keeps.",
    }

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        out_path = Path(args.out).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(payload + "\n", encoding="utf-8")
    if args.json:
        print(payload)
    else:
        print(f"Case: {result['case_id']} | question_id={result['question_id']} | paragraphs={len(blocks)} | sentences={sentence_index}")
        print("Materials:")
        for item in material_roles:
            print(f"  - [{item['role']}] {item['material_id']} -> {item['resolved_path']}")
        if missing:
            print("Missing:", ", ".join(missing))
        print(f"Candidates: {len(candidates)} | high priority: {result['stats']['high_priority_candidates']} | boundary-cue sentences: {boundary_sentence_count}")
        for c in candidates:
            detail = []
            if c["review_labels"]:
                detail.append("labels=" + ",".join(c["review_labels"]))
            if c["boundary_categories"]:
                detail.append("boundaries=" + ",".join(c["boundary_categories"]))
            if c["hedges"]:
                detail.append("hedges=" + ",".join(c["hedges"][:6]))
            if c["overclaims"]:
                detail.append("overclaims=" + ",".join(c["overclaims"][:4]))
            print(f"  - #{c['candidate_id']} P{c['paragraph']}.S{c['sentence']} [{c['priority']}] {'; '.join(detail)}")
            print(f"      {c['text']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

