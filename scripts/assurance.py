#!/usr/bin/env python3
"""Validate declarations and diff architecture models; no network access."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
from audit import load_json, require, nonempty

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {"S", "T", "R", "I", "D", "E"}
SECTIONS = ("zones", "components", "flows", "risks", "stride", "scenarios")

def indexed(model, key):
    values = model.get(key)
    require(isinstance(values, list), f"missing list {key}")
    result = {}
    for entry in values:
        require(isinstance(entry, dict), f"invalid {key} entry")
        uid = entry.get("id")
        require(isinstance(uid, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", uid) is not None and uid not in result, f"invalid or duplicate {key} ID")
        result[uid] = entry
    return result

def validate(model, catalog, today=None):
    today = today or date.today()
    require(isinstance(model, dict), "model must be object")
    require(type(model.get("schema_version")) is int and model["schema_version"] == 1, "invalid schema version")
    require(model.get("catalog_version") == catalog["version"], "catalog version mismatch")
    for k in ("system_version", "scope", "assessment_date"):
        require(nonempty(model.get(k)), f"missing {k}")
    asof = date.fromisoformat(model["assessment_date"])
    require(asof <= today, "future assessment date")
    zones, components, flows, risks, stride, scenarios = (indexed(model, k) for k in SECTIONS)
    require(bool(zones) and bool(components), "empty architecture")
    ids = {c["id"] for c in catalog["controls"]}
    for z in zones.values():
        require(nonempty(z.get("owner")), "zone owner missing")
    for c in components.values():
        require(c.get("zone") in zones and nonempty(c.get("owner")), "component zone or owner missing")
        require(c.get("kind") in {"subject","resource","pep","pdp","pa","identity","context","audit","other"}, "unknown kind")
        require(type(c.get("critical")) is bool, "criticality must be Boolean")
    for f in flows.values():
        require(f.get("source") in components and f.get("target") in components, "flow endpoint missing")
        require(type(f.get("protected")) is bool, "protected must be Boolean")
        require(nonempty(f.get("owner")) and nonempty(f.get("purpose")), "flow owner or purpose missing")
        source, target = components[f["source"]], components[f["target"]]
        if target["kind"] == "resource":
            require(f["protected"], "resource flow must be declared protected")
        if f["protected"]:
            require(f.get("pep") in components and components[f["pep"]]["kind"] == "pep", "protected flow missing declared PEP")
        if f["protected"] or source["zone"] != target["zone"]:
            require(nonempty(f.get("policy")), "policy required")
        if f.get("pep") is not None:
            require(f["pep"] in components and components[f["pep"]]["kind"] == "pep", "invalid PEP reference")
    require(set(stride) == set(components), "STRIDE component coverage incomplete")
    for item in stride.values():
        review = item.get("review")
        require(isinstance(review, list) and len(review) == 6, "six STRIDE categories required")
        require(all(isinstance(r, dict) for r in review), "invalid STRIDE entry")
        require({r.get("category") for r in review} == CATEGORIES, "STRIDE categories missing or duplicate")
        for r in review:
            require(r.get("status") in {"UNKNOWN","REVIEWED","N/A"} and nonempty(r.get("rationale")), "invalid STRIDE review")
            if r["status"] == "REVIEWED":
                require(nonempty(r.get("evidence_ref")), "review evidence reference required")
    for risk in risks.values():
        require(risk.get("target") in components or risk.get("target") in flows, "invalid risk target")
        require(risk.get("category") in CATEGORIES, "invalid risk category")
        for k in ("description", "owner", "mitigation"):
            require(nonempty(risk.get(k)), f"risk missing {k}")
        require(risk.get("impact") in {"low","medium","high","critical","unknown"}, "invalid impact")
        require(risk.get("likelihood") in {"low","medium","high","unknown"}, "invalid likelihood")
        controls = risk.get("control_ids")
        require(isinstance(controls, list) and controls and len(controls) == len(set(controls)) and set(controls) <= ids, "invalid risk controls")
        evidence = risk.get("evidence")
        require(isinstance(evidence, list) and all(nonempty(e) for e in evidence), "invalid risk evidence")
        require(risk.get("status") in {"open","mitigated","accepted"}, "invalid risk status")
        if risk["status"] in {"mitigated","accepted"}:
            require(bool(evidence), "risk evidence required")
        if risk["status"] == "accepted":
            require(nonempty(risk.get("approval_ref")) and nonempty(risk.get("approver")), "risk approval required")
            require(risk["approver"] != risk["owner"], "independent risk approval required")
            require(risk["impact"] != "unknown" and risk["likelihood"] != "unknown", "unassessed risk cannot be accepted")
            require(date.fromisoformat(risk["expires_on"]) >= today, "expired risk acceptance")
    covered = set()
    for s in scenarios.values():
        require(s.get("component") in components, "scenario dependency missing")
        for k in ("expected","owner","stop_condition"):
            require(nonempty(s.get(k)), f"scenario missing {k}")
        require(s.get("status") in {"NOT_RUN","PASS","FAIL"}, "invalid scenario status")
        evidence = s.get("evidence")
        require(isinstance(evidence, list) and all(nonempty(e) for e in evidence), "invalid scenario evidence")
        if s["status"] != "NOT_RUN":
            require(bool(evidence), "scenario result requires evidence")
        covered.add(s["component"])
    require({c["id"] for c in components.values() if c["critical"]} <= covered, "critical dependency lacks scenario")
    return {"components":len(components),"flows":len(flows),"risks":len(risks),"scenarios":len(scenarios),
            "unknown_stride":sum(r["status"]=="UNKNOWN" for v in stride.values() for r in v["review"]),
            "not_run":sum(s["status"]=="NOT_RUN" for s in scenarios.values()),
            "declarations_only":True,"evidence_verified":False,"certification":False}

def diff(before, after):
    result = {}
    for key in SECTIONS:
        a, b = indexed(before,key), indexed(after,key)
        result[key] = {"added":sorted(b.keys()-a.keys()),"removed":sorted(a.keys()-b.keys()),
                       "changed":sorted(i for i in a.keys() & b.keys() if a[i]!=b[i])}
    metadata_changed = sorted(k for k in ("scope","system_version","catalog_version","assessment_date") if before.get(k)!=after.get(k))
    review = bool(metadata_changed or any(v for group in result.values() for v in group.values()))
    return {"sections":result,"metadata_changed":metadata_changed,"review_required":review,
            "runtime_verified":False,"certification":False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["validate","diff"])
    parser.add_argument("model", type=Path)
    parser.add_argument("candidate", type=Path, nargs="?")
    args = parser.parse_args()
    if (args.mode == "diff") != (args.candidate is not None):
        parser.error("diff requires two models; validate requires one")
    try:
        catalog = load_json(ROOT / "data/catalog.json")
        first = load_json(args.model)
        result = validate(first,catalog)
        if args.mode == "diff":
            second = load_json(args.candidate)
            validate(second,catalog)
            result = diff(first,second)
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(1,f"Invalid architecture model: {exc}\n")
    print(json.dumps(result,indent=2))

if __name__ == "__main__":
    main()
