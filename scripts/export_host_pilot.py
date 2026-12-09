#!/usr/bin/env python3
"""Write a strictly allowlisted public summary of the host pilot."""
import argparse
import json
import math
from datetime import datetime
from pathlib import Path


CASE_MAP = (
    ("read_structure", "DOCX-C-01", "Word structure inspection", "completed", 1, 1),
    ("audit_calculations", "XLSX-C-03", "Excel calculation audit", "completed", 1, 1),
    ("create_work_product", "DOCX-C-04", "Leadership update", "completed", 1, 1),
    ("scan_ocr", "PDF-C-02", "Scanned PDF extraction", "blocked", 0, 1),
)
SCORE_DIMENSIONS = ("accuracy", "completeness", "evidence", "instruction_adherence", "usability", "uncertainty_discipline")
SOURCE_ALL_ATTEMPT_NOTE = "Includes an environment-blocked answer when graded; not a content-completion or model-capability rate."
ALL_ATTEMPT_NOTE = "Includes rubric credit for the OCR-blocked answer; no scan content was recovered, and this is not extraction success, content completion or a model-capability rate."
CAVEATS = [
    "This was a shared-context ZCode-host pilot, not four independent fresh-session cases.",
    "Tasks were agent-assisted and graded by an agent, not evaluated by blinded human raters.",
    "No matched four-case Luna control has completed; earlier Luna results used different conditions.",
    "The scanned-PDF attempt was blocked by OCR/runtime errors, including unavailable image input.",
    "The observed security-policy denial was not overridden; this does not establish policy parity.",
    "Observed intervals include tool, authorship, and write work and have different start scopes; they are not provider latency.",
    "Observed intervals are not measured human labor time and do not establish unattended production throughput.",
    "This small pilot is not a production-rate or production-readiness estimate.",
]


def count(value, field):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{field} must be a non-negative integer")
    return value


