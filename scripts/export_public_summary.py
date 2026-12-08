#!/usr/bin/env python3
"""Write an allowlisted aggregate-only public benchmark summary."""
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
        elif not result.get("n", 0):
            if value is not None:
                raise ValueError(f"{field}.{key} must be null when n is zero")
            result[key] = None
        else:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{field}.{key} must be numeric")
            result[key] = value
    if result["n"] and not result["min"] <= result["mean"] <= result["max"]:
        raise ValueError(f"{field} has an inconsistent range")
    return result


def export_excel_batch(path):
    source = json.loads(Path(path).read_text(encoding="utf-8"))
    if source.get("grading_status") != "completed" or source.get("condition") != "Luna Excel batched shared context":
        raise ValueError("Excel batch grading status/condition mismatch")
    scores = source.get("run_scores", {})
    if len(scores) != 16 or any(isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 12 for v in scores.values()):
        raise ValueError("Excel run score entries must contain 16 valid scores")
    score_sum = sum(scores.values())
    if source.get("run_count") != 16 or source.get("score_total") != score_sum or source.get("score_max") != 192:
        raise ValueError("Excel run-level scores do not reconcile")
    task_runs = source.get("task_totals_and_scores", {})
    if len(task_runs) != 8 or sum(task.get("run_count", -1) for task in task_runs.values()) != 16 or sum(task.get("score_total", -1) for task in task_runs.values()) != score_sum:
        raise ValueError("Excel task subtotals do not reconcile to run scores")
    if source.get("access_success") != {"successful_runs": 16, "total_runs": 16} or source.get("structure_success") != {"successful_runs": 16, "total_runs": 16}:
        raise ValueError("Excel access/structure totals do not match per-run condition")
    if source.get("separate_from_original_isolated_24") is not True or source.get("pooled_with_original_isolated_24") is not False:
        raise ValueError("Excel batch must be separate from the isolated baseline")
    timing = source.get("timing_coverage", {})
    if timing.get("individual_duration_captured") != 8 or timing.get("duration_missing") != 8:
        raise ValueError("Excel timing coverage does not match verified summary")
    return {"attempted": 16, "completed_content": 16,
            "graded_artifact_quality": {"n": 16, "sum": score_sum, "max": 192, "mean": score_sum / 16},
            "access": {"successes": 16, "observations": 16}, "structure": {"successes": 16, "observations": 16},
            "timing_coverage": {"captured": 8, "attempted": 16, "note": "Repeat-2 individual durations are missing; captured durations are observation bounds, not model latency."},
            "caveats": ["R1/R2 were executed in one shared chat context; they are not independent observations and do not support an independent-repeat reliability estimate.",
                         "Four repeat-1 saved response artifacts had shell-quoting/serialization repairs; grades do not establish unmodified-output fidelity.",
                         "Task-output performance, not independent-model reliability or a general passing-threshold result. Do not pool with the original isolated 24-run baseline."]}


def export_pdf_batch(path):
    source = json.loads(Path(path).read_text(encoding="utf-8"))
    if source.get("grading_status") != "complete" or source.get("run_id") != "luna_pdf_batched_20261208":
        raise ValueError("PDF batch grading status/condition mismatch")
    if source.get("attempt_counts") != {"expected": 16, "graded": 16, "completed_content": 8, "blocked": 8, "failed": 0, "completed_easy": 8, "completed_challenge": 0}:
        raise ValueError("PDF attempt counts are inconsistent")
    attempts = source.get("per_attempt", {})
    if len(attempts) != 16:
        raise ValueError("PDF summary must contain 16 per-attempt entries")
    completed = [r for r in attempts.values() if r.get("status") == "completed" and r.get("content_completed") is True]
    blocked = [r for r in attempts.values() if r.get("status") == "blocked" and r.get("content_completed") is False]
    if len(completed) != 8 or len(blocked) != 8 or len(completed) + len(blocked) != len(attempts):
        raise ValueError("PDF per-attempt statuses do not reconcile")
    if any(r.get("quality_max") != 12 or not isinstance(r.get("quality_total"), int) or not 0 <= r["quality_total"] <= 12 for r in attempts.values()):
        raise ValueError("PDF per-attempt rubric values are invalid")
    content_sum, all_sum = sum(r["quality_total"] for r in completed), sum(r["quality_total"] for r in attempts.values())
    if content_sum != 96 or all_sum != 176:
        raise ValueError("PDF per-attempt rubric sums do not match verified totals")
    access = source["access_and_structure"]
    if (access.get("content_access_successes"), access.get("access_denominator"), access.get("structure_successes"), access.get("structure_denominator")) != (8, 16, 10, 16):
        raise ValueError("PDF access/structure totals do not reconcile")
    return {"attempted": 16, "completed_content": 8, "blocked": 8, "failed": 0,
            "attempt_outcomes": {"completed_content": 8, "blocked": 8, "failed": 0, "content_completion_rate": .5},
            "blocked_reason": "Challenge sources were image-only; OCR was unavailable and image input unsupported.",
            "completed_content_quality": {"n": 8, "sum": content_sum, "max": 96, "mean": content_sum / 8},
            "all_attempt_rubric": {"n": 16, "sum": all_sum, "max": 192, "mean": all_sum / 16,
                                   "interpretation": "Blocked honest abstentions received rubric credit; this is not a content capability score or completion rate and is not headlined."},
            "accessible_output_success_rate": {"successes": 8, "attempts": 16, "rate": .5},
            "access": {"successes": 8, "observations": 16},
            "structure": {"successes": 10, "observations": 16, "note": "Includes metadata/page-count credit for two blocked attempts; page-level structure was not visually verified."},
            "verification_note": "Easy PDF claims were checked against parsed source. Challenge metadata confirms two pages and image-only content; rendered pages were not visually inspected. No challenge values/content are inferred.",
            "caveats": ["R1/R2 were executed in one shared chat context; they are not independent observations and do not support a reliability estimate.",
                         "Only 8/16 attempts completed content; no scanned/image-only challenge extraction capability is demonstrated.",
                         "Task-output results are separate from, and not pooled with, the original isolated 24-run baseline; they do not establish a general passing threshold."]}


