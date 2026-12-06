#!/usr/bin/env python3
"""Read-only local catalog import planning; no authorization or deployment."""
import argparse
import hashlib
import json
from pathlib import Path
import re

MAX_BYTES=2*1024*1024
MAX_CONTROLS=4096
FIELDS={"id","source","result","evidence","kind"}
KINDS={"engineering","local-decomposition","source-id"}

def require(condition,message):
    if not condition:
        raise ValueError(message)

def pairs(items):
    result={}
    for key,value in items:
        require(key not in result,"duplicate JSON key")
        result[key]=value
    return result

def reject_constant(value):
    raise ValueError("invalid JSON constant")

def version(value):
    require(type(value) is str and re.fullmatch(r"(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})",value) is not None,"invalid version")
    return tuple(map(int,value.split(".")))

def parse(raw,expected):
    require(type(expected) is str and re.fullmatch(r"[0-9a-f]{64}",expected) is not None,"approved SHA-256 required")
    require(0<len(raw)<=MAX_BYTES,"catalog size limit")
    digest=hashlib.sha256(raw).hexdigest()
    require(digest==expected,"digest mismatch")
    value=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=reject_constant)
    require(type(value) is dict and set(value)=={"schema_version","kind","version","controls"},"invalid catalog fields")
    require(type(value["schema_version"]) is int and value["schema_version"]==1 and value["kind"]=="local-zta-catalog","unsupported catalog")
    version(value["version"])
    controls=value["controls"]
    require(type(controls) is list and 0<len(controls)<=MAX_CONTROLS,"control count limit")
    indexed={}
    for control in controls:
        require(type(control) is dict and set(control)==FIELDS,"invalid control fields")
        for key in FIELDS:
            text=control[key]
            require(type(text) is str and 0<len(text)<=8192 and bool(text.strip()) and not any(ord(ch)<32 or 0xD800<=ord(ch)<=0xDFFF for ch in text),"invalid control text")
        cid=control["id"]
        require(re.fullmatch(r"[A-Z][A-Z0-9-]{0,63}",cid) is not None and cid not in indexed,"invalid/duplicate control ID")
        require(control["kind"] in KINDS,"unsupported control kind")
        indexed[cid]=control
    return {"version":value["version"],"digest":digest,"controls":indexed}

def plan(candidate,current=None):
    new=candidate["controls"]
    old={} if current is None else current["controls"]
    if current is None:
        mode="new"
    else:
        a,b=version(candidate["version"]),version(current["version"])
        require(a>=b,"catalog downgrade rejected")
        if a==b:
            require(candidate["digest"]==current["digest"],"same-version digest conflict")
            mode="duplicate"
        else:
            mode="upgrade"
    return {"namespace":"zero-trust-architecture","candidate_version":candidate["version"],
            "candidate_sha256":candidate["digest"],"mode":mode,
            "added":sorted(new.keys()-old.keys()),"removed":sorted(old.keys()-new.keys()),
            "changed":sorted(k for k in old.keys() & new.keys() if old[k]!=new[k]),
            "approval_required":mode!="duplicate","assessments_reusable_automatically":False,
            "publisher_verified":False,"applied":False}

def read(path):
    with path.open("rb") as handle:
        raw=handle.read(MAX_BYTES+1)
    require(0<len(raw)<=MAX_BYTES,"catalog size limit")
    return raw

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["digest","plan"])
    parser.add_argument("candidate",type=Path)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--current",type=Path)
    parser.add_argument("--current-sha256")
    args=parser.parse_args()
    try:
        raw=read(args.candidate)
        if args.mode=="digest":
            require(args.expected_sha256 is None and args.current is None and args.current_sha256 is None,"unexpected digest arguments")
            print(hashlib.sha256(raw).hexdigest())
            return
        require((args.current is None)==(args.current_sha256 is None),"current file and approved digest must be paired")
        candidate=parse(raw,args.expected_sha256)
        current=parse(read(args.current),args.current_sha256) if args.current is not None else None
        print(json.dumps(plan(candidate,current),indent=2))
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError,OSError) as exc:
        parser.exit(1,f"Catalog import rejected: {type(exc).__name__}\n")

if __name__=="__main__":
    main()
