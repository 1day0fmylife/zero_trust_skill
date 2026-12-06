import hashlib
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from oscal_schema import check_bundle, read_bundle, lock_entries, verify_bytes

class OscalBundleTests(unittest.TestCase):
    def setUp(self):
        self.bundle=read_bundle(ROOT/"oscal/examples")

    def test_valid_bundle(self):
        result=check_bundle(self.bundle)
        self.assertEqual(result["models"],7)
        self.assertEqual(result["baseline_controls"],2)
        self.assertFalse(result["evidence_verified"])
        self.assertFalse(result["profile_resolved"])

    def test_lock(self):
        self.assertEqual(len(lock_entries()),7)

    def test_digest(self):
        raw=b'{}'
        item={"size":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
        self.assertEqual(verify_bytes(raw,item),{})
        with self.assertRaises(ValueError):
            verify_bytes(b'[]',item)

    def test_bad_import(self):
        self.bundle["assessment-results"]["import-ap"]["href"]="missing.json"
        with self.assertRaises(ValueError):
            check_bundle(self.bundle)

    def test_unknown_control(self):
        self.bundle["profile"]["imports"][0]["include-controls"][0]["with-ids"].append("unknown")
        with self.assertRaises(ValueError):
            check_bundle(self.bundle)

    def test_invalid_component(self):
        self.bundle["system-security-plan"]["control-implementation"]["implemented-requirements"][0]["by-components"][0]["component-uuid"]="unknown"
        with self.assertRaises(ValueError):
            check_bundle(self.bundle)

    def test_scope_mismatch(self):
        self.bundle["assessment-results"]["results"][0]["reviewed-controls"]["control-selections"][0]["include-controls"].pop()
        with self.assertRaises(ValueError):
            check_bundle(self.bundle)

    def test_missing_open_risk(self):
        self.bundle["plan-of-action-and-milestones"]["risks"]=[]
        with self.assertRaises(ValueError):
            check_bundle(self.bundle)

    def test_missing_action(self):
        self.bundle["plan-of-action-and-milestones"]["poam-items"]=[]
        with self.assertRaises(ValueError):
            check_bundle(self.bundle)

    def test_unsupported_profile(self):
        self.bundle["profile"]["modify"]={}
        with self.assertRaises(ValueError):
            check_bundle(self.bundle)

    def test_duplicate_document_uuid(self):
        self.bundle["profile"]["uuid"]=self.bundle["catalog"]["uuid"]
        with self.assertRaises(ValueError):
            check_bundle(self.bundle)

if __name__=="__main__":
    unittest.main()
