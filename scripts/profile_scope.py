#!/usr/bin/env python3
"""Suggest an audit scope from local profiles; never determine applicability."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def select(index, catalog, selected):
    if index["catalog_version"] != catalog["version"]:
        raise ValueError("profile/catalog version mismatch")
    profiles = index["profiles"]
    by_id = {p["id"]: p for p in profiles}
    if len(by_id) != len(profiles):
        raise ValueError("duplicate profile IDs")
    if not selected or not set(selected) <= by_id.keys():
        raise ValueError("select known profiles")
    ids = [c["id"] for c in catalog["controls"]]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate catalog control IDs")
    wanted = set()
    for pid in selected:
        scoped = by_id[pid]["control_ids"]
        if not scoped or len(scoped) != len(set(scoped)) or not set(scoped) <= set(ids):
            raise ValueError("invalid profile controls")
        wanted.update(scoped)
    return {"catalog_version": catalog["version"], "profiles": sorted(set(selected)),
            "control_ids": [cid for cid in ids if cid in wanted],
            "not_selected_ids": [cid for cid in ids if cid not in wanted],
            "scope_requires_approval": True, "certification": False}

def main():
    catalog = json.loads((ROOT / "data/catalog.json").read_text(encoding="utf-8"))
    index = json.loads((ROOT / "data/profiles.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", nargs="+", choices=[p["id"] for p in index["profiles"]])
    args = parser.parse_args()
    print(json.dumps(select(index, catalog, args.profiles), indent=2))

if __name__ == "__main__":
    main()
