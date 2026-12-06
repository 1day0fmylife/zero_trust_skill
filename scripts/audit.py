#!/usr/bin/env python3
"""Validate local assessment records; never certify control implementation."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"PASS", "PARTIAL", "FAIL", "UNKNOWN", "N/A"}

def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)

def require(ok, message):
    if not ok:
        raise ValueError(message)

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def validate(report, ids, version):
    require(isinstance(report, dict), "report must be an object")
    require(report.get("schema_version") == 1 and report.get("catalog_version") == version, "version mismatch")
    for key in ("scope", "system_version", "assessor", "assessment_date"):
        require(nonempty(report.get(key)), f"missing {key}")
    asof = date.fromisoformat(report["assessment_date"])
    require(asof <= date.today(), "assessment date is in the future")
    scope = report.get("control_ids")
    require(isinstance(scope, list) and scope and all(isinstance(i, str) and i in ids for i in scope), "invalid control scope")
    require(len(scope) == len(set(scope)), "duplicate scoped control")
    require(nonempty(report.get("scope_rationale")), "missing scope rationale")
    assessments = report.get("assessments")
    require(isinstance(assessments, list), "missing assessments")
    seen = set()
    counts = {key: 0 for key in sorted(STATUSES)}
    for entry in assessments:
        require(isinstance(entry, dict), "invalid assessment")
        cid = entry.get("control_id")
        require(isinstance(cid, str) and cid in scope and cid not in seen, f"unknown or duplicate assessment: {cid}")
        seen.add(cid)
        status = entry.get("status")
        require(isinstance(status, str) and status in STATUSES, f"{cid}: invalid status")
        require(nonempty(entry.get("rationale")), f"{cid}: missing rationale")
        evidence = entry.get("evidence")
        require(isinstance(evidence, list), f"{cid}: missing evidence list")
        if status in {"PASS", "PARTIAL", "FAIL"}:
            require(bool(evidence), f"{cid}: evidence required")
        if status == "N/A":
            require(nonempty(entry.get("approval_ref")), f"{cid}: N/A requires approval reference")
        for item in evidence:
            require(isinstance(item, dict), f"{cid}: invalid evidence")
            for key in ("ref", "method", "observed_at", "system_version", "observation"):
                require(nonempty(item.get(key)), f"{cid}: missing evidence {key}")
            require(item["method"] in {"examine", "interview", "test"}, f"{cid}: invalid method")
            require(date.fromisoformat(item["observed_at"]) <= asof, f"{cid}: evidence after assessment date")
            require(item["system_version"] == report["system_version"], f"{cid}: evidence version mismatch")
        if status in {"FAIL", "PARTIAL"}:
            require(nonempty(entry.get("next_action")) and nonempty(entry.get("owner")), f"{cid}: remediation and owner required")
        counts[status] += 1
    require(seen == set(scope), f"missing scoped controls: {sorted(set(scope)-seen)}")
    return {"scope_count": len(scope), "out_of_scope_count": len(ids-set(scope)), "statuses": counts,
            "evidence_verified": False, "certification": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    catalog = load_json(ROOT / "data/catalog.json")
    try:
        result = validate(load_json(args.report), {c["id"] for c in catalog["controls"]}, catalog["version"])
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"Invalid assessment: {exc}\n")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
