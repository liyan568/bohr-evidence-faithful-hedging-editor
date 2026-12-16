#!/usr/bin/env python3
"""Surface candidate sentences for the Evidence-Faithful Hedging Editor skill.

The scanner is deliberately conservative: it only flags sentences for human/model
review. It never edits text and never classifies a sentence as redundant by itself.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable


HEDGE_PATTERNS = [
    # English
    r"\b(?:may|might|could|possibly|perhaps|presumably|seemingly|apparently|arguably|potentially|tentatively|provisionally|somewhat|relatively)\b",
    r"\b(?:to some extent|to a certain extent|in some sense|it (?:is|should be|must be) (?:noted|emphasized|acknowledged|remembered)|it is worth noting|needless to say|of course|admittedly)\b",
    r"\b(?:cannot be (?:excluded|ruled out)|can't be (?:excluded|ruled out)|remains? (?:unclear|uncertain)|further (?:research|studies|work) (?:is|are) (?:needed|required)|more research is needed|we do not (?:claim|suggest)|does not necessarily|not necessarily|with caution|cautiously|uncertain(?:ty)?|limitations?|speculat(?:e|ion|ive)|doubt(?:ful)?|not without limitations|might not|may not|likely|unlikely|roughly)\b",
    # Chinese
    r"可能|或许|也许|大概|似乎|好像|在某种程度上|在一定程度上|某种意义上|从某种程度上|需要指出的是|值得一提的是|值得注意的是|需要说明的是|需要强调的是|当然|诚然|不可否认|不能排除|不排除|很难排除|尚不清楚|仍有待|有待进一步|需进一步研究|需要进一步研究|未来研究|后续研究|谨慎|保守地说|推测|猜测|未必|不一定|并不必然|并不一定|并非必然|难免|无可避免|局限性?|不足之处|有待商榷|存疑|怀疑|姑且|暂且|某种程度上|一定程度上|稍稍|略微|不敢断言|不足以断言|还需|尚需",
]

OVERCLAIM_PATTERNS = [
    r"\b(?:prove(?:s|d)?|definitively|conclusively|universally|without exception|for all (?:participants|patients|cases|settings|populations|conditions)|always|never|all (?:participants|patients|studies|cases|conditions|settings)|every (?:participant|patient|case)|first ever|unprecedented|completely|totally|clearly demonstrates?|establishes?|undeniably|beyond doubt)\b",
    r"证明|完全|所有|一切|无论|任何情况下|始终|必然|显然|毫无疑问|首次|前所未有|彻底|绝对|一定|必定|均能|普遍适用|放之四海而皆准|毫无疑义|确凿|铁证|充分证明|完全能够|必然导致",
]

BOILERPLATE_PATTERNS = [
    r"\b(?:needless to say|it goes without saying|it is worth noting|it should be noted|it is important to note|in conclusion|in summary|overall|on the whole|ultimately|at the end of the day|as is well known)\b",
    r"值得指出的是|值得一提的是|需要指出的是|需要说明的是|需要强调的是|总而言之|综上所述|总的来说|众所周知|毋庸置疑|不可否认",
]

PROTECTED_PATTERNS = [
    r"\b(?:non[- ]?random(?:i[sz]ed)?|observational|retrospective|prospective|single[- ]?(?:center|centre|site|institution)|small sample|sample size|limited sample|underpowered|pilot|preliminary|negative result|null result|no significant|not significant|did not differ|no difference|failed to|no evidence of|associated with|correlation|correlat\w*|confound\w*|bias\w*|missing data|self[- ]?report\w*|measurement|generaliz\w*|external validity|limitation\w*|cross[- ]?sectional|case study|model system|in vitro|in vivo|species|strain|dose|dosage|condition\w*|scope|future (?:research|studies|work)|recommend\w*|cannot (?:infer|establish|determine)\b|causal\w*|not (?:establish|imply|prove) causation|randomi[sz]ed|controlled|replicat\w*|sensitivity|specificity|robust\w*)\b",
    r"非随机化?|观察性|回顾性|前瞻性|单中心|小样本|样本量|样本规模|阴性结果|阴性|无显著|没有显著|未见显著|不显著|差异无统计学意义|未发现差异|相关性|相关|不能推断因果|不能证明因果|无法推断因果|因果|混杂|偏倚|偏差|缺失|自我报告|测量|外推|普适性|推广|局限|限制|随机|预试验|初步|横断面|案例|模型|体外|体内|物种|品系|剂量|浓度|条件|范围|未来研究|后续研究|建议|尚需|需要进一步|不能排除|排除|敏感|特异性|稳健性|复制|重复验证",
]

NEGATION_PATTERNS = [
    r"\b(?:not|no|cannot|can't|does not|do not|did not|without|never|rather than|limit\w*|uncertain\w*)\b",
    r"不能|无法|并不|并非|未|没有|不足以|局限|尚不能|难以",
]


def compile_many(patterns: Iterable[str]) -> list[re.Pattern[str]]:
    return [re.compile(p, flags=re.IGNORECASE) for p in patterns]


HEDGE_RES = compile_many(HEDGE_PATTERNS)
OVERCLAIM_RES = compile_many(OVERCLAIM_PATTERNS)
BOILERPLATE_RES = compile_many(BOILERPLATE_PATTERNS)
PROTECTED_RES = compile_many(PROTECTED_PATTERNS)
NEGATION_RES = compile_many(NEGATION_PATTERNS)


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
    candidates = [
        Path("/input/case.json"),
        Path("/app/input/case.json"),
        Path.cwd() / "case.json",
    ]
    return find_first(candidates)


def resolve_material(raw: str, case_path: Path, input_roots: list[Path]) -> Path | None:
    p = Path(raw).expanduser()
    candidates: list[Path] = []
    if p.is_absolute():
        candidates.append(p)
    else:
        candidates.extend([
            case_path.parent / p,
            case_path.parent.parent / p,
        ])
        for root in input_roots:
            candidates.append(root / p)
            candidates.append(root / "materials" / Path(raw).name)
            candidates.append(root / "cases" / Path(raw).name)
        candidates.extend([Path.cwd() / p, Path.cwd() / "materials" / Path(raw).name])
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
    # A pragmatic bilingual sentence splitter. It is only used to index prompts.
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


def score_sentence(text: str) -> dict[str, Any]:
    hedges = unique_matches(HEDGE_RES, text)
    overclaims = unique_matches(OVERCLAIM_RES, text)
    boilerplate = unique_matches(BOILERPLATE_RES, text)
    protected = unique_matches(PROTECTED_RES, text)
    negations = unique_matches(NEGATION_RES, text)
    raw_score = 2 * len(hedges) + 2 * len(overclaims) + 2 * len(boilerplate) + (1 if protected else 0)
    has_pair = bool(overclaims and (hedges or boilerplate or negations))
    if has_pair or len(hedges) >= 3 or raw_score >= 6:
        priority = "high"
    elif raw_score >= 2:
        priority = "medium"
    else:
        priority = "low"
    return {
        "priority": priority,
        "hedges": hedges,
        "overclaims": overclaims,
        "boilerplate": boilerplate,
        "protected_cues": protected,
        "negation_cues": negations,
        "sentence_score": raw_score,
    }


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
    others = [(mid, p) for mid, p in found if p not in {original, evidence}]
    return original, evidence, others


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan a manuscript for defensive-language candidates.")
    parser.add_argument("--case", help="Path to case.json (auto-detects /input/case.json when omitted)")
    parser.add_argument("--original", help="Path to original manuscript")
    parser.add_argument("--evidence", help="Path to research record / evidence.md")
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
    paragraph_scores: list[dict[str, Any]] = []
    sentence_index = 0
    protected_count = 0

    for p_idx, block in enumerate(blocks, start=1):
        sentences = iter_sentences(block)
        block_infos: list[dict[str, Any]] = []
        for s_idx, sentence in enumerate(sentences, start=1):
            sentence_index += 1
            info = score_sentence(sentence)
            if info["protected_cues"]:
                protected_count += 1
            block_infos.append({"sentence_in_paragraph": s_idx, **info, "text": sentence})

        # Mark possible overclaim/denial pairs inside the same paragraph or adjacent sentences.
        for pos, info in enumerate(block_infos):
            nearby = block_infos[max(0, pos - 1): min(len(block_infos), pos + 2)]
            info["nearby_overclaim"] = any(x["overclaims"] for x in nearby if x is not info)
            info["possible_pair"] = bool(info["overclaims"] and (info["hedges"] or info["boilerplate"] or info["negation_cues"])) or (bool(info["hedges"] or info["negation_cues"]) and info["nearby_overclaim"])
            if info["possible_pair"]:
                info["priority"] = "high"
            if info["hedges"] or info["overclaims"] or info["boilerplate"] or info["protected_cues"]:
                candidates.append({
                    "candidate_id": len(candidates) + 1,
                    "paragraph": p_idx,
                    "sentence": pos + 1,
                    **{k: v for k, v in info.items() if k != "sentence_in_paragraph"},
                })
        if any(x["overclaims"] for x in block_infos) and any((x["hedges"] or x["boilerplate"] or x["negation_cues"]) for x in block_infos):
            paragraph_scores.append({"paragraph": p_idx, "note": "contains both overclaim and hedge/denial cues"})

    if args.max_candidates and len(candidates) > args.max_candidates:
        # Keep the highest-priority candidates first, then restore original order.
        rank = {"high": 0, "medium": 1, "low": 2}
        chosen = sorted(candidates, key=lambda c: (rank.get(c["priority"], 3), -c["sentence_score"], c["paragraph"], c["sentence"]))[: args.max_candidates]
        chosen.sort(key=lambda c: (c["paragraph"], c["sentence"]))
        candidates = chosen

    evidence_lookup = []
    for mid, path in found:
        evidence_lookup.append({"material_id": mid, "resolved_path": str(path), "role": "evidence" if path == evidence else ("original" if path == original else "other")})

    result = {
        "scanner": "scan_defensive.py/v1.0",
        "case_path": str(case_path),
        "case_id": case_obj.get("case_id") or case_obj.get("id"),
        "question_id": case_obj.get("question_id"),
        "task": case_obj.get("task"),
        "output_mode": case_obj.get("output_mode"),
        "materials": evidence_lookup,
        "missing_materials": missing,
        "stats": {
            "paragraphs": len(blocks),
            "sentences": sentence_index,
            "candidates": len(candidates),
            "protected_cue_sentences": protected_count,
        },
        "paragraph_alerts": paragraph_scores,
        "candidates": candidates,
        "guidance": "Review every candidate against evidence.md and the edit instructions. Scanner hits are prompts, not verdicts; protected cues are reasons to check, not automatic keeps.",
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
        for item in evidence_lookup:
            print(f"  - [{item['role']}] {item['material_id']} -> {item['resolved_path']}")
        if missing:
            print("Missing:", ", ".join(missing))
        print("Paragraph alerts:")
        for item in paragraph_scores:
            print(f"  - P{item['paragraph']}: {item['note']}")
        print(f"Candidates: {len(candidates)} (priority: high/medium/low)")
        for c in candidates:
            matched = []
            for key in ("hedges", "overclaims", "boilerplate", "protected_cues"):
                if c.get(key):
                    matched.append(f"{key}={', '.join(c[key])}")
            if c.get("possible_pair"):
                matched.append("possible_pair=True")
            print(f"  - #{c['candidate_id']} P{c['paragraph']}.S{c['sentence']} [{c['priority']}] {'; '.join(matched)}")
            print(f"      {c['text']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