def export_local(metrics_path, comparison_path):
    metrics_source = json.loads(Path(metrics_path).read_text(encoding="utf-8"))
    grade = json.loads(Path(comparison_path).read_text(encoding="utf-8"))
    if metrics_source.get("condition") != "parser-assisted text-only local inference; no native file/tool access":
        raise ValueError("Local metrics condition mismatch")
    if (metrics_source.get("planned_runs"), metrics_source.get("attempted"), metrics_source.get("responses_nonempty"), metrics_source.get("status_counts")) != (24, 24, 24, {"completed": 24}):
        raise ValueError("Local run counts do not match the 24-run condition")
    if metrics_source.get("finish_reason_counts") != {"stop": 19, "length": 5} or metrics_source.get("truncated_output_count") != 5:
        raise ValueError("Local finish reasons/truncation mismatch")
    if (grade.get("attempted"), grade.get("graded"), grade.get("quality", {}).get("n"), grade.get("quality", {}).get("mean"), grade.get("quality", {}).get("median"), grade.get("quality", {}).get("min"), grade.get("quality", {}).get("max")) != (24, 24, 24, 4.75, 4.5, 0, 10):
        raise ValueError("Calibration-adjusted local quality summary mismatch")
    if (grade.get("tokens", {}).get("input_tokens", {}).get("sum"), grade.get("tokens", {}).get("output_tokens", {}).get("sum")) != (28716, 20039):
        raise ValueError("Local token totals mismatch")
    m = metrics_source.get("metrics", {})
    if any(m.get(k, {}).get("n") != 24 for k in ("wall_ms", "runtime_total_ms", "generation_ms", "input_tokens", "output_tokens")):
        raise ValueError("Local metric coverage is incomplete")
    if (m["input_tokens"]["sum"], m["output_tokens"]["sum"], m["wall_ms"]["sum"], m["generation_ms"]["sum"]) != (28716, 20039, 792880.2514, 538376.259):
        raise ValueError("Local measured totals do not reconcile")
    q = grade["quality"]
    by_format = {name: {key: values[key] for key in ("n", "mean", "median", "min", "max")} for name, values in grade["by_format"].items()}
    return {"status": "execution and calibration-adjusted grading complete", "condition": grade["condition"],
            "quality_adjustment_note": "Calibration review corrected one overgenerous partial-inspect adjudication; prior aggregate was 116 and final sum is 114. This is agent-assisted, non-blinded grading.",
            "quality": {"n": 24, "sum": 114, "possible_points": 288, "mean": q["mean"], "median": q["median"], "min": q["min"], "max_observed": q["max"], "note": "Calibration-adjusted final score; not human-blinded evaluation."},
            "original_luna_reference": {"condition": "Fresh-session tool-using Luna, reasoning enabled", "runs": 24,
                                        "quality": {"n": 24, "mean": 11.166666666666666, "median": 12.0, "min": 4, "max": 12},
                                        "interpretation": "Different execution condition and inference configuration; descriptive reference only, not a causal model-size comparison."},
            "by_format": by_format, "paired_task_quality_difference": grade["paired_task_quality_difference"],
            "planned_runs": 24, "attempted": 24, "responses_nonempty": 24, "finish_reasons": {"stop": 19, "length": 5}, "truncated_outputs": 5,
            "model": "PrismML Bonsai 1.7B", "runtime": "Ollama 0.32.0", "device": "Intel integrated-graphics GPU offload reported at 100%; GPU, not NPU",
            "parameters": {"temperature": .5, "top_k": 20, "top_p": .9, "context_tokens": 8192, "max_output_tokens": 2048, "thinking": False, "seeds": [42, 43]},
            "metrics": {"request_wall_ms": {"n": 24, "mean": m["wall_ms"]["mean"], "median": m["wall_ms"]["median"], "p95_nearest_rank": m["wall_ms"]["p95_nearest_rank"], "sum": m["wall_ms"]["sum"], "note": "Excludes document parsing; warm model/prefix cache may persist; not comparable to Luna approval-inclusive observation bounds."},
                        "runtime_total_ms": {"n": 24, "mean": m["runtime_total_ms"]["mean"], "sum": m["runtime_total_ms"]["sum"], "note": "Runtime counters include model load, prompt prefill and generation."},
                        "generation_ms": {"n": 24, "mean": m["generation_ms"]["mean"], "sum": m["generation_ms"]["sum"]},
                        "input_tokens": {"n": 24, "sum": m["input_tokens"]["sum"]}, "output_tokens": {"n": 24, "sum": m["output_tokens"]["sum"]},
                        "pooled_generation_tokens_per_second": metrics_source["pooled_generation_tokens_per_second"]},
            "cost": "Unavailable; no per-request fee counter; electricity/hardware cost unmeasured.",
            "limitations": ["Parser-assisted text-only inference; no native file/tool access; parsing occurs outside model.",
                            "Nonempty response is not a task pass; five of 24 responses were truncated at max output tokens.",
                            "thinking=false differs from reasoning-enabled Luna; timings do not support speedup claims.",
                            "Warm model/prefix cache may persist; no OCR/vision for image-only PDFs.",
                            "Different pipelines and measurement boundaries do not support a causal model-size comparison."]}


