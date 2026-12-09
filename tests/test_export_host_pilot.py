import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("export_host_pilot", ROOT / "scripts" / "export_host_pilot.py")
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)


class ExportHostPilotTests(unittest.TestCase):
    def setUp(self):
        self.source = {
            "generated_utc": "2026-12-09T07:32:04.578329+00:00",
            "condition": "Existing ZCode chat, shared context, user-confirmed Case Study / Bonsai provider",
            "provider_attribution": "User explicitly confirmed Case Study -> bonsai-27b-q1:verified; actual session model not exposed by read/wait metadata",
            "operation_completed": True,
            "planned": 4, "execution_completed": 3, "execution_blocked": 1, "execution_failed": 0, "graded": 4,
            "completed_content_quality_n": 3, "completed_content_quality_total": 36,
            "completed_content_quality_max": 36, "completed_content_quality_mean": 12,
            "all_attempt_rubric_total": 44, "all_attempt_rubric_max": 48, "all_attempt_rubric_mean": 11,
            "all_attempt_rubric_note": exporter.SOURCE_ALL_ATTEMPT_NOTE,
            "created_work_product": {"type": "Markdown", "editable_office_file_created": False},
            "tokens": None, "provider_latency_ms": None, "cost": None, "cases": [],
        }
        definitions = [
            ("read_structure", "DOCX-C-01", "completed", 12, 39987.9581, 1, 1),
            ("audit_calculations", "XLSX-C-03", "completed", 12, 66909.2548, 1, 1),
            ("create_work_product", "DOCX-C-04", "completed", 12, 47521.6964, 1, 1),
            ("scan_ocr", "PDF-C-02", "blocked", 8, 151256.6095, 0, 1),
        ]
        for case_id, task_id, status, total, duration, content_access, structure_access in definitions:
            scores = [2] * 6 if total == 12 else [1, 1, 1, 2, 1, 2]
            self.source["cases"].append({
                "case_id": case_id, "task_id": task_id, "execution_status": status, "source_unchanged": True,
                "quality_total": total, "quality_max": 12,
                "scores": dict(zip(exporter.SCORE_DIMENSIONS, scores)),
                "content_access_success": content_access, "structure_success": structure_access,
                "observed_case_wall_ms": duration,
            })

    def export_source(self, source):
        with tempfile.TemporaryDirectory() as temp:
            src, dest = Path(temp) / "in.json", Path(temp) / "out.json"
            src.write_text(json.dumps(source), encoding="utf-8")
            exporter.export(src, dest)
            raw = dest.read_text(encoding="utf-8")
            return json.loads(raw), raw

    def test_exports_allowlisted_public_schema_and_reconciled_results(self):
        public, raw = self.export_source(self.source)
        self.assertEqual(set(public), {"study_date", "condition", "model", "model_identity_verification", "outcomes",
                                      "completed_quality", "all_attempt_rubric", "cases", "artifact", "telemetry", "caveats"})
        self.assertEqual(public["study_date"], "December 9, 2026")
        self.assertEqual(public["model"], "Bonsai 27B · user-confirmed")
        self.assertEqual(public["model_identity_verification"], "user-confirmed; not independently telemetry-verified")
        self.assertEqual(public["outcomes"], {"attempted": 4, "completed": 3, "blocked": 1, "failed": 0})
        self.assertEqual(public["completed_quality"], {"n": 3, "sum": 36, "max": 36, "mean": 12})
        self.assertEqual(public["all_attempt_rubric"]["sum"], 44)
        self.assertEqual(public["all_attempt_rubric"]["max"], 48)
        self.assertEqual(public["all_attempt_rubric"]["mean"], 11)
        self.assertIn("no scan content was recovered", public["all_attempt_rubric"]["note"])
        self.assertIn("not extraction success", public["all_attempt_rubric"]["note"])
        self.assertIn("not measured human labor time", public["caveats"][6])
        self.assertEqual(public["telemetry"], {"tokens": None, "provider_latency_ms": None, "cost": None})
        self.assertEqual(public["artifact"], {"format": "Markdown", "editable_office_file_created": False})
        self.assertEqual([x["label"] for x in public["cases"]], [x[2] for x in exporter.CASE_MAP])
        self.assertEqual([x["status"] for x in public["cases"]], ["completed", "completed", "completed", "blocked"])
        self.assertEqual([x["quality_total"] for x in public["cases"]], [12, 12, 12, 8])
        self.assertAlmostEqual(public["cases"][0]["observed_interval_seconds"], 39.9879581)
        self.assertNotIn("case_id", raw)
        self.assertNotIn("task_id", raw)

    def test_private_and_unrecognized_source_fields_never_leak(self):
        source = copy.deepcopy(self.source)
        source.update(session_id="PRIVATE_SESSION", private_path="PRIVATE_PATH", arbitrary_evidence="PRIVATE_EVIDENCE")
        source["cases"][0]["response_sha256"] = "PRIVATE_HASH"
        source["cases"][0]["private_field"] = "PRIVATE_CASE"
        _, raw = self.export_source(source)
        for value in ("PRIVATE_SESSION", "PRIVATE_PATH", "PRIVATE_EVIDENCE", "PRIVATE_HASH", "PRIVATE_CASE"):
            self.assertNotIn(value, raw)

    def test_rejects_inconsistent_counts_scores_and_aggregates(self):
        mutations = [
            lambda s: s.update(planned=5),
            lambda s: s.update(operation_completed=1),
            lambda s: s.update(provider_attribution='unverified other model'),
            lambda s: s['created_work_product'].update(editable_office_file_created=0),
            lambda s: s['cases'][0].update(source_unchanged=1),
            lambda s: s['cases'][0].update(content_access_success=True),
            lambda s: s['cases'][0].update(task_id='other'),
            lambda s: s.update(execution_completed=2),
            lambda s: s.update(all_attempt_rubric_total=43),
            lambda s: s.update(completed_content_quality_mean=11),
            lambda s: s["cases"][0]["scores"].update(accuracy=True),
            lambda s: s["cases"][0].update(quality_total=True),
            lambda s: s["cases"][0]["scores"].update(accuracy=3),
            lambda s: s["cases"][0]["scores"].update(accuracy=-1),
            lambda s: s["cases"][0].update(case_id="other"),
            lambda s: s["cases"][0].update(source_unchanged=False),
        ]
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                source = copy.deepcopy(self.source)
                mutate(source)
                with self.assertRaises(ValueError):
                    exporter.validate_source(source)

    def test_rejects_invalid_duration_and_available_or_missing_telemetry(self):
        for duration in (float("nan"), float("inf"), -1):
            source = copy.deepcopy(self.source)
            source["cases"][0]["observed_case_wall_ms"] = duration
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                exporter.validate_source(source)
        for field, value in (("tokens", 0), ("provider_latency_ms", 0), ("cost", 0)):
            source = copy.deepcopy(self.source)
            source[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                exporter.validate_source(source)
        source = copy.deepcopy(self.source)
        del source["cost"]
        with self.assertRaises(ValueError):
            exporter.validate_source(source)


if __name__ == "__main__":
    unittest.main()
