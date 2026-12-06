#!/usr/bin/env python3
"""Limited local JSON configuration review. No rendering, execution or network."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
from urllib.parse import quote

ROOT=Path(__file__).resolve().parents[1]
MAX_BYTES=1024*1024
MAX_DEPTH=48
MAX_NODES=30000
MAX_RESULTS=2000
RULES={r["id"]:r for r in json.loads((ROOT/"review/rules.json").read_text(encoding="utf-8"))["rules"]}

def require(ok,message):
    if not ok:
        raise ValueError(message)

def pairs(items):
    obj={}
    for k,v in items:
        require(k not in obj,"duplicate key")
        obj[k]=v
    return obj

def reject_constant(_):
    raise ValueError("non-finite JSON constant")

def parse(raw):
    require(0<len(raw)<=MAX_BYTES,"input size")
    obj=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=reject_constant)
    stack=[(obj,0)]
    count=0
    while stack:
        value,depth=stack.pop()
        count+=1
        require(count<=MAX_NODES and depth<=MAX_DEPTH,"input complexity")
        if isinstance(value,dict):
            stack.extend((k,depth+1) for k in value)
            stack.extend((v,depth+1) for v in value.values())
        elif isinstance(value,list):
            stack.extend((v,depth+1) for v in value)
        elif isinstance(value,str):
            require(not any(0xD800<=ord(ch)<=0xDFFF for ch in value),"invalid Unicode")
    return obj

def mapping(value):
    require(type(value) is dict,"expected object")
    return value

def sequence(value):
    require(type(value) is list,"expected array")
    return value

def flag(obj,key):
    if key in obj:
        require(type(obj[key]) is bool,"expected Boolean field")
    return obj.get(key,False)

def pointer(parts):
    return "/"+"/".join(str(p).replace("~","~0").replace("/","~1") for p in parts)

def artifact_label(value):
    require(type(value) is str and 0<len(value)<=240,"invalid artifact label")
    require(re.fullmatch(r"[A-Za-z0-9_. /-]+",value) is not None,"invalid artifact label")
    require(not value.startswith("/") and all(p not in {"",".",".."} for p in value.split("/")),"relative artifact label required")
    return value

def analyze(obj,kind,artifact,digest):
    artifact=artifact_label(artifact)
    findings=[]
    def emit(rule_id,parts):
        require(len(findings)<MAX_RESULTS,"result limit")
        rule=RULES[rule_id]
        findings.append({"rule_id":rule_id,"control_ids":rule["control_ids"],
            "severity":rule["severity"],"message":rule["title"],
            "recommendation":rule["recommendation"],"artifact":artifact,
            "json_pointer":pointer(parts),"status":"REVIEW_REQUIRED"})
    obj=mapping(obj)
    if kind=="kubernetes":
        k=obj.get("kind")
        api=obj.get("apiVersion")
        workload={"Deployment":"apps/v1","StatefulSet":"apps/v1","DaemonSet":"apps/v1","Job":"batch/v1","CronJob":"batch/v1"}
        if k=="Pod" and api=="v1":
            parts=["spec"]
        elif type(k) is str and k in workload and api==workload[k]:
            parts=["spec","jobTemplate","spec","template","spec"] if k=="CronJob" else ["spec","template","spec"]
        else:
            return report(kind,artifact,digest,[],"UNSUPPORTED","Unsupported Kubernetes kind/API version")
        spec=obj
        for part in parts:
            spec=mapping(mapping(spec)[part])
        for key in ("hostNetwork","hostPID","hostIPC"):
            if flag(spec,key):
                emit("ZTR-K8S-002",parts+[key])
        require("containers" in spec and bool(sequence(spec["containers"])),"missing containers")
        for name in ("containers","initContainers","ephemeralContainers"):
            for i,container in enumerate(sequence(spec.get(name,[]))):
                ctx=mapping(mapping(container).get("securityContext",{}))
                if flag(ctx,"privileged"):
                    emit("ZTR-K8S-001",parts+[name,i,"securityContext","privileged"])
        for i,volume in enumerate(sequence(spec.get("volumes",[]))):
            if "hostPath" in mapping(volume):
                mapping(volume["hostPath"])
                emit("ZTR-K8S-003",parts+["volumes",i,"hostPath"])
    elif kind=="compose":
        if "include" in obj or "extends" in obj:
            return report(kind,artifact,digest,[],"UNSUPPORTED","Unresolved Compose configuration")
        services=mapping(obj["services"])
        require(bool(services),"missing services")
        for name,service in sorted(services.items()):
            require(re.fullmatch(r"[A-Za-z0-9_.-]{1,128}",name) is not None,"invalid service key")
            service=mapping(service)
            if "extends" in service:
                return report(kind,artifact,digest,[],"UNSUPPORTED","Unresolved Compose service")
            prefix=["services",name]
            if flag(service,"privileged"):
                emit("ZTR-COMPOSE-001",prefix+["privileged"])
            for field in ("network_mode","pid","ipc"):
                if field in service:
                    require(type(service[field]) is str,"invalid namespace mode")
                    if "$" in service[field]:
                        return report(kind,artifact,digest,[],"UNSUPPORTED","Unresolved namespace value")
                    if service[field]=="host":
                        emit("ZTR-COMPOSE-002",prefix+[field])
            caps=sequence(service.get("cap_add",[]))
            require(all(type(cap) is str for cap in caps),"invalid capabilities")
            if any("$" in cap for cap in caps):
                return report(kind,artifact,digest,[],"UNSUPPORTED","Unresolved capability value")
            if any(cap.upper()=="ALL" for cap in caps):
                emit("ZTR-COMPOSE-003",prefix+["cap_add"])
    else:
        raise ValueError("unsupported format selector")
    return report(kind,artifact,digest,findings,"PARTIAL","Selected static checks only; other controls and runtime not assessed")

def report(kind,artifact,digest,findings,status,reason):
    return {"schema_version":1,"rule_version":"1.0.0","format":kind,
            "artifact":artifact,"sha256":digest,"coverage":status,
            "coverage_note":reason,"findings":findings,
            "assessment_status":"UNKNOWN","runtime_verified":False,"certification":False}

def sarif(result):
    rule_ids=sorted({f["rule_id"] for f in result["findings"]})
    descriptors=[{"id":rid,"shortDescription":{"text":RULES[rid]["title"]},
                  "help":{"text":RULES[rid]["recommendation"]},
                  "defaultConfiguration":{"level":"warning"},
                  "properties":{"controlIds":RULES[rid]["control_ids"]}} for rid in rule_ids]
    results=[]
    for f in result["findings"]:
        results.append({"ruleId":f["rule_id"],"ruleIndex":rule_ids.index(f["rule_id"]),
            "level":"warning","message":{"text":f["message"]+". "+f["recommendation"]},
            "locations":[{"physicalLocation":{"artifactLocation":{"uri":quote(f["artifact"],safe="/")}}}],
            "properties":{"jsonPointer":f["json_pointer"],"controlIds":f["control_ids"],
                          "reviewStatus":"REVIEW_REQUIRED"}})
    return {"version":"2.1.0","$schema":"https://json.schemastore.org/sarif-2.1.0.json",
            "runs":[{"tool":{"driver":{"name":"Zero Trust Skill configuration review","version":"1.0.0","rules":descriptors}},
                     "invocations":[{"executionSuccessful":True,
                       "properties":{"coverage":result["coverage"],"assessmentStatus":"UNKNOWN"}}],
                     "results":results,"properties":{"coverageNote":result["coverage_note"],
                         "artifactSha256":result["sha256"],"runtimeVerified":False}}]}

def read_local(path):
    # Only explicitly selected regular files, no directory walk, pipes or leaf symlinks.
    # Parent directory trust and filesystem isolation are the caller's responsibility.
    fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK|getattr(os,"O_NOFOLLOW",0))
    with os.fdopen(fd,"rb") as handle:
        require(stat.S_ISREG(os.fstat(handle.fileno()).st_mode),"regular file required")
        data=handle.read(MAX_BYTES+1)
    require(0<len(data)<=MAX_BYTES,"input size")
    return data

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind",choices=["kubernetes","compose"])
    parser.add_argument("path",type=Path)
    parser.add_argument("--artifact",help="sanitized repository-relative label; default basename")
    parser.add_argument("--output",choices=["json","sarif"],default="json")
    args=parser.parse_args()
    try:
        raw=read_local(args.path)
        result=analyze(parse(raw),args.kind,args.artifact or args.path.name,hashlib.sha256(raw).hexdigest())
        print(json.dumps(sarif(result) if args.output=="sarif" else result,indent=2))
        # Unsupported is not a successful review; findings alone never certify.
        return 2 if result["coverage"]=="UNSUPPORTED" else 0
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError,OSError,OverflowError) as exc:
        parser.exit(1,f"Configuration not assessed: {type(exc).__name__}\n")

if __name__=="__main__":
    raise SystemExit(main())
