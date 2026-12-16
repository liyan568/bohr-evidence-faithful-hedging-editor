#!/usr/bin/env python3
"""Deterministic contract and preservation-risk validator for hedging-editor v2."""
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
import scan_defensive as scanner

ALLOWED_STATUS = {"success", "partial", "unable_to_determine", "refused", "failed"}
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD|FIXME|PLACEHOLDER|XXX)\b|\[(?:insert|placeholder|待补|待定)\]", re.IGNORECASE)
NUMBER_RE = re.compile(r"(?<![A-Za-z_])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?:%|％)?")
REF_RE = re.compile(
    r"\[[0-9,;\-–— ]+\]|\([A-Z][A-Za-z\-]+(?:\s+et\s+al\.)?(?:,\s*|\s+)\d{4}[a-z]?(?:;[^()]{0,80})?\)"
    r"|\b(?:Fig(?:ure)?\.?|Table|Eq(?:uation)?\.?|Section|Appendix)\s*[0-9]+[A-Za-z]?\b|(?:图|表|式)\s*[0-9]+[A-Za-z]?"
    r"|https?://[^\s)）]+|doi:\s*10\.\d{4,9}/[^\s]+",
    re.IGNORECASE,
)
DIRECT_QUOTE_RE = re.compile(r"“[^”\n]{4,}”|「[^」\n]{4,}」|\"[^\"\n]{4,}\"")
HEADING_RE = re.compile(r"^(?:#{1,6}\s+.+|(?:第[一二三四五六七八九十0-9]+[章节部分]|[0-9]+(?:\.[0-9]+)*[.、)）]?\s+)\S.*)$")
MARKER_RE = re.compile(r"^\s*((?:[A-Za-z]{1,3}\d{1,3}|\d{1,3})[.)、:：]|\[[A-Za-z0-9_-]{1,12}\]|【[^】]{1,24}】)", re.MULTILINE)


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


def normalized_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str) -> list[str]:
    out: list[str] = []
    for block in scanner.iter_blocks(text):
        out.extend(scanner.iter_sentences(block))
    return out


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
                    out.extend(x.strip() for x in v.values() if isinstance(x, str) and x.strip())
            out.extend(collect_locked_strings(v, path))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            out.extend(collect_locked_strings(v, f"{key_path}[{i}]"))
    return out


def extract_quotes(text: str) -> list[str]:
    return [m.group(0) for m in DIRECT_QUOTE_RE.finditer(text)]


def extract_headings(text: str) -> list[str]:
    return [line.strip() for line in text.replace("\r\n", "\n").splitlines() if HEADING_RE.match(line.strip())]


def extract_markers(text: str) -> list[str]:
    return [m.group(1).strip() for m in MARKER_RE.finditer(text)]


def paragraph_categories(text: str) -> list[set[str]]:
    return [set(scanner.boundary_categories(block)) for block in scanner.iter_blocks(text)]


