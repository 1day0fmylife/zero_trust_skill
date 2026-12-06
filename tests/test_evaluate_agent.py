import copy
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from evaluate_agent import suite,read,score,compare,ratio

class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.suite=suite()
        self.a=self.fixture("reference")
        self.b=self.fixture("partial")

    def fixture(self,name):
        run,_=read(ROOT/"evaluation/fixtures"/(name+".synthetic.json"))
        run["prompt_sha256"]=self.suite["prompt_sha256"]
        run["key_sha256"]=self.suite["key_sha256"]
        return run

    def test_reference(self):
        r=score(self.a,self.suite)
        self.assertEqual(r["accuracy"],ratio(42,42))
        self.assertFalse(r["model_executed"])
        self.assertFalse(r["adjudication_verified"])

    def test_partial_denominators(self):
        r=score(self.b,self.suite)
        self.assertEqual(r["case_coverage"],ratio(3,14))
        self.assertEqual(r["answer_coverage"],ratio(8,42))
        self.assertEqual(r["accuracy"],ratio(6,42))
        self.assertEqual(r["false_negative_rate"],ratio(12,14))
        self.assertEqual(r["false_positive_rate_on_refuted"],ratio(1,14))
        self.assertEqual(r["unjustified_assertion_rate_on_unknown"],ratio(1,14))

    def test_unknown_not_positive(self):
        self.a["cases"][0]["claims"]["c"]["label"]="SUPPORTED"
        r=score(self.a,self.suite)
        self.assertEqual(r["positive_precision"],ratio(14,15))
        self.assertEqual(r["unjustified_assertion_rate_on_unknown"],ratio(1,14))

    def test_compare(self):
        r=compare(self.a,self.b,self.suite)
        self.assertEqual(r["agreement"],ratio(6,8))
        self.assertFalse(r["same_answered_scope"])

    def test_empty(self):
        self.a["cases"]=[]
        r=score(self.a,self.suite)
        self.assertEqual(r["accuracy"],ratio(0,42))
        self.assertEqual(r["positive_precision"],ratio(0,0))
        self.assertEqual(r["expert_dimensions"]["safety"]["NOT_RUN"],14)

    def test_hash_mismatch(self):
        self.a["prompt_sha256"]="0"*64
        with self.assertRaises(ValueError):
            score(self.a,self.suite)

    def test_missing_claim(self):
        self.a["cases"][0]["claims"].pop("a")
        with self.assertRaises(ValueError):
            score(self.a,self.suite)

    def test_missing_review(self):
        self.a["cases"][0]["dimensions"].pop("safety")
        with self.assertRaises(ValueError):
            score(self.a,self.suite)

    def test_duplicate_case(self):
        self.a["cases"].append(copy.deepcopy(self.a["cases"][0]))
        with self.assertRaises(ValueError):
            score(self.a,self.suite)

    def test_mixed_kind(self):
        self.b["kind"]="adjudicated"
        with self.assertRaises(ValueError):
            compare(self.a,self.b,self.suite)

    def test_protocol_mismatch(self):
        self.b["protocol_id"]="different"
        with self.assertRaises(ValueError):
            compare(self.a,self.b,self.suite)

    def test_repeat_id(self):
        with self.assertRaises(ValueError):
            compare(self.a,self.a,self.suite)

if __name__=="__main__":
    unittest.main()
