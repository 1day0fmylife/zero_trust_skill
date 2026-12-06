#!/usr/bin/env python3
"""Explicit online download or offline verification of pinned upstream bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile
from urllib.request import Request, build_opener, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "sources/oscal-lock.json"

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("redirect rejected")

def load_lock():
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    commit = lock["commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("invalid pinned commit")
    prefix = f"https://raw.githubusercontent.com/usnistgov/oscal-content/{commit}/nist.gov/SP800-53/rev5/json/"
    names = set()
    for item in lock["files"]:
        name = item["name"]
        if not re.fullmatch(r"NIST_SP-800-53_rev5_(catalog|(LOW|MODERATE|HIGH|PRIVACY)-baseline_profile)\.json", name):
            raise ValueError("invalid source name")
        if name in names or item["url"] != prefix + name:
            raise ValueError("duplicate or unexpected URL")
        if not re.fullmatch(r"[0-9a-f]{40}", item["git_blob_sha1"]) or not 0 < item["size"] <= 20_000_000:
            raise ValueError("invalid lock metadata")
        if item["root"] != ("catalog" if name.endswith("_catalog.json") else "profile"):
            raise ValueError("invalid model type")
        names.add(name)
    if len(names) != 5:
        raise ValueError("expected one catalog and four profiles")
    return lock

def verify_bytes(data, item, oscal_version):
    if len(data) != item["size"]:
        raise ValueError(f"size mismatch: {item['name']}")
    # Git object identity, not a substitute for signatures or a trusted SHA-256.
    blob = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data, usedforsecurity=False).hexdigest()
    if blob != item["git_blob_sha1"]:
        raise ValueError(f"Git blob mismatch: {item['name']}")
    model = json.loads(data)[item["root"]]
    if model["metadata"]["oscal-version"] != oscal_version:
        raise ValueError(f"OSCAL version mismatch: {item['name']}")
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["fetch", "verify"])
    parser.add_argument("--directory", type=Path, default=ROOT / "sources/oscal")
    args = parser.parse_args()
    lock = load_lock()
    directory = args.directory
    if args.mode == "fetch":
        directory.mkdir(parents=True, exist_ok=True)
        opener = build_opener(NoRedirect())
        # Stage and validate every response before publishing any downloaded file.
        with tempfile.TemporaryDirectory(dir=directory) as stage:
            staged = Path(stage)
            for item in lock["files"]:
                with opener.open(Request(item["url"], headers={"User-Agent": "zero-trust-skill/0.2.0"}), timeout=45) as response:
                    data = response.read(item["size"] + 1)
                verify_bytes(data, item, lock["oscal_version"])
                (staged / item["name"]).write_bytes(data)
            for item in lock["files"]:
                (staged / item["name"]).replace(directory / item["name"])
    for item in lock["files"]:
        path = directory / item["name"]
        with path.open("rb") as handle:
            data = handle.read(item["size"] + 1)
        print(f"{verify_bytes(data, item, lock['oscal_version'])}  {item['name']}")
    print("Verified pinned Git objects; printed SHA-256 is a local digest, not an independent signature.")

if __name__ == "__main__":
    main()