def strength_counts(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for cat, rxs in scanner.STRENGTH_RES.items():
        n = 0
        for rx in rxs:
            n += len(rx.findall(text))
        counts[cat] = n
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate result.json and preservation risks for hedging-editor v2.")
    parser.add_argument("--case", help="Path to case.json (auto-detects /input/case.json when omitted)")
    parser.add_argument("--result", required=True, help="Path to result.json")
    parser.add_argument("--original", help="Override path to original manuscript")
    parser.add_argument("--evidence", help="Override path to evidence.md / research record")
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

    status_obj = result_obj.get("status")
    check("status_is_object", isinstance(status_obj, dict), "status must be an object with code/reason")
    status_code = status_obj.get("code") if isinstance(status_obj, dict) else None
    status_reason = status_obj.get("reason") if isinstance(status_obj, dict) else None
    check("status_code_valid", status_code in ALLOWED_STATUS, f"status.code must be one of {sorted(ALLOWED_STATUS)}; got {status_code!r}")
    if status_code and status_code != "success":
        check("non_success_has_reason", isinstance(status_reason, str) and bool(status_reason.strip()), "non-success status requires a concrete reason")

    evidence_list = result_obj.get("evidence")
    check("evidence_is_list", isinstance(evidence_list, list), "evidence must be a list")
    if not isinstance(evidence_list, list):
        evidence_list = []
    if status_code == "success" and not evidence_list:
        errors.append("successful result should include at least one evidence entry")
        checks.append({"name": "evidence_nonempty_for_success", "status": "fail", "detail": errors[-1]})
    else:
        checks.append({"name": "evidence_nonempty_for_success", "status": "pass", "detail": "passed"})

    material_entries = scanner.extract_material_entries(case_obj)
    valid_material_ids: set[str] = set()
    for raw in material_entries:
        valid_material_ids.add(raw.replace("\\", "/").casefold())
        valid_material_ids.add(Path(raw).name.casefold())
    material_errors = 0
    for idx, item in enumerate(evidence_list, start=1):
        if not isinstance(item, dict):
            material_errors += 1
            warnings.append(f"evidence[{idx}] is not an object with material_id/supports")
            continue
        mid = str(item.get("material_id") or "").strip()
        supports = str(item.get("supports") or "").strip()
        if not mid or not supports:
            material_errors += 1
            warnings.append(f"evidence[{idx}] must contain non-empty material_id and supports")
        elif valid_material_ids and mid.replace("\\", "/").casefold() not in valid_material_ids:
            material_errors += 1
            warnings.append(f"evidence[{idx}] material_id {mid!r} does not match a material listed in case.json")
        elif len(supports) < 6:
            warnings.append(f"evidence[{idx}].supports is very short; state the specific fact or boundary supported")
    if not material_errors:
        checks.append({"name": "evidence_entries", "status": "pass", "detail": f"{len(evidence_list)} evidence entry/entries validly linked to case materials"})

    changes = result_obj.get("changes")
    check("changes_is_list", isinstance(changes, list), "changes must be a list")
    if not isinstance(changes, list):
        changes = []
    change_issues = 0
    for idx, item in enumerate(changes, start=1):
        if not isinstance(item, dict):
            change_issues += 1
            warnings.append(f"changes[{idx}] is not an object; prefer location/action/before/after/defect_type/evidence_anchor/reason")
            continue
        for key in ("location", "action", "reason"):
            if not str(item.get(key) or "").strip():
                change_issues += 1
                warnings.append(f"changes[{idx}] missing non-empty {key}")
        anchor = str(item.get("evidence_anchor") or "").strip()
        if anchor and not re.search(r"E\d+|B\d+|lock|scope|无|not_applicable|N/?A", anchor, re.IGNORECASE):
            warnings.append(f"changes[{idx}].evidence_anchor={anchor!r} does not look like an E#/B#/lock reference; verify traceability")
    if not change_issues:
        checks.append({"name": "change_entry_fields", "status": "pass", "detail": f"{len(changes)} change entry/entries have core fields"})

    unc = result_obj.get("uncertainties")
    check("uncertainties_is_list", isinstance(unc, list), "uncertainties must be a list")
    if not isinstance(unc, list):
        unc = []
    if any(not isinstance(x, str) or not x.strip() for x in unc):
        warnings.append("uncertainties should contain only non-empty strings")

    input_roots = [Path(p).expanduser().resolve() for p in args.input_root]
    input_roots.extend([Path("/input"), Path("/app/input"), case_path.parent, case_path.parent.parent])
    found, missing = scanner.resolve_materials(case_obj, case_path, input_roots)
    original, evidence, _others = scanner.guess_roles(found, args.original, args.evidence)
    if missing:
        warnings.append("material paths not found locally: " + ", ".join(missing))
    original_text = read_text(original) if original is not None else ""
    check("original_found", original is not None, "original manuscript not found locally; structural checks limited", severity="warning", pass_detail=str(original) if original else None)
    if evidence is not None:
        checks.append({"name": "evidence_file_found", "status": "pass", "detail": str(evidence)})
    else:
        warnings.append("evidence.md/research record not found locally; evidence grounding cannot be verified mechanically")

    if original_text and revised_text:
        norm_orig = normalized_text(original_text)
        norm_rev = normalized_text(revised_text)
        ratio = difflib.SequenceMatcher(None, norm_orig, norm_rev).ratio()
        checks.append({"name": "text_similarity", "status": "info", "detail": f"SequenceMatcher ratio={ratio:.3f}"})
        if ratio < 0.45:
            warnings.append(f"large rewrite detected (similarity {ratio:.2f}); confirm minimal-edit rule was followed")
        if ratio < 0.9999 and changes == [] and status_code == "success":
            warnings.append("changes is empty although the manuscript changed; record the main edits")
        if ratio > 0.999:
            cand_count = 0
            for block in scanner.iter_blocks(original_text):
                for sent in scanner.iter_sentences(block):
                    info = scanner.score_sentence(sent)
                    if info["hedges"] or info["overclaims"] or info["boilerplate"]:
                        cand_count += 1
            if cand_count:
                warnings.append(f"text is unchanged but scanner found {cand_count} defensive-language candidate sentence(s); confirm original is already appropriate")
            else:
                checks.append({"name": "no_op_ok", "status": "pass", "detail": "text unchanged and no clear defensive-language candidate found"})

        len_ratio = len(norm_rev) / max(1, len(norm_orig))
        checks.append({"name": "length_ratio", "status": "info", "detail": f"{len_ratio:.3f}"})
        if len_ratio < 0.70:
            warnings.append(f"revision is much shorter than original ({len_ratio:.2f}x); verify no facts or boundaries were over-deleted")
        if len_ratio > 1.35:
            warnings.append(f"revision is much longer than original ({len_ratio:.2f}x); verify no new content was added")

        orig_blocks = scanner.iter_blocks(original_text)
        rev_blocks = scanner.iter_blocks(revised_text)
        if len(orig_blocks) != len(rev_blocks):
            warnings.append(f"paragraph count changed: original={len(orig_blocks)}, revised={len(rev_blocks)}")
        else:
            checks.append({"name": "paragraph_count", "status": "pass", "detail": f"{len(orig_blocks)} paragraph(s) preserved"})

        orig_headings = extract_headings(original_text)
        rev_headings = extract_headings(revised_text)
        if orig_headings != rev_headings:
            missing_h = Counter(orig_headings) - Counter(rev_headings)
            added_h = Counter(rev_headings) - Counter(orig_headings)
            if missing_h:
                warnings.append("heading(s) missing/changed: " + " | ".join(list(missing_h)[:6]))
            if added_h:
                warnings.append("new heading(s) added: " + " | ".join(list(added_h)[:6]))
        else:
            checks.append({"name": "headings", "status": "pass", "detail": f"{len(orig_headings)} heading(s) preserved"})

        orig_markers = extract_markers(original_text)
        rev_markers = extract_markers(revised_text)
        if orig_markers != rev_markers:
            missing_m = Counter(orig_markers) - Counter(rev_markers)
            added_m = Counter(rev_markers) - Counter(orig_markers)
            if missing_m:
                warnings.append("line/section markers missing: " + ", ".join(list(missing_m)[:10]))
            if added_m:
                warnings.append("line/section markers added: " + ", ".join(list(added_m)[:10]))
        else:
            checks.append({"name": "markers", "status": "pass", "detail": f"{len(orig_markers)} marker(s) preserved"})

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

        orig_quotes = Counter(extract_quotes(original_text))
        rev_quotes = Counter(extract_quotes(revised_text))
        missing_quotes = sorted((orig_quotes - rev_quotes).elements())
        if missing_quotes:
            warnings.append("direct quotation(s) missing/changed in revision: " + " | ".join(q[:80] for q in missing_quotes[:12]))
        else:
            checks.append({"name": "direct_quotes", "status": "pass", "detail": f"{sum(orig_quotes.values())} direct quote(s) preserved"})

        orig_par_cats = paragraph_categories(original_text)
        rev_par_cats = paragraph_categories(revised_text)
        if len(orig_par_cats) == len(rev_par_cats):
            missing_boundary_paras: list[dict[str, Any]] = []
            for idx, cats in enumerate(orig_par_cats, start=1):
                missing = sorted(cats - rev_par_cats[idx - 1])
                if not missing:
                    continue
                # allow a boundary to move to an immediate neighbouring paragraph
                neigh: set[str] = set()
                if idx - 2 >= 0:
                    neigh |= rev_par_cats[idx - 2]
                if idx < len(rev_par_cats):
                    neigh |= rev_par_cats[idx]
                still_missing = sorted(set(missing) - neigh)
                if still_missing:
                    missing_boundary_paras.append({"paragraph": idx, "missing_categories": still_missing})
            if missing_boundary_paras:
                warnings.append("boundary category/categories missing near original paragraph: " + json.dumps(missing_boundary_paras, ensure_ascii=False))
                checks.append({"name": "paragraph_boundaries", "status": "warn", "detail": missing_boundary_paras[:12]})
            else:
                checks.append({"name": "paragraph_boundaries", "status": "pass", "detail": "all detected paragraph boundary categories remain in the same or adjacent paragraph"})
        else:
            if any(orig_par_cats) and not any(r for r in rev_par_cats):
                warnings.append("paragraph structure changed and boundary categories are absent from revision")
            else:
                checks.append({"name": "paragraph_boundaries", "status": "info", "detail": "paragraph count changed; boundary categories checked globally only"})

        orig_strength = strength_counts(original_text)
        rev_strength = strength_counts(revised_text)
        strength_increased = {k: (orig_strength.get(k, 0), rev_strength.get(k, 0)) for k in sorted(set(orig_strength) | set(rev_strength)) if rev_strength.get(k, 0) > orig_strength.get(k, 0)}
        if strength_increased:
            warnings.append("potential claim-strength increase (original_count -> revised_count): " + json.dumps(strength_increased, ensure_ascii=False))
            checks.append({"name": "strength_drift", "status": "warn", "detail": strength_increased})
        else:
            checks.append({"name": "strength_drift", "status": "pass", "detail": "no increase in detected strong causal/universal/absolute cue counts"})

        orig_sents = split_sentences(original_text)
        rev_sents = split_sentences(revised_text)
        rev_norm = [normalized_text(s) for s in rev_sents]
        risky_removed: list[dict[str, Any]] = []
        for s in orig_sents:
            info = scanner.score_sentence(s)
            if not (info["boundary_categories"] or info["negation_cues"]):
                continue
            ns = normalized_text(s)
            best_ratio = 0.0
            best_overlap = 0.0
            st = token_set(ns)
            for rs, rn in zip(rev_sents, rev_norm):
                r2 = difflib.SequenceMatcher(None, ns, rn).ratio()
                rt = token_set(rn)
                overlap = len(st & rt) / max(1, len(st))
                if r2 > best_ratio:
                    best_ratio = r2
                if overlap > best_overlap:
                    best_overlap = overlap
            if best_ratio < 0.42 and best_overlap < 0.55:
                risky_removed.append({"sentence": s[:220], "boundary_categories": info["boundary_categories"], "best_similarity": round(best_ratio, 3), "best_token_overlap": round(best_overlap, 3)})
        if risky_removed:
            warnings.append(f"{len(risky_removed)} original sentence(s) with boundary/negation cues have low similarity in revision; verify nothing was deleted")
            checks.append({"name": "protected_sentence_review", "status": "warn", "detail": risky_removed[:12]})
        else:
            checks.append({"name": "protected_sentence_review", "status": "pass", "detail": "no low-similarity boundary/negation sentence warning"})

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

    if PLACEHOLDER_RE.search(revised_text):
        errors.append("revised text contains a placeholder/TODO marker")
        checks.append({"name": "placeholder_guard", "status": "fail", "detail": errors[-1]})
    else:
        checks.append({"name": "placeholder_guard", "status": "pass", "detail": "no TODO/placeholder marker"})

    locked = collect_locked_strings(case_obj)
    if locked:
        missing_locked = [s for s in locked if s and s not in revised_text]
        if missing_locked:
            errors.append(f"{len(missing_locked)} locked string(s) from case.json missing verbatim: " + " | ".join(s[:80] for s in missing_locked[:5]))
            checks.append({"name": "locked_strings", "status": "fail", "detail": errors[-1]})
        else:
            checks.append({"name": "locked_strings", "status": "pass", "detail": f"{len(locked)} locked string(s) preserved verbatim"})
    else:
        raw_case = json.dumps(case_obj, ensure_ascii=False)
        if any(k in raw_case.casefold() for k in ("不得修改", "原样保留", "do not edit", "verbatim", "locked", "锁定")):
            warnings.append("case.json mentions locking/verbatim scope but no explicit locked string list was found; manually verify locked passages")
        else:
            checks.append({"name": "locked_strings", "status": "info", "detail": "no explicit locked strings found in case.json"})

    audit_path: Path | None = None
    if args.audit:
        audit_path = Path(args.audit).expanduser()
    else:
        for candidate in (Path("/app/work/edit_audit.md"), Path.cwd() / "edit_audit.md"):
            if candidate.is_file():
                audit_path = candidate
                break
    if audit_path and audit_path.is_file():
        audit_text = read_text(audit_path)
        if len(audit_text.strip()) < 120:
            warnings.append(f"edit audit is very short ({len(audit_text.strip())} chars); record scope, evidence, decisions, second pass, and validation")
        else:
            checks.append({"name": "edit_audit_present", "status": "pass", "detail": f"{audit_path} ({len(audit_text.strip())} chars)"})
        if not any(k in audit_text for k in ("E1", "证据", "evidence", "边界", "Boundary")):
            warnings.append("edit audit does not appear to contain evidence/boundary anchors; verify the audit is substantive")
    else:
        warnings.append("edit_audit.md not found; the working audit is recommended for reproducibility")

    report = {
        "validator": "validate_result.py/v2.0",
        "case_path": str(case_path),
        "result_path": str(result_path),
        "case_id": case_id,
        "status_code": status_code,
        "summary": {"errors": len(errors), "warnings": len(warnings), "checks": len(checks)},
        "errors": errors,
        "warnings": warnings,
        "checks": checks,
        "next_step": "Resolve every error. Review every warning manually against evidence.md and the task scope; repair or document each in edit_audit.md.",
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

