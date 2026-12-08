#!/usr/bin/env python3
"""Write a strictly allowlisted, aggregate-only public benchmark summary."""
import argparse
import json
from pathlib import Path


def count(value, field):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{field} must be a non-negative integer")
    return value


def metric(source, field):
    result = {}
    for key in ("n", "mean", "median", "min", "max"):
        value = source.get(key)
        if key == "n":
            result[key] = count(value, f"{field}.{key}")
        elif result.get("n", 0) == 0:
            if value is not None:
                raise ValueError(f"{field}.{key} must be null when n is zero")
            result[key] = None
        else:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{field}.{key} must be numeric")
            result[key] = value
    if result["n"] and (result["min"] > result["mean"] or result["mean"] > result["max"]):
        raise ValueError(f"{field} has an inconsistent range")
    return result


def export(source_path, output_path):
    source = json.loads(Path(source_path).read_text(encoding="utf-8"))
    planned = count(source.get("planned_runs"), "planned_runs")
    completed = count(source.get("completed_runs"), "completed_runs")
    scored = count(source.get("scored_runs"), "scored_runs")
    if not planned or completed > planned or scored > completed:
        raise ValueError("Run counts are inconsistent")
    formats = {}
    for name in ("DOCX", "PPT", "XLSX", "PDF"):
        item = source["by_format"][name]
        fp, fc, fs = (count(item.get(k), f"{name}.{k}") for k in ("planned", "completed", "scored"))
        if fc > fp or fs > fc:
            raise ValueError(f"{name} run counts are inconsistent")
        formats[name] = {"planned": fp, "completed": fc, "scored": fs, "quality": metric(item["quality"], f"{name}.quality")}
    if sum(x["planned"] for x in formats.values()) != planned or sum(x["completed"] for x in formats.values()) != completed or sum(x["scored"] for x in formats.values()) != scored:
        raise ValueError("Format totals do not reconcile to run totals")
    access = source["access"]
    successes = count(access.get("successes"), "access.successes")
    observations = count(access.get("observations"), "access.observations")
    if not observations or successes > observations:
        raise ValueError("Access counts are inconsistent")
    output = {"study_date": str(source["study_date"]), "condition_label": "Fresh-session baseline · local file tools", "planned_runs": planned, "completed_runs": completed, "scored_runs": scored, "not_executed": planned-completed, "quality": metric(source["quality"], "quality"), "by_format": formats, "access": {"successes": successes, "observations": observations}, "telemetry": {"provider_time": "unavailable", "tokens": "unavailable", "cost": "unavailable"}, "pending_note": "Excel and PDF baseline runs were not dispatched. New batched two-new-chat and local-model conditions are separate, pending studies; no results are reported here.", "scope_note": "Synthetic tasks; agent-assisted execution and agent grading, not blinded human evaluation. Not a vendor endorsement or production-readiness claim."}
    Path(output_path).write_text(json.dumps(output, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Local verified results snapshot")
    parser.add_argument("output", help="Public aggregate JSON output")
    args=parser.parse_args()
    export(args.input,args.output)
