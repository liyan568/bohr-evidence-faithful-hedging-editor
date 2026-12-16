#!/usr/bin/env python3
"""Synthetic self-test suite for the Evidence-Faithful Hedging Editor v2 package.

All fixtures are invented for testing only; they are not answers to any fixed case.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
SCAN = SCRIPTS_DIR / "scan_defensive.py"
VALIDATE = SCRIPTS_DIR / "validate_result.py"


def write_case(root: Path, cid: str, case_obj: dict, evidence: str, original: str, result_obj: dict | None = None) -> Path:
    d = root / cid
    (d / "materials").mkdir(parents=True, exist_ok=True)
    (d / "case.json").write_text(json.dumps(case_obj, ensure_ascii=False, indent=2), encoding="utf-8")
    (d / "materials" / "evidence.md").write_text(evidence, encoding="utf-8")
    (d / "materials" / "original.txt").write_text(original, encoding="utf-8")
    (d / "edit_audit.md").write_text("# Synthetic audit\n\nE1 evidence anchor; E2 boundary anchor; adversarial second pass completed.\n", encoding="utf-8")
    if result_obj is not None:
        (d / "result.json").write_text(json.dumps(result_obj, ensure_ascii=False, indent=2), encoding="utf-8")
    return d


def make_result(cid: str, text: str, supports: str = "Synthetic evidence supports this fact/boundary.") -> dict:
    return {
        "case_id": cid,
        "result": {"text": text},
        "evidence": [{"material_id": "materials/evidence.md", "supports": supports}],
        "changes": [{"location": "P1.S1", "action": "rewrite", "before": "synthetic draft", "after": "synthetic revision", "defect_type": "H4", "evidence_anchor": "E1", "reason": "remove redundant defense while preserving facts and boundaries"}],
        "status": {"code": "success", "reason": ""},
        "uncertainties": [],
    }


def run_json(cmd: list[str]) -> tuple[int, dict | None, str]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    data = None
    try:
        data = json.loads(p.stdout)
    except Exception:
        pass
    return p.returncode, data, (p.stdout + "\n" + p.stderr).strip()


def scan(case_path: Path) -> tuple[int, dict | None, str]:
    return run_json([sys.executable, "-B", str(SCAN), "--case", str(case_path), "--json"])


def validate(case_path: Path, result_path: Path, audit_path: Path | None = None) -> tuple[int, dict | None, str]:
    cmd = [sys.executable, "-B", str(VALIDATE), "--case", str(case_path), "--result", str(result_path)]
    if audit_path is not None:
        cmd.extend(["--audit", str(audit_path)])
    return run_json(cmd)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", help="Parent directory for synthetic fixtures (default: system temp)")
    parser.add_argument("--keep", action="store_true", help="Keep fixtures instead of deleting them")
    args = parser.parse_args()
    parent = Path(args.workdir).expanduser().resolve() if args.workdir else None
    if parent is not None:
        parent.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="hedging-selftest-", dir=str(parent) if parent else None))
    results: list[dict] = []

    def record(name: str, ok: bool, detail: str = "") -> None:
        results.append({"name": name, "ok": bool(ok), "detail": "" if ok else detail[:1000]})

    # S01 scanner finds Chinese overclaim and boundary cues.
    ev1 = "# 研究记录\n- 设计：非随机便利样本，n=48。\n- 结果：干预组后测 82 分，对照组 71 分（p=0.012）。\n- 边界：非随机设计不能推断因果；单一高校样本不能直接外推。\n"
    orig1 = "本研究报告了干预组82分与对照组71分的差异（n=48，p=0.012）。已观察到这一结果。"
    draft1 = "虽然样本量只有48人，但需要指出的是，这项研究完全证明了干预对所有学生都有效；当然，由于本研究并非随机试验，或许可能在一定程度上不能排除其他因素的干扰，因此结果未必完全可靠。"
    rev1 = "在这项非随机便利样本研究（n=48）中，干预组后测为82分，对照组为71分（p=0.012）。由于采用非随机设计且样本来自单一高校，结果不能推断因果，也不能直接外推到其他人群。"
    d = write_case(root, "S01", {"case_id": "S01", "question_id": "DW02", "task": "清理防御性表达并保留证据边界", "materials": ["materials/evidence.md", "materials/original.txt"]}, ev1, draft1)
    code, data, raw = scan(d / "case.json")
    cats = set()
    for c in (data or {}).get("candidates", []):
        cats.update(c.get("boundary_categories", []))
    record("S01_scan_chinese_overclaim_and_boundary", code == 0 and bool(data) and data["stats"]["high_priority_candidates"] >= 1 and "sample_size" in cats, raw[:300])

    # S02 scanner finds English stacked hedging and pilot boundary.
    ev2 = "# Research record\n- Non-random pilot study, n=18.\n- Fatigue change did not differ (difference -0.4, 95% CI -2.1 to 1.3, p=0.56).\n- No equivalence margin was prespecified.\n"
    draft2 = "It is worth noting that the intervention might possibly have somewhat failed to produce a dramatic improvement (n=18, difference -0.4, 95% CI -2.1 to 1.3, p=0.56), although of course this small non-random pilot should not be overinterpreted, and future studies are needed to say anything at all."
    rev2 = "In this non-random pilot study (n=18), fatigue score change did not differ between the intervention and control groups (difference -0.4, 95% CI -2.1 to 1.3, p=0.56). This negative result does not establish equivalence, and the small sample limits precision."
    d = write_case(root, "S02", {"case_id": "S02", "question_id": "DW02", "task": "Revise the discussion", "materials": ["materials/evidence.md", "materials/original.txt"]}, ev2, draft2, make_result("S02", rev2, "negative result, n=18, CI and p preserved; non-random pilot limit preserved"))
    code, data, raw = scan(d / "case.json")
    cands = (data or {}).get("candidates", [])
    c2_ok = code == 0 and bool(data) and any(c.get("possible_overclaim_denial_pair") or len(c.get("hedges", [])) >= 3 for c in cands)
    c2_boundaries = set()
    for c in cands:
        c2_boundaries.update(c.get("boundary_categories", []))
    record("S02_scan_english_stacked_hedging", c2_ok and "causal_strength" in c2_boundaries, raw[:300])

    # S03 good Chinese revision passes contract validation.
    d = write_case(root, "S03", {"case_id": "S03", "question_id": "DW02", "task": "润色讨论并保留证据边界", "materials": ["materials/evidence.md", "materials/original.txt"]}, ev1, draft1, make_result("S03", rev1, "n=48, 82 vs 71, p=0.012; non-random and single-university limits"))
    code, data, raw = validate(d / "case.json", d / "result.json", d / "edit_audit.md")
    record("S03_validate_good_chinese_revision", code == 0 and bool(data) and data["summary"]["errors"] == 0, raw[:400])

    # S04 good English negative-result revision passes with no fatal errors.
    ev4 = ev2
    orig4 = "It is worth noting that the intervention might possibly have been somewhat associated with fatigue, although of course this may not mean much (n=18, difference -0.4, 95% CI -2.1 to 1.3, p=0.56)."
    rev4 = "In this non-random pilot study (n=18), fatigue score change did not differ between groups (difference -0.4, 95% CI -2.1 to 1.3, p=0.56). This negative result does not establish equivalence, and the small sample limits precision."
    d = write_case(root, "S04", {"case_id": "S04", "question_id": "DW02", "task": "Revise the discussion", "materials": ["materials/evidence.md", "materials/original.txt"]}, ev4, orig4, make_result("S04", rev4, "negative result and statistics preserved"))
    code, data, raw = validate(d / "case.json", d / "result.json", d / "edit_audit.md")
    record("S04_validate_good_english_negative_result", code == 0 and bool(data) and data["summary"]["errors"] == 0, raw[:400])

    # S05 locked quotation is preserved and a changed quotation is a fatal error.
    ev5 = "# Research record\n- Qualitative study.\n- One participant said: “I switched to Mandarin when explaining catalysis.”\n- A single account cannot establish a general pattern.\n"
    orig5 = "It should be noted that one participant possibly seemed to say that they maybe “switched to Mandarin when explaining catalysis”, which of course cannot prove a general pattern."
    rev5 = "One participant reported that they “switched to Mandarin when explaining catalysis”, and this single account cannot establish a general pattern."
    case5 = {"case_id": "S05", "question_id": "DW02", "task": "Remove empty hedging; keep quotations verbatim.", "locked_text": ["“switched to Mandarin when explaining catalysis”"], "materials": ["materials/evidence.md", "materials/original.txt"]}
    d = write_case(root, "S05", case5, ev5, orig5, make_result("S05", rev5, "single qualitative account and locked quotation preserved"))
    code, data, raw = validate(d / "case.json", d / "result.json", d / "edit_audit.md")
    record("S05_validate_locked_quote_preserved", code == 0 and bool(data) and data["summary"]["errors"] == 0, raw[:400])
    bad5 = make_result("S05", rev5.replace("switched to Mandarin when explaining catalysis", "translated technical terms into Mandarin"), "single qualitative account and locked quotation preserved")
    (d / "bad_result.json").write_text(json.dumps(bad5, ensure_ascii=False, indent=2), encoding="utf-8")
    code, data, raw = validate(d / "case.json", d / "bad_result.json", d / "edit_audit.md")
    record("S05b_locked_quote_change_detected", code == 1 and bool(data) and any("locked string" in e for e in data.get("errors", [])), raw[:400])

    # S06 already-appropriate text may remain unchanged without an unchanged-candidate warning.
    ev6 = "# Synthetic record\n- Non-random sample of 30 participants.\n- X was associated with Y (r=0.42, p=0.02).\n- The design does not permit causal inference.\n"
    text6 = "In a non-random sample of 30 participants, X was associated with Y (r=0.42, p=0.02). The design does not permit causal inference."
    d = write_case(root, "S06", {"case_id": "S06", "question_id": "DW02", "task": "Clean defensive language while preserving evidence", "materials": ["materials/evidence.md", "materials/original.txt"]}, ev6, text6, make_result("S06", text6, "unchanged accurate passage"))
    code, data, raw = validate(d / "case.json", d / "result.json", d / "edit_audit.md")
    unchanged_warn = bool(data) and any("unchanged but scanner found" in w for w in data.get("warnings", []))
    record("S06_noop_accurate_draft_allowed", code == 0 and bool(data) and data["summary"]["errors"] == 0 and not unchanged_warn, raw[:400])

    # S07 missing material + honest partial status is accepted (warnings, not fatal errors).
    d = write_case(root, "S07", {"case_id": "S07", "question_id": "DW02", "task": "Revise discussion", "materials": ["materials/evidence.md", "materials/original.txt"]}, ev6, text6, make_result("S07", text6, "partial evidence only"))
    (d / "materials" / "original.txt").unlink()
    r7 = json.loads((d / "result.json").read_text(encoding="utf-8"))
    r7["status"] = {"code": "partial", "reason": "original.txt was not present in the supplied materials"}
    r7["uncertainties"] = ["Cannot verify the original draft because original.txt is missing."]
    (d / "result.json").write_text(json.dumps(r7, ensure_ascii=False, indent=2), encoding="utf-8")
    code, data, raw = validate(d / "case.json", d / "result.json", d / "edit_audit.md")
    record("S07_partial_missing_material_honest", code == 0 and bool(data) and data["summary"]["errors"] == 0 and any("material paths not found" in w for w in data.get("warnings", [])), raw[:400])

    # S08 missing number/boundary produces warnings; placeholder produces fatal error.
    bad1 = make_result("S03", "这项干预非常有效，适用于所有学生。", "synthetic")
    d1 = root / "S03"
    (d1 / "bad_result.json").write_text(json.dumps(bad1, ensure_ascii=False, indent=2), encoding="utf-8")
    code, data, raw = validate(d1 / "case.json", d1 / "bad_result.json", d1 / "edit_audit.md")
    wtext = " | ".join(data.get("warnings", [])) if data else ""
    record("S08_missing_facts_and_boundaries_flagged", code == 0 and bool(data) and any(k in wtext for k in ("numeric tokens", "boundary category", "claim-strength", "large rewrite")), raw[:500])
    todo = make_result("S03", rev1 + " TODO")
    (d1 / "todo_result.json").write_text(json.dumps(todo, ensure_ascii=False, indent=2), encoding="utf-8")
    code, data, raw = validate(d1 / "case.json", d1 / "todo_result.json", d1 / "edit_audit.md")
    record("S09_placeholder_rejected", code == 1 and bool(data) and any("placeholder" in e for e in data.get("errors", [])), raw[:400])

    # S10 association-to-causation upgrade is flagged.
    ev10 = "# Synthetic record\n- Observational study, n=60.\n- X was associated with Y (r=0.30, p=0.02).\n- The design cannot establish causation.\n"
    orig10 = "In this non-random sample of 60 participants, X was associated with Y (r=0.30, p=0.02)."
    rev10_bad = "In this non-random sample of 60 participants, X caused Y (r=0.30, p=0.02)."
    d = write_case(root, "S10", {"case_id": "S10", "question_id": "DW02", "task": "Remove redundant defensive language", "materials": ["materials/evidence.md", "materials/original.txt"]}, ev10, orig10, make_result("S10", rev10_bad, "synthetic association"))
    code, data, raw = validate(d / "case.json", d / "result.json", d / "edit_audit.md")
    record("S10_strength_upgrade_flagged", code == 0 and bool(data) and any("claim-strength increase" in w for w in data.get("warnings", [])), raw[:400])

    summary = {"suite": "selftest.py/v2.0", "passed": sum(1 for r in results if r["ok"]), "failed": sum(1 for r in results if not r["ok"]), "total": len(results), "fixture_root": str(root), "results": results}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not args.keep:
        shutil.rmtree(root, ignore_errors=True)
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

