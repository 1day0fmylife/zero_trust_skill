#!/usr/bin/env python3
"""Pinned OSCAL schemas and limited offline reference checks."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
from audit import load_json, require

ROOT = Path(__file__).resolve().parents[1]
OSCAL_VERSION = "1.2.3"
MODELS = {"catalog":"catalog","profile":"profile","component-definition":"component",
          "system-security-plan":"ssp","assessment-plan":"assessment-plan",
          "assessment-results":"assessment-results","plan-of-action-and-milestones":"poam"}
FILENAMES = dict(MODELS, **{"component-definition":"component-definition","assessment-plan":"ap","assessment-results":"ar"})

def lock_entries():
    lock=load_json(ROOT/"oscal/schemas-lock.json")
    require(lock["oscal_version"]==OSCAL_VERSION and lock["schema_version"]==1,"schema lock version")
    entries={}
    for item in lock["schemas"]:
        root=item["root"]
        require(root in MODELS and root not in entries,"unknown/duplicate model")
        name=f"oscal_{MODELS[root]}_schema.json"
        require(item["name"]==name and item["url"]==f"https://github.com/usnistgov/OSCAL/releases/download/v{OSCAL_VERSION}/{name}","invalid schema location")
        require(re.fullmatch(r"[0-9a-f]{64}",item["sha256"]) is not None and type(item["size"]) is int and 0<item["size"]<=2_000_000,"invalid digest or size")
        entries[root]=item
    require(set(entries)==set(MODELS),"incomplete lock")
    return entries

def verify_bytes(data,item):
    require(len(data)==item["size"],"schema size mismatch")
    require(hashlib.sha256(data).hexdigest()==item["sha256"],"schema SHA-256 mismatch")
    return json.loads(data)

def read_schema(directory,item):
    with (directory/item["name"]).open("rb") as handle:
        return verify_bytes(handle.read(item["size"]+1),item)

def fetch(directory):
    directory.mkdir(parents=True,exist_ok=True)
    entries=lock_entries()
    with tempfile.TemporaryDirectory(dir=directory) as temp:
        for item in entries.values():
            path=Path(temp)/item["name"]
            subprocess.run(["curl","--fail","--silent","--show-error","--location","--proto","=https","--proto-redir","=https","--max-filesize",str(item["size"]),"--max-time","60","--output",str(path),item["url"]],check=True)
            read_schema(Path(temp),item)
        for item in entries.values():
            (Path(temp)/item["name"]).replace(directory/item["name"])

def validate_document(document,schemas):
    from jsonschema.validators import validator_for, extend
    from jsonschema import FormatChecker, ValidationError
    from referencing import Registry
    import regex
    checker = FormatChecker()

    @checker.checks("regex", raises=regex.error)
    def valid_pattern(value):
        if isinstance(value,str):
            regex.compile(value)
        return True

    def pattern(validator, expression, instance, schema):
        if validator.is_type(instance,"string") and regex.search(expression,instance,timeout=0.2) is None:
            yield ValidationError("String does not match schema pattern")

    def pattern_properties(validator, expressions, instance, schema):
        if validator.is_type(instance,"object"):
            for expression, subschema in expressions.items():
                for key,value in instance.items():
                    if regex.search(expression,key,timeout=0.2):
                        yield from validator.descend(value,subschema,path=key,schema_path=expression)

    require(isinstance(document,dict) and len(document)==1,"single OSCAL root required")
    root=next(iter(document))
    require(root in schemas,"unsupported model")
    require(document[root]["metadata"]["oscal-version"]==OSCAL_VERSION,"OSCAL version mismatch")
    schema=schemas[root]
    # The official schema uses Unicode property escapes unsupported by Python re.
    validator=extend(validator_for(schema),{"pattern":pattern,"patternProperties":pattern_properties})
    validator.check_schema(schema,format_checker=checker)
    validator(schema,registry=Registry(),format_checker=checker).validate(document)
    return root


def ids(records,key):
    values=[r[key] for r in records]
    require(len(values)==len(set(values)),f"duplicate {key}")
    return set(values)

def selected(document):
    selections=document["reviewed-controls"]["control-selections"]
    require(len(selections)==1 and "include-controls" in selections[0] and "exclude-controls" not in selections[0] and "include-all" not in selections[0],"lab supports one explicit selection")
    require(all("statement-ids" not in x for x in selections[0]["include-controls"]),"statement selection outside lab")
    return ids(selections[0]["include-controls"],"control-id")

def check_bundle(bundle):
    """Limited explicit lab checks, not a general OSCAL resolver."""
    require(set(bundle)==set(MODELS),"expected seven models")
    c,p,cd,ssp,ap,ar,poam=(bundle[x] for x in MODELS)
    ids(list(bundle.values()),"uuid")
    require("groups" not in c and all("controls" not in x for x in c["controls"]),"flat catalog only")
    catalog_ids=ids(c["controls"],"id")
    imports=p["imports"]
    require(len(imports)==1 and imports[0]["href"]=="catalog.json","profile import mismatch")
    imp=imports[0]
    require(set(imp)=={"href","include-controls"} and len(imp["include-controls"])==1 and set(imp["include-controls"][0])=={"with-ids"},"unsupported profile selection")
    require(p.get("merge")=={"as-is":True} and "modify" not in p,"unsupported merge/tailoring")
    chosen=imp["include-controls"][0]["with-ids"]
    baseline=set(chosen)
    require(bool(chosen) and len(chosen)==len(baseline) and baseline<=catalog_ids,"invalid profile controls")
    require(ssp["import-profile"]["href"]=="profile.json" and ap["import-ssp"]["href"]=="ssp.json" and ar["import-ap"]["href"]=="ap.json" and poam["import-ssp"]["href"]=="ssp.json","broken import chain")
    definitions=ids(cd["components"],"uuid")
    for component in cd["components"]:
        for impl in component.get("control-implementations",[]):
            require(impl["source"]=="profile.json" and ids(impl["implemented-requirements"],"control-id")<=baseline,"component baseline mismatch")
    components=ssp["system-implementation"]["components"]
    component_ids=ids(components,"uuid")
    for component in components:
        for link in component.get("links",[]):
            if link.get("rel")=="component-definition":
                prefix="component-definition.json#"
                href=link["href"]
                require(href.startswith(prefix) and href[len(prefix):] in definitions,"broken component definition reference")
    requirements=ssp["control-implementation"]["implemented-requirements"]
    require(ids(requirements,"control-id")==baseline,"SSP control coverage mismatch")
    for requirement in requirements:
        for item in requirement.get("by-components",[]):
            require(item["component-uuid"] in component_ids,"unknown SSP component")
    ap_ids=selected(ap)
    require(bool(ap_ids) and ap_ids<=baseline,"AP outside baseline")
    require(len(ar["results"])==1,"lab supports one result")
    result=ar["results"][0]
    require(selected(result)==ap_ids,"AR scope mismatch")
    def records(body,key):
        entries=body.get(key,[])
        ids(entries,"uuid")
        return {r["uuid"]:r for r in entries}
    observations,risks=records(result,"observations"),records(result,"risks")
    poam_obs,poam_risks=records(poam,"observations"),records(poam,"risks")
    for risk in risks.values():
        require(all(x["observation-uuid"] in observations for x in risk.get("related-observations",[])),"unresolved AR observation")
    open_risks={uid for uid,risk in risks.items() if risk["status"]=="open"}
    require(open_risks<=set(poam_risks),"open risk missing in POA&M")
    for uid,risk in poam_risks.items():
        require(uid in risks and risk==risks[uid],"POA&M risk mismatch")
        require(all(x["observation-uuid"] in poam_obs for x in risk.get("related-observations",[])),"unresolved POA&M risk observation")
    for uid,observation in poam_obs.items():
        require(uid in observations and observation==observations[uid],"POA&M observation mismatch")
    covered=set()
    ids(poam["poam-items"],"uuid")
    for item in poam["poam-items"]:
        refs=ids(item.get("related-risks",[]),"risk-uuid")
        require(bool(refs) and refs<=set(poam_risks),"unresolved POA&M risk")
        covered.update(refs)
        require(ids(item.get("related-observations",[]),"observation-uuid")<=set(poam_obs),"unresolved POA&M observation")
    require(open_risks<=covered,"open risk lacks action")
    return {"models":7,"baseline_controls":len(baseline),"open_risks":len(open_risks),"limited_link_checks":True,"profile_resolved":False,"evidence_verified":False,"certification":False}

def read_bundle(directory):
    result={}
    for root,stem in FILENAMES.items():
        document=load_json(directory/(stem+".json"))
        require(isinstance(document,dict) and set(document)=={root},f"wrong root: {stem}")
        result[root]=document[root]
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["fetch","verify","validate","bundle"])
    parser.add_argument("path",type=Path,nargs="?")
    parser.add_argument("--schemas",type=Path,default=ROOT/"oscal/schemas")
    args=parser.parse_args()
    if (args.mode in {"validate","bundle"})!=(args.path is not None):
        parser.error("validate/bundle require a path; fetch/verify do not")
    try:
        if args.mode=="fetch":
            fetch(args.schemas)
        schemas={root:read_schema(args.schemas,item) for root,item in lock_entries().items()}
        if args.mode in {"fetch","verify"}:
            print(f"Verified {len(schemas)} pinned schema files.")
        elif args.mode=="validate":
            root=validate_document(load_json(args.path),schemas)
            print(f"Schema valid: {root}; no semantic or evidence assurance.")
        else:
            bundle=read_bundle(args.path)
            for root,body in bundle.items():
                try:
                    validate_document({root:body},schemas)
                except Exception as exc:
                    print(f"Schema check failed: {root}")
                    raise
            print(json.dumps(check_bundle(bundle),indent=2))
    except Exception as exc:
        # Never print the document instance or raw confidential values.
        parser.exit(1,f"OSCAL validation failed ({type(exc).__name__}): {getattr(exc,'json_path','')}\n")

if __name__=="__main__":
    main()
