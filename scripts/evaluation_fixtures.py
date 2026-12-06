#!/usr/bin/env python3
"""Materialize synthetic fixture metadata into a separate output directory."""
import argparse
import json
from pathlib import Path
from evaluate_agent import suite,read,ROOT,require

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    args=p.parse_args()
    s=suite()
    args.directory.mkdir(parents=True,exist_ok=True)
    for name in ("reference","partial"):
        filename=name+".synthetic.json"
        run,_=read(ROOT/"evaluation/fixtures"/filename)
        require(run["kind"]=="synthetic" and run["prompt_sha256"]=="__PROMPT_HASH__" and run["key_sha256"]=="__KEY_HASH__","invalid synthetic template")
        run["prompt_sha256"]=s["prompt_sha256"]
        run["key_sha256"]=s["key_sha256"]
        with (args.directory/filename).open("x",encoding="utf-8") as f:
            json.dump(run,f,indent=2)
            f.write("\n")

if __name__=="__main__":
    main()
