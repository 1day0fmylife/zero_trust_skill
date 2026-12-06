import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from config_review import analyze, parse, sarif, read_local, MAX_BYTES, RULES

class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.pod=json.loads((ROOT/"review/fixtures/pod.json").read_text())
        self.compose=json.loads((ROOT/"review/fixtures/compose.json").read_text())

    def review(self,doc,kind="kubernetes"):
        raw=json.dumps(doc).encode()
        return analyze(parse(raw),kind,"review/example.json",hashlib.sha256(raw).hexdigest())

    def test_no_findings_not_pass(self):
        result=self.review(self.pod)
        self.assertEqual(result["findings"],[])
        self.assertEqual(result["assessment_status"],"UNKNOWN")
        self.assertEqual(result["coverage"],"PARTIAL")

    def test_pod_privilege(self):
        self.pod["spec"]["containers"][0]["securityContext"]["privileged"]=True
        f=self.review(self.pod)["findings"][0]
        self.assertEqual(f["rule_id"],"ZTR-K8S-001")
        self.assertEqual(f["json_pointer"],"/spec/containers/0/securityContext/privileged")

    def test_init_container(self):
        self.pod["spec"]["initContainers"]=[{"securityContext":{"privileged":True}}]
        self.assertEqual(self.review(self.pod)["findings"][0]["json_pointer"],"/spec/initContainers/0/securityContext/privileged")

    def test_cronjob(self):
        doc={"apiVersion":"batch/v1","kind":"CronJob","spec":{"jobTemplate":{"spec":{"template":{"spec":self.pod["spec"]}}}}}
        self.pod["spec"]["hostPID"]=True
        self.assertEqual(self.review(doc)["findings"][0]["rule_id"],"ZTR-K8S-002")

    def test_volume(self):
        self.pod["spec"]["volumes"]=[{"hostPath":{"path":"/synthetic/private-example"}}]
        result=self.review(self.pod)
        self.assertEqual(result["findings"][0]["rule_id"],"ZTR-K8S-003")
        self.assertNotIn("/synthetic/private-example",json.dumps(result))

    def test_compose(self):
        self.compose["services"]["example"]["privileged"]=True
        self.compose["services"]["example"]["cap_add"]=["ALL"]
        self.assertEqual({f["rule_id"] for f in self.review(self.compose,"compose")["findings"]},{"ZTR-COMPOSE-001","ZTR-COMPOSE-003"})

    def test_unsupported(self):
        self.pod["kind"]="Secret"
        self.assertEqual(self.review(self.pod)["coverage"],"UNSUPPORTED")
        self.compose["include"]=["external.yml"]
        self.assertEqual(self.review(self.compose,"compose")["coverage"],"UNSUPPORTED")

    def test_bad_field(self):
        self.pod["spec"]["hostPID"]="false"
        with self.assertRaises(ValueError):
            self.review(self.pod)

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            parse(b'{"a":1,"a":2}')

    def test_bounds(self):
        with self.assertRaises(ValueError):
            parse(b" "*(MAX_BYTES+1))
        with self.assertRaises(ValueError):
            parse(b"["*60+b"0"+b"]"*60)

    def test_bad_artifact(self):
        with self.assertRaises(ValueError):
            analyze(self.pod,"kubernetes","../secret.json","0"*64)

    def test_regular_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"input.json"
            p.write_text("{}")
            self.assertEqual(read_local(p),b"{}")
            link=Path(tmp)/"link.json"
            link.symlink_to(p)
            with self.assertRaises(OSError):
                read_local(link)

    def test_sarif(self):
        self.pod["spec"]["hostNetwork"]=True
        output=sarif(self.review(self.pod))
        self.assertEqual(output["version"],"2.1.0")
        run=output["runs"][0]
        f=run["results"][0]
        self.assertEqual(run["tool"]["driver"]["rules"][f["ruleIndex"]]["id"],f["ruleId"])
        self.assertNotIn("region",f["locations"][0]["physicalLocation"])
        self.assertEqual(f["properties"]["jsonPointer"],"/spec/hostNetwork")

    def test_rule_links(self):
        catalog=json.loads((ROOT/"data/catalog.json").read_text())
        ids={c["id"] for c in catalog["controls"]}
        self.assertEqual(len(RULES),6)
        self.assertTrue(all(set(rule["control_ids"])<=ids for rule in RULES.values()))

if __name__=="__main__":
    unittest.main()
