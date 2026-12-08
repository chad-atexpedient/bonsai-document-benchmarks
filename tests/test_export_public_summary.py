import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("export_public_summary",ROOT/"scripts"/"export_public_summary.py")
exporter=importlib.util.module_from_spec(spec);spec.loader.exec_module(exporter)
class ExportTests(unittest.TestCase):
 def setUp(self):
  self.source={"study_date":"December 8, 2026","requested_model":"MUST_NOT_LEAK","planned_runs":4,"completed_runs":2,"scored_runs":2,"rows":[{"session_id":"MUST_NOT_LEAK","answer":"MUST_NOT_LEAK"}],"quality":{"n":2,"mean":10,"median":10,"min":8,"max":12},"access":{"successes":1,"observations":2},"by_format":{"DOCX":{"planned":1,"completed":1,"scored":1,"quality":{"n":1,"mean":10,"median":10,"min":10,"max":10}},"PPT":{"planned":1,"completed":1,"scored":1,"quality":{"n":1,"mean":10,"median":10,"min":10,"max":10}},"XLSX":{"planned":1,"completed":0,"scored":0,"quality":{"n":0,"mean":None,"median":None,"min":None,"max":None}},"PDF":{"planned":1,"completed":0,"scored":0,"quality":{"n":0,"mean":None,"median":None,"min":None,"max":None}}}}
 def test_batch_aggregates_are_allowlisted_and_reconcile(self):
  repo=ROOT
  base=json.loads((repo/"data"/"benchmark-summary.json").read_text(encoding="utf-8"))
  excel=ROOT.parent.parent/"control_runs"/"luna_excel_batched_20261208"/"grading_summary.json"
  pdf=ROOT.parent.parent/"control_runs"/"luna_pdf_batched_20261208"/"grading_summary.json"
  local=ROOT.parent.parent/"control_runs"/"bonsai17_local_matched_v2_20261208"/"local_summary.json"
  comparison=ROOT.parent.parent/"control_runs"/"bonsai17_local_matched_v2_20261208"/"comparison_public_summary.json"
  if not excel.exists() or not pdf.exists() or not local.exists() or not comparison.exists(): self.skipTest("Verified condition summaries unavailable")
  with tempfile.TemporaryDirectory() as tmp:
   src,dst=Path(tmp)/"baseline.json",Path(tmp)/"public.json";src.write_text(json.dumps(base),encoding="utf-8")
   exporter.export(src,dst,excel,pdf,local,comparison);text=dst.read_text(encoding="utf-8");out=json.loads(text);b=out["separate_shared_context_batches"]
   self.assertNotIn("repeat1_easy01",text);self.assertNotIn("PDF-E-01-R1",text)
   self.assertEqual(b["excel"]["graded_artifact_quality"],{"n":16,"sum":192,"max":192,"mean":12})
   self.assertEqual(b["pdf"]["completed_content_quality"],{"n":8,"sum":96,"max":96,"mean":12})
   self.assertEqual(b["pdf"]["attempt_outcomes"]["content_completion_rate"],.5)
   self.assertEqual(b["pdf"]["access"]["successes"],8)
   self.assertIn("not independent observations",b["excel"]["caveats"][0])
   self.assertIn("not headlined",b["pdf"]["all_attempt_rubric"]["interpretation"])
   self.assertEqual(out["completed_runs"],24);self.assertEqual(out["quality"]["n"],24)
   local_out=out["local_condition"];self.assertEqual(local_out["attempted"],24);self.assertEqual(local_out["truncated_outputs"],5);self.assertEqual(local_out["quality"]["mean"],4.75);self.assertEqual(local_out["metrics"]["input_tokens"]["sum"],28716);self.assertEqual(local_out["metrics"]["output_tokens"]["sum"],20039);self.assertEqual(local_out["metrics"]["request_wall_ms"]["median"],25940.62585);self.assertEqual(local_out["metrics"]["pooled_generation_tokens_per_second"],37.22118066131144)
   self.assertNotIn("input_path",text);self.assertNotIn("run_id",text);self.assertIn("GPU, not NPU",local_out["device"]);self.assertEqual(local_out["quality"]["sum"],114);self.assertEqual(local_out["quality"]["possible_points"],288);self.assertEqual(local_out["original_luna_reference"]["quality"]["mean"],11.166666666666666)
 def test_allowlist_and_missing_not_zero(self):
  with tempfile.TemporaryDirectory() as tmp:
   src,dst=Path(tmp)/"in.json",Path(tmp)/"out.json";src.write_text(json.dumps(self.source));self.assertRaises(ValueError,exporter.export,src,dst,None,None,None,None);self.assertRaises(ValueError,exporter.export,src,dst,"only-one-batch",None,None,None);self.assertIsNone(json.loads(src.read_text()).get("separate_shared_context_batches"))
 def test_rejects_bad_rollup(self):
  with tempfile.TemporaryDirectory() as tmp:
   src,dst=Path(tmp)/"in.json",Path(tmp)/"out.json";bad=dict(self.source);bad["completed_runs"]=5;src.write_text(json.dumps(bad));self.assertRaises(ValueError,exporter.export,src,dst,"e","p","l","c")
if __name__=="__main__":unittest.main()
