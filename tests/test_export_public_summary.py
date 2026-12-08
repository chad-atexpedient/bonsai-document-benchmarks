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
 def test_allowlist_and_missing_not_zero(self):
  with tempfile.TemporaryDirectory() as tmp:
   src,dst=Path(tmp)/"in.json",Path(tmp)/"out.json";src.write_text(json.dumps(self.source));exporter.export(src,dst);text=dst.read_text();data=json.loads(text);self.assertNotIn("MUST_NOT_LEAK",text);self.assertEqual(data["not_executed"],2);self.assertIsNone(data["by_format"]["XLSX"]["quality"]["mean"])
 def test_rejects_bad_rollup(self):
  with tempfile.TemporaryDirectory() as tmp:
   src,dst=Path(tmp)/"in.json",Path(tmp)/"out.json";bad=dict(self.source);bad["completed_runs"]=5;src.write_text(json.dumps(bad));self.assertRaises(ValueError,exporter.export,src,dst)
if __name__=="__main__":unittest.main()
