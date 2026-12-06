import copy
from datetime import date
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from assurance import validate, diff
from audit import load_json

class AssuranceTests(unittest.TestCase):
    def setUp(self):
        self.model = load_json(ROOT/"assurance/model.example.json")
        self.catalog = load_json(ROOT/"data/catalog.json")
        self.today = date(2026,12,6)

    def check(self):
        return validate(self.model,self.catalog,self.today)

    def test_valid_synthetic(self):
        result = self.check()
        self.assertEqual(result["unknown_stride"],30)
        self.assertEqual(result["not_run"],4)
        self.assertFalse(result["evidence_verified"])

    def test_missing_pep(self):
        self.model["flows"][0]["pep"] = None
        with self.assertRaises(ValueError):
            self.check()

    def test_resource_requires_protection(self):
        self.model["flows"][0]["protected"] = False
        with self.assertRaises(ValueError):
            self.check()

    def test_boundary_policy_required(self):
        self.model["flows"][1]["policy"] = ""
        with self.assertRaises(ValueError):
            self.check()

    def test_duplicate_component(self):
        self.model["components"].append(copy.deepcopy(self.model["components"][0]))
        with self.assertRaises(ValueError):
            self.check()

    def test_missing_stride(self):
        self.model["stride"][0]["review"].pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_missing_critical_scenario(self):
        self.model["scenarios"].pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_unproven_result(self):
        self.model["scenarios"][0]["status"] = "PASS"
        with self.assertRaises(ValueError):
            self.check()

    def test_expired_acceptance(self):
        self.model["risks"][0].update(status="accepted",likelihood="low",evidence=["synthetic:evidence"],
             approval_ref="synthetic:approval",approver="independent-reviewer",expires_on="2026-12-05")
        with self.assertRaises(ValueError):
            self.check()

    def test_independent_approval(self):
        risk = self.model["risks"][0]
        risk.update(status="accepted",likelihood="low",evidence=["synthetic:evidence"],
             approval_ref="synthetic:approval",approver=risk["owner"],expires_on="2026-12-31")
        with self.assertRaises(ValueError):
            self.check()

    def test_diff_policy_change(self):
        candidate = copy.deepcopy(self.model)
        candidate["flows"][0]["policy"] = "example-read-v2"
        self.assertEqual(diff(self.model,candidate)["sections"]["flows"]["changed"],["read"])
        self.assertTrue(diff(self.model,candidate)["review_required"])

    def test_reordering_no_change(self):
        candidate = copy.deepcopy(self.model)
        candidate["components"].reverse()
        self.assertFalse(diff(self.model,candidate)["review_required"])

if __name__ == "__main__":
    unittest.main()
