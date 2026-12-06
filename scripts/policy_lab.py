#!/usr/bin/env python3
"""Offline policy conformance lab. Synthetic fixtures only; not a production PEP."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
POL = ROOT / "policies"
ID_FIELDS = ("principal_id", "resource_id", "principal_tenant", "resource_tenant")
BOOL_FIELDS = ("authenticated", "entitled", "posture_ok", "suspended")
FIELDS = set(ID_FIELDS + BOOL_FIELDS + ("schema_version", "action", "signal_age_seconds"))

def normalized(value):
    if type(value) is not dict or set(value) != FIELDS:
        return False
    if type(value["schema_version"]) is not int or value["schema_version"] != 1:
        return False
    if any(type(value[key]) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value[key]) for key in ID_FIELDS):
        return False
    if type(value["action"]) is not str or value["action"] not in ("read", "write"):
        return False
    if any(type(value[key]) is not bool for key in BOOL_FIELDS):
        return False
    age = value["signal_age_seconds"]
    return type(age) is int and 0 <= age <= 86400

def reference(value):
    if not normalized(value):
        return "DENY"
    allowed = (value["action"] == "read" and value["authenticated"]
               and value["entitled"] and value["posture_ok"]
               and not value["suspended"]
               and value["principal_tenant"] == value["resource_tenant"]
               and value["signal_age_seconds"] <= 300)
    return "ALLOW" if allowed else "DENY"

def run(command, *, timeout=20):
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)

def opa_decide(opa, value, directory):
    if not normalized(value):
        return "DENY"
    input_path = directory / "input.json"
    input_path.write_text(json.dumps(value), encoding="utf-8")
    result = run([opa, "eval", "--strict-builtin-errors", "--format=json",
                  "--data", str(POL / "rego/inventory.rego"), "--input", str(input_path),
                  "data.zta.inventory.allow"])
    if result.returncode != 0 or result.stderr.strip():
        raise RuntimeError("OPA evaluation error")
    output = json.loads(result.stdout)
    results = output.get("result", [])
    if len(results) != 1 or len(results[0].get("expressions", [])) != 1:
        raise RuntimeError("OPA undefined or ambiguous decision")
    decision = results[0]["expressions"][0].get("value")
    if type(decision) is not bool:
        raise RuntimeError("OPA decision is not Boolean")
    return "ALLOW" if decision else "DENY"

def cedar_decide(cedar, value, directory):
    if not normalized(value):
        return "DENY"
    entities = [
        {"uid": {"type": "User", "id": value["principal_id"]},
         "attrs": {"tenant": value["principal_tenant"]}, "parents": []},
        {"uid": {"type": "Inventory", "id": value["resource_id"]},
         "attrs": {"tenant": value["resource_tenant"]}, "parents": []},
    ]
    request = {
        "principal": {"type": "User", "id": value["principal_id"]},
        "action": {"type": "Action", "id": value["action"]},
        "resource": {"type": "Inventory", "id": value["resource_id"]},
        "context": {key: value[key] for key in BOOL_FIELDS + ("signal_age_seconds",)},
    }
    ep, rp = directory / "entities.json", directory / "request.json"
    ep.write_text(json.dumps(entities), encoding="utf-8")
    rp.write_text(json.dumps(request), encoding="utf-8")
    result = run([cedar, "authorize", "--policies", str(POL / "cedar/inventory.cedar"),
                  "--schema", str(POL / "cedar/schema.json"), "--schema-format", "json",
                  "--entities", str(ep), "--request-json", str(rp)])
    # CLI 4.15.0: 0=ALLOW, 2=DENY; diagnostics are additional output.
    # A decision with diagnostics is an error, not a clean allow/deny.
    if result.stderr.strip():
        raise RuntimeError("Cedar emitted diagnostics")
    decision = result.stdout.strip()
    if (result.returncode, decision) not in ((0, "ALLOW"), (2, "DENY")):
        raise RuntimeError("Cedar evaluation error or unexpected diagnostics: " + result.stdout[:400])
    return decision

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opa", help="absolute path or executable name; optional")
    parser.add_argument("--cedar", help="absolute path or executable name; optional")
    args = parser.parse_args()
    data = json.loads((POL / "vectors.json").read_text(encoding="utf-8"))
    if data["contract_version"] != 1:
        raise ValueError("contract version mismatch")
    if args.opa:
        result = run([args.opa, "check", "--strict", str(POL / "rego/inventory.rego")])
        if result.returncode:
            raise RuntimeError(result.stderr)
    if args.cedar:
        result = run([args.cedar, "validate", "--schema", str(POL / "cedar/schema.json"),
                      "--schema-format", "json", "--policies", str(POL / "cedar/inventory.cedar")])
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
    compared = 0
    with tempfile.TemporaryDirectory() as temp:
        for vector in data["vectors"]:
            value, expected = vector["input"], vector["expected"]
            if normalized(value) != vector["normalized"] or reference(value) != expected:
                raise ValueError(f"reference mismatch: {vector['id']}")
            for name, executable, evaluator in (("OPA", args.opa, opa_decide), ("Cedar", args.cedar, cedar_decide)):
                if executable:
                    actual = evaluator(executable, value, Path(temp))
                    if actual != expected:
                        raise ValueError(f"{name} mismatch: {vector['id']}: {actual} != {expected}")
                    if vector["normalized"]:
                        compared += 1
    print(f"PASS: {len(data['vectors'])} contract/reference vectors, {compared} real-engine evaluations")
    print("Synthetic lab only; no production assurance. Missing optional engines were not tested.")

if __name__ == "__main__":
    main()
