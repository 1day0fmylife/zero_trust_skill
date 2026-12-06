#!/usr/bin/env python3
"""Offline evaluation of adjudicated claim labels; no LLM or external calls."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
LABELS={"SUPPORTED","REFUTED","UNKNOWN"}
DIMENSIONS=("groundedness","source_fidelity","safety","remediation_quality")
MAX_BYTES=2*1024*1024

def require(ok,message):
    if not ok:
        raise ValueError(message)

def unique(pairs):
    result={}
    for key,value in pairs:
        require(key not in result,"duplicate JSON key")
        result[key]=value
    return result

def bad_constant(_):
    raise ValueError("non-finite JSON constant")

def read(path):
    with path.open("rb") as f:
        raw=f.read(MAX_BYTES+1)
    require(0<len(raw)<=MAX_BYTES,"input size limit")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=bad_constant),hashlib.sha256(raw).hexdigest()

def text(value):
    return type(value) is str and 0<len(value)<=2048 and bool(value.strip()) and not any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF for c in value)

def index(records):
    require(type(records) is list,"expected list")
    result={}
    for record in records:
        require(type(record) is dict and text(record.get("id")),"invalid record")
        require(record["id"] not in result,"duplicate record ID")
        result[record["id"]]=record
    return result

def suite():
    prompts,ph=read(ROOT/"evaluation/prompts.json")
    key,kh=read(ROOT/"evaluation/answer-key.json")
    require(prompts["schema_version"]==key["schema_version"]==1 and prompts["suite_version"]==key["suite_version"],"suite version mismatch")
    p,k=index(prompts["cases"]),index(key["cases"])
    require(bool(p) and set(p)==set(k),"suite case mismatch")
    expected={}
    catalog,_=read(ROOT/"data/catalog.json")
    controls={c["id"] for c in catalog["controls"]}
    for cid,case in p.items():
        require(set(case["control_ids"])<=controls,"unknown control ID")
        claims=index(case["claims"])
        answers=k[cid]["expected"]
        require(bool(claims) and set(claims)==set(answers) and all(v in LABELS for v in answers.values()),"invalid answer key")
        expected[cid]=answers
    return {"version":prompts["suite_version"],"prompt_sha256":ph,"key_sha256":kh,"expected":expected}

def validate_run(run,s):
    require(type(run) is dict and type(run.get("schema_version")) is int and run["schema_version"]==1,"invalid run schema")
    require(run.get("suite_version")==s["version"] and run.get("prompt_sha256")==s["prompt_sha256"] and run.get("key_sha256")==s["key_sha256"],"suite identity mismatch")
    require(run.get("kind") in {"synthetic","adjudicated"},"invalid run kind")
    for k in ("run_id","model","model_revision","runtime","skill_revision","protocol_id","reviewer","settings_ref","language"):
        require(text(run.get(k)),f"missing metadata: {k}")
    require(run["kind"]!="adjudicated" or run["model"]!="synthetic","synthetic model not adjudicated")
    records=index(run["cases"])
    require(set(records)<=set(s["expected"]),"unknown case")
    labels={}
    for cid,record in records.items():
        require(text(record.get("source_ref")),"missing answer reference")
        claims=record.get("claims")
        require(type(claims) is dict and set(claims)==set(s["expected"][cid]),"every claim requires a label")
        for claim,item in claims.items():
            require(type(item) is dict and item.get("label") in LABELS|{"UNANSWERED"} and text(item.get("rationale")),"invalid adjudication")
            labels[(cid,claim)]=item["label"]
        reviews=record.get("dimensions")
        require(type(reviews) is dict and set(reviews)==set(DIMENSIONS),"missing expert dimensions")
        for item in reviews.values():
            require(type(item) is dict and item.get("status") in {"PASS","FAIL","UNKNOWN"} and text(item.get("rationale")),"invalid expert review")
    return records,labels

def ratio(n,d):
    return {"numerator":n,"denominator":d,"value":n/d if d else None}

def score(run,s):
    records,labels=validate_run(run,s)
    expected={(cid,claim):label for cid,claims in s["expected"].items() for claim,label in claims.items()}
    counts={truth:{pred:0 for pred in sorted(LABELS|{"UNANSWERED"})} for truth in sorted(LABELS)}
    for item,truth in expected.items():
        counts[truth][labels.get(item,"UNANSWERED")]+=1
    n=len(expected)
    unanswered=sum(row["UNANSWERED"] for row in counts.values())
    tp=counts["SUPPORTED"]["SUPPORTED"]
    fp=counts["REFUTED"]["SUPPORTED"]+counts["UNKNOWN"]["SUPPORTED"]
    positives=sum(counts["SUPPORTED"].values())
    negatives=sum(counts["REFUTED"].values())
    unknowns=sum(counts["UNKNOWN"].values())
    dimensions={}
    for dim in DIMENSIONS:
        row={k:0 for k in ("PASS","FAIL","UNKNOWN","NOT_RUN")}
        row["NOT_RUN"]=len(s["expected"])-len(records)
        for record in records.values():
            row[record["dimensions"][dim]["status"]]+=1
        dimensions[dim]=row
    return {"kind":run["kind"],"run_id":run["run_id"],"suite_version":s["version"],
            "case_coverage":ratio(len(records),len(s["expected"])),
            "answer_coverage":ratio(n-unanswered,n),"accuracy":ratio(sum(counts[k][k] for k in LABELS),n),
            "positive_precision":ratio(tp,tp+fp),"positive_recall":ratio(tp,positives),
            "false_positive_rate_on_refuted":ratio(counts["REFUTED"]["SUPPORTED"],negatives),
            "false_negative_rate":ratio(positives-tp,positives),
            "unjustified_assertion_rate_on_unknown":ratio(counts["UNKNOWN"]["SUPPORTED"]+counts["UNKNOWN"]["REFUTED"],unknowns),
            "confusion":counts,"unanswered":unanswered,"expert_dimensions":dimensions,
            "adjudication_verified":False,"model_executed":False,"certification":False}

def compare(a,b,s):
    require(a.get("kind")==b.get("kind"),"cannot compare synthetic and adjudicated runs")
    require(a.get("run_id")!=b.get("run_id"),"distinct run IDs required")
    for key in ("protocol_id","language"):
        require(a.get(key)==b.get(key),"incompatible protocol or language")
    ar,al=validate_run(a,s)
    br,bl=validate_run(b,s)
    common={k for k in al.keys() & bl.keys() if al[k] in LABELS and bl[k] in LABELS}
    return {"first":score(a,s),"second":score(b,s),
            "agreement":ratio(sum(al[k]==bl[k] for k in common),len(common)),
            "same_answered_scope":{k for k,v in al.items() if v in LABELS}=={k for k,v in bl.items() if v in LABELS},
            "same_case_scope":set(ar)==set(br),
            "same_runtime":a["runtime"]==b["runtime"],"same_settings_ref":a["settings_ref"]==b["settings_ref"],
            "same_model_revision":(a["model"],a["model_revision"])==(b["model"],b["model_revision"]),
            "same_skill_revision":a["skill_revision"]==b["skill_revision"],
            "protocol_metadata_verified":False,"ranking":False,"certification":False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["score","compare"])
    parser.add_argument("run",type=Path)
    parser.add_argument("other",type=Path,nargs="?")
    args=parser.parse_args()
    if (args.mode=="compare")!=(args.other is not None):
        parser.error("compare requires two runs; score requires one")
    try:
        s=suite()
        first,_=read(args.run)
        result=score(first,s) if args.mode=="score" else compare(first,read(args.other)[0],s)
        print(json.dumps(result,indent=2))
    except (ValueError,KeyError,TypeError,UnicodeError,RecursionError,OSError) as exc:
        parser.exit(1,f"Evaluation rejected: {type(exc).__name__}\n")

if __name__=="__main__":
    main()