def export(source_path, output_path, excel_path, pdf_path, local_metrics_path, local_comparison_path):
    if not all((excel_path, pdf_path, local_metrics_path, local_comparison_path)):
        raise ValueError("Both batch summaries and both local metrics/comparison summaries are required")
    source = json.loads(Path(source_path).read_text(encoding="utf-8"))
    planned = count(source.get("planned_runs"), "planned_runs")
    completed = count(source.get("completed_runs"), "completed_runs")
    scored = count(source.get("scored_runs"), "scored_runs")
    if not planned or completed > planned or scored > completed:
        raise ValueError("Baseline run counts are inconsistent")
    formats = {}
    for name in ("DOCX", "PPT", "XLSX", "PDF"):
        item = source["by_format"][name]
        fp, fc, fs = (count(item.get(k), f"{name}.{k}") for k in ("planned", "completed", "scored"))
        if fc > fp or fs > fc:
            raise ValueError(f"{name} baseline run counts are inconsistent")
        formats[name] = {"planned": fp, "completed": fc, "scored": fs, "quality": metric(item["quality"], f"{name}.quality")}
    if sum(x["planned"] for x in formats.values()) != planned or sum(x["completed"] for x in formats.values()) != completed or sum(x["scored"] for x in formats.values()) != scored:
        raise ValueError("Baseline format rollups do not reconcile")
    access = source["access"]
    successes, observations = count(access.get("successes"), "access.successes"), count(access.get("observations"), "access.observations")
    if not observations or successes > observations:
        raise ValueError("Baseline access counts are inconsistent")
    output = {"study_date": str(source["study_date"]),
              "condition_label": "Original isolated fresh-session baseline · local file tools (separate from batches and local parser-assisted condition)",
              "planned_runs": planned, "completed_runs": completed, "scored_runs": scored, "not_executed": planned-completed,
              "quality": metric(source["quality"], "quality"), "by_format": formats,
              "access": {"successes": successes, "observations": observations},
              "telemetry": {"provider_time": "unavailable", "tokens": "unavailable", "cost": "unavailable"},
              "pending_note": "Excel and PDF fresh-session baseline runs were not dispatched. Their separate shared-context batches are graded below. Local matched-run execution and calibration-adjusted grading are complete; all conditions remain distinct.",
              "local_condition": export_local(local_metrics_path, local_comparison_path),
              "separate_shared_context_batches": {"grading_status": "complete", "excel": export_excel_batch(excel_path), "pdf": export_pdf_batch(pdf_path),
                  "shared_caveats": ["These batches report task-output performance in one shared chat context, not independent-model reliability or a general passing-threshold result. Do not pool with the original isolated baseline.", "Provider-only timing, tokens and cost unavailable; observed batch durations are not pure model latency."]},
              "scope_note": "Synthetic tasks; agent-assisted execution and grading, not blinded human evaluation. Not a vendor endorsement or production-readiness claim."}
    Path(output_path).write_text(json.dumps(output, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Local verified baseline snapshot")
    parser.add_argument("output", help="Public aggregate JSON output")
    parser.add_argument("--excel-batch", required=True, help="Completed Excel batch grading summary")
    parser.add_argument("--pdf-batch", required=True, help="Completed PDF batch grading summary")
    parser.add_argument("--local-summary", required=True, help="Completed local-run aggregate metrics summary")
    parser.add_argument("--local-comparison", required=True, help="Calibration-reviewed local comparison aggregate")
    args=parser.parse_args()
    export(args.input,args.output,args.excel_batch,args.pdf_batch,args.local_summary,args.local_comparison)
