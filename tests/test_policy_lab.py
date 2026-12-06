import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from policy_lab import normalized, reference, opa_decide, cedar_decide

class PolicyLabTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "policies/vectors.json").read_text(encoding="utf-8"))
        self.valid = self.data["vectors"][0]["input"]

    def test_contract_vectors(self):
        self.assertEqual(len({v["id"] for v in self.data["vectors"]}), len(self.data["vectors"]))
        for v in self.data["vectors"]:
            with self.subTest(vector=v["id"]):
                self.assertEqual(normalized(v["input"]), v["normalized"])
                self.assertEqual(reference(v["input"]), v["expected"])

    def test_suspension_dominates(self):
        self.assertEqual(reference(dict(self.valid, suspended=True)), "DENY")

    def test_missing_attributes_deny(self):
        for field in self.valid:
            value = copy.deepcopy(self.valid)
            del value[field]
            self.assertFalse(normalized(value))
            self.assertEqual(reference(value), "DENY")

    def test_malformed_does_not_call_engines(self):
        with patch("policy_lab.run") as mocked, tempfile.TemporaryDirectory() as directory:
            value = dict(self.valid, authenticated="true")
            self.assertEqual(opa_decide("unused", value, Path(directory)), "DENY")
            self.assertEqual(cedar_decide("unused", value, Path(directory)), "DENY")
            mocked.assert_not_called()

    def test_opa_undefined_is_error(self):
        with patch("policy_lab.run", return_value=subprocess.CompletedProcess([], 0, "{}", "")), tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(RuntimeError):
                opa_decide("unused", self.valid, Path(directory))

    def test_cedar_allow_with_diagnostics_is_error(self):
        with patch("policy_lab.run", return_value=subprocess.CompletedProcess([], 0, "ALLOW\npolicy evaluation error", "")), tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(RuntimeError):
                cedar_decide("unused", self.valid, Path(directory))

    def test_cedar_expected_deny_exit_code(self):
        with patch("policy_lab.run", return_value=subprocess.CompletedProcess([], 2, "DENY\n", "")), tempfile.TemporaryDirectory() as directory:
            self.assertEqual(cedar_decide("unused", self.valid, Path(directory)), "DENY")

    def test_cedar_request_cli_format(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch("policy_lab.run", return_value=subprocess.CompletedProcess([], 0, "ALLOW\n", "")):
                self.assertEqual(cedar_decide("unused", self.valid, root), "ALLOW")
            request = json.loads((root / "request.json").read_text(encoding="utf-8"))
            self.assertEqual(request["principal"], 'User::"' + self.valid["principal_id"] + '"')
            self.assertEqual(request["action"], 'Action::"read"')
            self.assertEqual(request["resource"], 'Inventory::"' + self.valid["resource_id"] + '"')

    def test_opa_non_boolean_is_error(self):
        stdout = json.dumps({"result":[{"expressions":[{"value":"true"}]}]})
        with patch("policy_lab.run", return_value=subprocess.CompletedProcess([], 0, stdout, "")), tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(RuntimeError):
                opa_decide("unused", self.valid, Path(directory))

if __name__ == "__main__":
    unittest.main()