def number(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{field} must be finite and non-negative")
    return value


def require_equal(actual, expected, field):
    if actual != expected:
        raise ValueError(f"{field} does not match the verified case data")


def validate_source(source):
    try:
        generated_date = datetime.fromisoformat(source["generated_utc"].replace("Z", "+00:00")).date()
    except (KeyError, AttributeError, TypeError, ValueError) as exc:
        raise ValueError("generated_utc must be an ISO-8601 timestamp") from exc
    require_equal(generated_date.isoformat(), "2026-12-09", "generated_utc date")
    if source.get("operation_completed") is not True:
        raise ValueError("operation_completed must be true")
    require_equal(source.get("provider_attribution"), "User explicitly confirmed Case Study -> bonsai-27b-q1:verified; actual session model not exposed by read/wait metadata", "provider_attribution")
    require_equal(source.get("condition"), "Existing ZCode chat, shared context, user-confirmed Case Study / Bonsai provider", "condition")
    require_equal(source.get("all_attempt_rubric_note"), SOURCE_ALL_ATTEMPT_NOTE, "all_attempt_rubric_note")

    counts = {key: count(source.get(key), key) for key in ("planned", "execution_completed", "execution_blocked", "execution_failed", "graded")}
    require_equal(counts, {"planned": 4, "execution_completed": 3, "execution_blocked": 1, "execution_failed": 0, "graded": 4}, "pilot outcome counts")
    cases = source.get("cases")
    if not isinstance(cases, list) or len(cases) != len(CASE_MAP):
        raise ValueError("cases must contain the four planned pilot cases")

    totals = {"all": 0, "completed": 0}
    maxima = {"all": 0, "completed": 0}
    public_cases = []
    actual_counts = {"completed": 0, "blocked": 0, "failed": 0}
    for item, mapping in zip(cases, CASE_MAP):
        case_id, task_id, label, status, content_access, structure_access = mapping
        if not isinstance(item, dict):
            raise ValueError("Each case must be an object")
        for field, expected in (("case_id", case_id), ("task_id", task_id), ("execution_status", status),
                                ("content_access_success", content_access), ("structure_success", structure_access),
                                ("source_unchanged", True)):
            actual = item.get(field)
            if field == 'source_unchanged' and actual is not True:
                raise ValueError(f"{label}.source_unchanged must be true")
            if field in ("content_access_success", "structure_success"):
                actual = count(actual, f"{label}.{field}")
            require_equal(actual, expected, f"{label}.{field}")
        scores = item.get("scores")
        if not isinstance(scores, dict) or set(scores) != set(SCORE_DIMENSIONS):
            raise ValueError(f"{label}.scores must contain exactly the six rubric dimensions")
        for dim in SCORE_DIMENSIONS:
            score = scores[dim]
            if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 2:
                raise ValueError(f"{label}.scores.{dim} must be an integer from 0 to 2")
        quality_total = count(item.get("quality_total"), f"{label}.quality_total")
        quality_max = count(item.get("quality_max"), f"{label}.quality_max")
        require_equal(quality_max, 12, f"{label}.quality_max")
        require_equal(quality_total, sum(scores.values()), f"{label}.quality_total")
        duration = number(item.get("observed_case_wall_ms"), f"{label}.observed_case_wall_ms") / 1000
        totals["all"] += quality_total
        maxima["all"] += quality_max
        actual_counts[status] += 1
        if status == "completed":
            totals["completed"] += quality_total
            maxima["completed"] += quality_max
        public_cases.append({"label": label, "status": status, "quality_total": quality_total,
                             "quality_max": quality_max, "observed_interval_seconds": duration})

    require_equal([case['quality_total'] for case in public_cases], [12, 12, 12, 8], 'verified case scores')
    require_equal(actual_counts, {"completed": counts["execution_completed"], "blocked": counts["execution_blocked"], "failed": counts["execution_failed"]}, "case outcome counts")
    checks = {
        "completed_content_quality_n": counts["execution_completed"],
        "completed_content_quality_total": totals["completed"],
        "completed_content_quality_max": maxima["completed"],
        "completed_content_quality_mean": totals["completed"] / counts["execution_completed"],
        "all_attempt_rubric_total": totals["all"],
        "all_attempt_rubric_max": maxima["all"],
        "all_attempt_rubric_mean": totals["all"] / counts["graded"],
    }
    for field, expected in checks.items():
        actual = number(source.get(field), field) if field.endswith("mean") else count(source.get(field), field)
        require_equal(actual, expected, field)

    artifact = source.get("created_work_product")
    if not isinstance(artifact, dict):
        raise ValueError("created_work_product must be an object")
    require_equal(artifact.get("type"), "Markdown", "created_work_product.type")
    if artifact.get("editable_office_file_created") is not False:
        raise ValueError("created_work_product.editable_office_file_created must be false")
    for field in ("tokens", "provider_latency_ms", "cost"):
        if field not in source or source[field] is not None:
            raise ValueError(f"{field} must remain null when unavailable")
    return public_cases, totals, maxima


def export(source_path, output_path):
    source = json.loads(Path(source_path).read_text(encoding="utf-8"))
    cases, totals, maxima = validate_source(source)
    output = {
        "study_date": "December 9, 2026",
        "condition": "Shared-context ZCode-host pilot",
        "model": "Bonsai 27B · user-confirmed",
        "model_identity_verification": "user-confirmed; not independently telemetry-verified",
        "outcomes": {"attempted": 4, "completed": 3, "blocked": 1, "failed": 0},
        "completed_quality": {"n": 3, "sum": totals["completed"], "max": maxima["completed"], "mean": totals["completed"] / 3},
        "all_attempt_rubric": {"n": 4, "sum": totals["all"], "max": maxima["all"], "mean": totals["all"] / 4, "note": ALL_ATTEMPT_NOTE},
        "cases": cases,
        "artifact": {"format": "Markdown", "editable_office_file_created": False},
        "telemetry": {"tokens": None, "provider_latency_ms": None, "cost": None},
        "caveats": CAVEATS,
    }
    Path(output_path).write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Path to verified host-pilot summary")
    parser.add_argument("output", help="Path to allowlisted public JSON output")
    args = parser.parse_args()
    export(args.input, args.output)
