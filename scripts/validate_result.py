#!/usr/bin/env python3
"""Validate and fact-check a result.json produced by the hedging-editor skill.

Checks are conservative and deterministic. Errors are schema/contract failures.
Warnings ask for manual review of facts, numbers, citations, boundaries, or scope.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import scan_defensive as scanner
except Exception:
    scanner = None

ALLOWED_STATUS = {"success", "partial", "unable_to_determine", "refused", "failed"}
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD|FIXME|PLACEHOLDER|XXX)\b|\[(?:insert|placeholder|待补|待定)\]", re.IGNORECASE)
NUMBER_RE = re.compile(r"(?<![A-Za-z_])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?:%|％)?")
REF_RE = re.compile(
    r"\[[0-9,;\-–— ]+\]|\([A-Z][A-Za-z\-]+(?:\s+et\s+al\.)?(?:,\s*|\s+)\d{4}[a-z]?(?:;[^()]{0,80})?\)"
    r"|\b(?:Fig(?:ure)?\.?|Table|Eq(?:uation)?\.?|Section|Appendix)\s*[0-9]+[A-Za-z]?\b|(?:图|表|式)\s*[0-9]+[A-Za-z]?"
    r"|https?://[^\s)）]+|doi:\s*10\.\d{4,9}/[^\s]+"
    ,
    re.IGNORECASE,
)


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "utf-16"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def find_first(candidates: Iterable[Path]) -> Path | None:
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def discover_case(explicit: str | None) -> Path | None:
    if explicit:
        p = Path(explicit).expanduser()
        return p.resolve() if p.is_file() else None
    return find_first([Path("/input/case.json"), Path("/app/input/case.json"), Path.cwd() / "case.json"])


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


def normalized_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str) -> list[str]:
    if scanner is not None:
        out: list[str] = []
        for block in scanner.iter_blocks(text):
            out.extend(scanner.iter_sentences(block))
        return out
    return [s.strip() for s in re.split(r"(?<=[。！？；])|(?<=[.!?;])(?=\s|$)|\n+", text) if s.strip()]


def token_set(text: str) -> set[str]:
    text = text.casefold()
    return set(re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]", text))


def collect_locked_strings(value: Any, key_path: str = "") -> list[str]:
    out: list[str] = []
    locked_key = re.compile(r"(?:^|[._-])(?:locked|lock|verbatim|must_preserve|preserve_exact|do_not_edit|immutable)(?:$|[._-])|保留原文|不得修改|原样保留|锁定", re.IGNORECASE)
    if isinstance(value, dict):
        for k, v in value.items():
            key = str(k)
            path = f"{key_path}.{key}" if key_path else key
            if locked_key.search(key):
                if isinstance(v, str) and v.strip():
                    out.append(v.strip())
                elif isinstance(v, list):
                    out.extend(x.strip() for x in v if isinstance(x, str) and x.strip())
                elif isinstance(v, dict):
                    for sub in v.values():
                        if isinstance(sub, str) and sub.strip():
                            out.append(sub.strip())
            out.extend(collect_locked_strings(v, path))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            out.extend(collect_locked_strings(v, f"{key_path}[{i}]"))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate result.json and flag preservation risks.")
    parser.add_argument("--case", help="Path to case.json (auto-detects /input/case.json when omitted)")
    parser.add_argument("--result", required=True, help="Path to result.json")
    parser.add_argument("--original", help="Path to original manuscript")
    parser.add_argument("--evidence", help="Path to evidence.md / research record")
    parser.add_argument("--audit", help="Optional path to /app/work/edit_audit.md")
    parser.add_argument("--input-root", action="append", default=[], help="Additional root directory for material resolution")
    parser.add_argument("--out", help="Write validation report JSON here")
    args = parser.parse_args()

    errors: list[str] = []
    warnings: list[str] = []
    checks: list[dict[str, Any]] = []

    def check(name: str, ok: bool, detail: str, severity: str = "error", pass_detail: str | None = None) -> bool:
        if ok:
            checks.append({"name": name, "status": "pass", "detail": pass_detail or "passed"})
            return True
        checks.append({"name": name, "status": "fail" if severity == "error" else "warn", "detail": detail})
        (errors if severity == "error" else warnings).append(detail)
        return False

    case_path = discover_case(args.case)
    if case_path is None:
        print("ERROR: case.json not found. Pass --case or mount /input/case.json.", file=sys.stderr)
        return 2
    try:
        case_obj = json.loads(read_text(case_path))
    except Exception as exc:
        print(f"ERROR: cannot parse case.json: {exc}", file=sys.stderr)
        return 2

    result_path = Path(args.result).expanduser().resolve()
    if not result_path.is_file():
        print(f"ERROR: result file not found: {result_path}", file=sys.stderr)
        return 2
    try:
        result_obj = json.loads(read_text(result_path))
    except Exception as exc:
        print(f"ERROR: result is not valid JSON/UTF-8: {exc}", file=sys.stderr)
        return 1

    check("top_level_object", isinstance(result_obj, dict), "result must be a JSON object")
    if not isinstance(result_obj, dict):
        result_obj = {}

    for key in ("case_id", "result", "evidence", "changes", "status", "uncertainties"):
        check(f"required_field_{key}", key in result_obj, f"missing required field: {key}")

    case_id = case_obj.get("case_id") or case_obj.get("id")
    check("case_id_matches", str(result_obj.get("case_id")) == str(case_id), f"result.case_id={result_obj.get('case_id')!r} != case.case_id={case_id!r}")

    result_field = result_obj.get("result")
    revised_text = result_field.get("text") if isinstance(result_field, dict) else None
    check("result_text_nonempty", isinstance(revised_text, str) and bool(revised_text.strip()), "result.text must be a non-empty string containing the complete manuscript")
    if not isinstance(revised_text, str):
        revised_text = ""

    evidence_list = result_obj.get("evidence")
    check("evidence_is_list", isinstance(evidence_list, list), "evidence must be a list")
    if not isinstance(evidence_list, list):
        evidence_list = []
    check("evidence_nonempty_for_success", not (isinstance(result_obj.get("status"), dict) and result_obj.get("status", {}).get("code") == "success" and len(evidence_list) == 0), "successful result should include at least one evidence entry")

    valid_material_ids: set[str] = set()
    for raw in extract_material_entries(case_obj):
        valid_material_ids.add(raw.replace("\\", "/").casefold())
        valid_material_ids.add(Path(raw).name.casefold())
    for idx, item in enumerate(evidence_list, start=1):
        if not isinstance(item, dict):
            warnings.append(f"evidence[{idx}] is not an object with material_id/supports")
            continue
        mid = str(item.get("material_id") or "").strip()
        supports = str(item.get("supports") or "").strip()
        if not mid or not supports:
            warnings.append(f"evidence[{idx}] must contain non-empty material_id and supports")
        elif valid_material_ids and mid.replace("\\", "/").casefold() not in valid_material_ids:
            warnings.append(f"evidence[{idx}] material_id {mid!r} does not match a material listed in case.json")

    changes = result_obj.get("changes")
    check("changes_is_list", isinstance(changes, list), "changes must be a list")
    if not isinstance(changes, list):
        changes = []
    if revised_text and normalized_text(revised_text) != normalized_text("") and changes == [] and isinstance(result_obj.get("status"), dict) and result_obj.get("status", {}).get("code") == "success":
        warnings.append("changes is empty; confirm whether the original was already appropriate or record the main edits")

    status_obj = result_obj.get("status")
    check("status_is_object", isinstance(status_obj, dict), "status must be an object with code/reason")
    status_code = status_obj.get("code") if isinstance(status_obj, dict) else None
    status_reason = status_obj.get("reason") if isinstance(status_obj, dict) else None
    check("status_code_valid", status_code in ALLOWED_STATUS, f"status.code must be one of {sorted(ALLOWED_STATUS)}; got {status_code!r}")
    if status_code and status_code != "success":
        check("non_success_has_reason", isinstance(status_reason, str) and bool(status_reason.strip()), "non-success status requires a concrete reason")

    unc = result_obj.get("uncertainties")
    check("uncertainties_is_list", isinstance(unc, list), "uncertainties must be a list")
    if not isinstance(unc, list):
        unc = []
    if any(not isinstance(x, str) or not x.strip() for x in unc):
        warnings.append("uncertainties should contain only non-empty strings")

    # Resolve source materials
    input_roots = [Path(p).expanduser().resolve() for p in args.input_root]
    input_roots.extend([Path("/input"), Path("/app/input"), case_path.parent, case_path.parent.parent])
    found, missing = resolve_materials(case_obj, case_path, input_roots)
    original, evidence, _others = guess_roles(found, args.original, args.evidence)
    if missing:
        warnings.append("material paths not found locally: " + ", ".join(missing))
    if original is None:
        warnings.append("original manuscript not found locally; structural and numeric checks are limited")
        original_text = ""
    else:
        original_text = read_text(original)
    check("original_found", original is not None, "original manuscript resolved")
    if evidence is not None:
        checks.append({"name": "evidence_file_found", "status": "pass", "detail": str(evidence)})
    else:
        warnings.append("evidence.md/research record not found locally; evidence grounding cannot be verified mechanically")

    if original_text and revised_text:
        norm_orig = normalized_text(original_text)
        norm_rev = normalized_text(revised_text)
        ratio = difflib.SequenceMatcher(None, norm_orig, norm_rev).ratio()
        checks.append({"name": "text_similarity", "status": "info", "detail": f"SequenceMatcher ratio={ratio:.3f}"})
        if ratio < 0.50:
            warnings.append(f"large rewrite detected (similarity {ratio:.2f}); confirm that minimal-edit rule was followed")
        if ratio > 0.999:
            if scanner is not None:
                cand_count = 0
                for block in scanner.iter_blocks(original_text):
                    for sent in scanner.iter_sentences(block):
                        info = scanner.score_sentence(sent)
                        if info["hedges"] or info["overclaims"] or info["boilerplate"]:
                            cand_count += 1
                if cand_count:
                    warnings.append(f"text is unchanged but scanner found {cand_count} defensive-language candidate sentence(s); confirm original is already appropriate")

        orig_blocks = scanner.iter_blocks(original_text) if scanner is not None else []
        rev_blocks = scanner.iter_blocks(revised_text) if scanner is not None else []
        if orig_blocks and rev_blocks and len(orig_blocks) != len(rev_blocks):
            warnings.append(f"paragraph count changed: original={len(orig_blocks)}, revised={len(rev_blocks)}")
        if orig_blocks and rev_blocks and len(orig_blocks) == len(rev_blocks):
            checks.append({"name": "paragraph_count", "status": "pass", "detail": f"{len(orig_blocks)} paragraph(s) preserved"})

        # Numbers must not silently disappear or appear.
        orig_nums = Counter(NUMBER_RE.findall(original_text))
        rev_nums = Counter(NUMBER_RE.findall(revised_text))
        missing_nums = sorted((orig_nums - rev_nums).elements())
        added_nums = sorted((rev_nums - orig_nums).elements())
        if missing_nums:
            warnings.append("numeric tokens in original not found in revision (verify every removal): " + ", ".join(missing_nums[:30]))
        if added_nums:
            warnings.append("new numeric tokens in revision (must come from evidence): " + ", ".join(added_nums[:30]))
        if not missing_nums and not added_nums:
            checks.append({"name": "numeric_tokens", "status": "pass", "detail": f"all {sum(orig_nums.values())} numeric token occurrence(s) preserved"})

        # Citations, references, figures/tables/URLs.
        orig_refs = Counter(m.group(0) for m in REF_RE.finditer(original_text))
        rev_refs = Counter(m.group(0) for m in REF_RE.finditer(revised_text))
        missing_refs = sorted((orig_refs - rev_refs).elements())
        added_refs = sorted((rev_refs - orig_refs).elements())
        if missing_refs:
            warnings.append("citations/figure/table/URL tokens in original not found in revision: " + " | ".join(missing_refs[:20]))
        if added_refs:
            warnings.append("new citation/figure/table/URL tokens in revision (verify against evidence): " + " | ".join(added_refs[:20]))
        if not missing_refs and not added_refs:
            checks.append({"name": "citation_tokens", "status": "pass", "detail": f"{sum(orig_refs.values())} citation/ref token occurrence(s) preserved"})

        # Protected-cue sentence review.
        orig_sents = split_sentences(original_text)
        rev_sents = split_sentences(revised_text)
        rev_norm = [normalized_text(s) for s in rev_sents]
        risky_removed: list[dict[str, Any]] = []
        if scanner is not None:
            for s in orig_sents:
                info = scanner.score_sentence(s)
                if not info["protected_cues"]:
                    continue
                ns = normalized_text(s)
                best_ratio = 0.0
                best_overlap = 0.0
                st = token_set(ns)
                for rs, rn in zip(rev_sents, rev_norm):
                    ratio2 = difflib.SequenceMatcher(None, ns, rn).ratio()
                    rt = token_set(rn)
                    overlap = len(st & rt) / max(1, len(st))
                    if ratio2 > best_ratio:
                        best_ratio = ratio2
                    if overlap > best_overlap:
                        best_overlap = overlap
                if best_ratio < 0.42 and best_overlap < 0.55:
                    risky_removed.append({
                        "sentence": s[:240],
                        "protected_cues": info["protected_cues"],
                        "best_similarity": round(best_ratio, 3),
                        "best_token_overlap": round(best_overlap, 3),
                    })
        if risky_removed:
            warnings.append(f"{len(risky_removed)} original sentence(s) with protection cues have low similarity in revision; verify boundaries were not deleted")
            checks.append({"name": "protected_sentence_review", "status": "warn", "detail": risky_removed[:12]})
        else:
            checks.append({"name": "protected_sentence_review", "status": "pass", "detail": "no low-similarity protected-cue sentence warning"})

        # Language sanity check (CJK character ratio).
        def cjk_ratio(s: str) -> float:
            letters = re.findall(r"[A-Za-z]|[\u4e00-\u9fff]", s)
            return sum(1 for ch in letters if "\u4e00" <= ch <= "\u9fff") / max(1, len(letters))
        orig_cjk = cjk_ratio(original_text)
        rev_cjk = cjk_ratio(revised_text)
        if orig_cjk >= 0.25 and rev_cjk <= 0.05:
            warnings.append(f"possible language shift: CJK ratio dropped from {orig_cjk:.2f} to {rev_cjk:.2f}")
        elif orig_cjk <= 0.05 and rev_cjk >= 0.25:
            warnings.append(f"possible language shift: CJK ratio rose from {orig_cjk:.2f} to {rev_cjk:.2f}")
        else:
            checks.append({"name": "language_sanity", "status": "pass", "detail": f"CJK ratio {orig_cjk:.2f} -> {rev_cjk:.2f}"})

    # Placeholder guard.
    if PLACEHOLDER_RE.search(revised_text):
        errors.append("revised text contains a placeholder/TODO marker")
        checks.append({"name": "placeholder_guard", "status": "fail", "detail": "revised text contains a placeholder/TODO marker"})
    else:
        checks.append({"name": "placeholder_guard", "status": "pass", "detail": "no TODO/placeholder marker"})

    # Explicit locked strings found in case.json (if any).
    locked = collect_locked_strings(case_obj)
    if locked:
        missing_locked = [s for s in locked if s and s not in revised_text]
        if missing_locked:
            errors.append(f"{len(missing_locked)} locked string(s) from case.json are missing verbatim in revision: " + " | ".join(s[:80] for s in missing_locked[:5]))
        else:
            checks.append({"name": "locked_strings", "status": "pass", "detail": f"{len(locked)} locked string(s) preserved verbatim"})
    else:
        # record that scope was considered, without failing when case.json has no explicit lock field
        raw_case = json.dumps(case_obj, ensure_ascii=False)
        if any(k in raw_case.casefold() for k in ("不得修改", "原样保留", "do not edit", "verbatim", "locked", "锁定")):
            warnings.append("case.json mentions locking/verbatim scope but no explicit locked string list was found; manually verify locked passages")
        else:
            checks.append({"name": "locked_strings", "status": "info", "detail": "no explicit locked strings found in case.json"})

    # Optional audit record presence.
    audit_path: Path | None = None
    if args.audit:
        audit_path = Path(args.audit).expanduser()
    else:
        for candidate in (Path("/app/work/edit_audit.md"), Path.cwd() / "edit_audit.md"):
            if candidate.is_file():
                audit_path = candidate
                break
    if audit_path and audit_path.is_file():
        checks.append({"name": "edit_audit_present", "status": "pass", "detail": f"{audit_path} ({audit_path.stat().st_size} bytes)"})
    else:
        warnings.append("edit_audit.md not found; the working audit is recommended for reproducibility")

    report = {
        "validator": "validate_result.py/v1.0",
        "case_path": str(case_path),
        "result_path": str(result_path),
        "case_id": case_id,
        "status_code": status_code,
        "summary": {
            "errors": len(errors),
            "warnings": len(warnings),
            "checks": len(checks),
        },
        "errors": errors,
        "warnings": warnings,
        "checks": checks,
        "next_step": "Resolve all errors. Review every warning manually against evidence.md and the task scope before submitting.",
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        out_path = Path(args.out).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

