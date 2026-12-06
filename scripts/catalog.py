#!/usr/bin/env python3
"""Check crosswalk references against a verified local OSCAL catalog."""
import argparse
import json
from pathlib import Path
from oscal_sources import load_lock, verify_bytes

ROOT = Path(__file__).resolve().parents[1]

def collect_ids(node):
    ids = set()
    for control in node.get("controls", []):
        cid = control["id"]
        if cid in ids:
            raise ValueError(f"duplicate control: {cid}")
        nested = collect_ids(control)
        if cid in nested or (ids | {cid}) & nested:
            raise ValueError("duplicate nested control")
        ids.add(cid)
        ids.update(nested)
    for group in node.get("groups", []):
        nested = collect_ids(group)
        if ids & nested:
            raise ValueError("duplicate group control")
        ids.update(nested)
    return ids

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=ROOT / "sources/oscal")
    args = parser.parse_args()
    lock = load_lock()
    item = next(i for i in lock["files"] if i["root"] == "catalog")
    with (args.directory / item["name"]).open("rb") as handle:
        data = handle.read(item["size"] + 1)
    verify_bytes(data, item, lock["oscal_version"])
    ids = collect_ids(json.loads(data)["catalog"])
    crosswalk = json.loads((ROOT / "data/crosswalk.json").read_text(encoding="utf-8"))
    mapped = {cid for row in crosswalk["mappings"] for cid in row["nist_ids"]}
    if missing := mapped - ids:
        parser.exit(1, f"Unknown OSCAL controls: {sorted(missing)}\n")
    print(f"Found all {len(mapped)} mapped control IDs in pinned catalog.")
    print("Existence is not equivalence, applicability, baseline resolution or assessment.")

if __name__ == "__main__":
    main()
