import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from scm_import import parse,plan,MAX_BYTES

class ScmImportTests(unittest.TestCase):
    def setUp(self):
        self.raw=(ROOT/"data/catalog.json").read_bytes()
        self.doc=json.loads(self.raw)
        self.current=parse(self.raw,hashlib.sha256(self.raw).hexdigest())

    def parsed(self,doc):
        raw=json.dumps(doc).encode()
        return parse(raw,hashlib.sha256(raw).hexdigest())

    def test_new(self):
        result=plan(self.current)
        self.assertEqual(len(result["added"]),116)
        self.assertFalse(result["applied"])
        self.assertTrue(result["approval_required"])

    def test_replay(self):
        self.assertEqual(plan(self.current,self.current)["mode"],"duplicate")

    def test_version_conflict(self):
        self.doc["controls"][0]["result"]="Changed"
        with self.assertRaises(ValueError):
            plan(self.parsed(self.doc),self.current)

    def test_upgrade_diff(self):
        self.doc["version"]="0.10.0"
        removed=self.doc["controls"].pop()["id"]
        changed=self.doc["controls"][0]["id"]
        self.doc["controls"][0]["result"]="Changed"
        extra=copy.deepcopy(self.doc["controls"][0])
        extra["id"]="ENG-999"
        self.doc["controls"].append(extra)
        result=plan(self.parsed(self.doc),self.current)
        self.assertEqual(result["removed"],[removed])
        self.assertEqual(result["changed"],[changed])
        self.assertEqual(result["added"],["ENG-999"])
        self.assertFalse(result["assessments_reusable_automatically"])

    def test_downgrade(self):
        self.doc["version"]="0.6.0"
        with self.assertRaises(ValueError):
            plan(self.parsed(self.doc),self.current)

    def test_wrong_digest(self):
        with self.assertRaises(ValueError):
            parse(self.raw,"0"*64)

    def test_duplicate_keys(self):
        raw=b'{"kind":"x","kind":"y"}'
        with self.assertRaises(ValueError):
            parse(raw,hashlib.sha256(raw).hexdigest())

    def test_duplicate_control(self):
        self.doc["controls"].append(copy.deepcopy(self.doc["controls"][0]))
        with self.assertRaises(ValueError):
            self.parsed(self.doc)

    def test_oversized(self):
        raw=b" "*(MAX_BYTES+1)
        with self.assertRaises(ValueError):
            parse(raw,hashlib.sha256(raw).hexdigest())

    def test_unexpected_field(self):
        self.doc["controls"][0]["extra"]=True
        with self.assertRaises(ValueError):
            self.parsed(self.doc)

if __name__=="__main__":
    unittest.main()
