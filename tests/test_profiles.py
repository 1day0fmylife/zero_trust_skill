import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from profile_scope import select

class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((ROOT / "data/catalog.json").read_text(encoding="utf-8"))
        self.index = json.loads((ROOT / "data/profiles.json").read_text(encoding="utf-8"))

    def test_all_profiles(self):
        result = select(self.index, self.catalog, [p["id"] for p in self.index["profiles"]])
        self.assertTrue({f"ENG-{n}" for n in range(25, 90)} <= set(result["control_ids"]))
        self.assertTrue(result["scope_requires_approval"])
        self.assertFalse(result["certification"])
        self.assertEqual(len(result["control_ids"]) + len(result["not_selected_ids"]), 116)

    def test_union(self):
        a = select(self.index, self.catalog, ["network"])
        b = select(self.index, self.catalog, ["device"])
        ab = select(self.index, self.catalog, ["device", "network", "network"])
        self.assertEqual(set(ab["control_ids"]), set(a["control_ids"]) | set(b["control_ids"]))
        self.assertEqual(len(ab["control_ids"]), len(set(ab["control_ids"])))

    def test_unknown_profile(self):
        with self.assertRaises(ValueError):
            select(self.index, self.catalog, ["unknown"])

    def test_catalog_version(self):
        self.index["catalog_version"] = "0.2.0"
        with self.assertRaises(ValueError):
            select(self.index, self.catalog, ["network"])

    def test_invalid_control(self):
        self.index["profiles"][0]["control_ids"].append("ENG-999")
        with self.assertRaises(ValueError):
            select(self.index, self.catalog, ["network"])

    def test_duplicate_profile(self):
        self.index["profiles"].append(copy.deepcopy(self.index["profiles"][0]))
        with self.assertRaises(ValueError):
            select(self.index, self.catalog, ["network"])

if __name__ == "__main__":
    unittest.main()
