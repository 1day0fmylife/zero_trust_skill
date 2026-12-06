import copy
import hashlib
import json
from datetime import date
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit import validate, load_json
from catalog import collect_ids
from oscal_sources import load_lock, verify_bytes

class AssessmentTests(unittest.TestCase):
    def setUp(self):
        self.report = load_json(ROOT / "examples/assessment.example.json")
        catalog = load_json(ROOT / "data/catalog.json")
        self.ids = {c["id"] for c in catalog["controls"]}
        self.version = catalog["version"]
        # Fixture remains portable even if tests are run before its nominal date.
        today = date.today().isoformat()
        self.report["assessment_date"] = today
        self.report["assessments"][0]["evidence"][0]["observed_at"] = today

    def check(self):
        return validate(self.report, self.ids, self.version)

    def test_valid(self):
        result = self.check()
        self.assertEqual(result["scope_count"], 3)
        self.assertEqual(result["out_of_scope_count"], len(self.ids) - 3)
        self.assertFalse(result["evidence_verified"])
        self.assertFalse(result["certification"])

    def test_pass_without_evidence(self):
        self.report["assessments"][0]["evidence"] = []
        with self.assertRaises(ValueError):
            self.check()

    def test_missing_control(self):
        self.report["assessments"].pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_duplicate_control(self):
        self.report["assessments"].append(copy.deepcopy(self.report["assessments"][0]))
        with self.assertRaises(ValueError):
            self.check()

    def test_evidence_version(self):
        self.report["assessments"][0]["evidence"][0]["system_version"] = "old"
        with self.assertRaises(ValueError):
            self.check()

    def test_na_needs_approval(self):
        self.report["assessments"][1]["status"] = "N/A"
        with self.assertRaises(ValueError):
            self.check()

    def test_partial_needs_action(self):
        self.report["assessments"][0]["status"] = "PARTIAL"
        with self.assertRaises(ValueError):
            self.check()

    def test_out_of_scope(self):
        self.report["assessments"][0]["control_id"] = "ZT-01"
        with self.assertRaises(ValueError):
            self.check()

class SourceTests(unittest.TestCase):
    def test_lock(self):
        self.assertEqual(len(load_lock()["files"]), 5)

    def test_blob_integrity(self):
        data = b'{"catalog":{"metadata":{"oscal-version":"1.2.3"}}}'
        item = {"name":"fixture", "size":len(data), "root":"catalog",
                "git_blob_sha1":hashlib.sha1(f"blob {len(data)}\0".encode()+data, usedforsecurity=False).hexdigest()}
        self.assertEqual(verify_bytes(data,item,"1.2.3"), hashlib.sha256(data).hexdigest())
        with self.assertRaises(ValueError):
            verify_bytes(data.replace(b"1.2.3", b"1.2.2"),item,"1.2.3")
        with self.assertRaises(ValueError):
            verify_bytes(data,item,"1.2.2")

    def test_recursive_ids(self):
        node = {"groups":[{"controls":[{"id":"ac-1","controls":[{"id":"ac-1.1"}]}]}]}
        self.assertEqual(collect_ids(node), {"ac-1","ac-1.1"})
        with self.assertRaises(ValueError):
            collect_ids({"controls":[{"id":"a"},{"id":"a"}]})

if __name__ == "__main__":
    unittest.main()
