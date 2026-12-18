"""Held-out human consensus vs one LLM judge, with mirrored position diagnostics.

Human labels must come from an independent calibration set, never final test.
Outputs a validation record, not a guarantee of humor ground truth.
"""
import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from humor_judgement.core import read_jsonl, validate_packet, validate_rating, digest, write_json


def wilson(hits,n):
    if not n:return None
    z=1.959963984540054;p=hits/n;d=1+z*z/n
    c=(p+z*z/(2*n))/d;r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [c-r,c+r]


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--run",required=True);p.add_argument("--human",nargs="+",required=True)
    p.add_argument("--judge",required=True);p.add_argument("--out",required=True)
    p.add_argument("--min-human",type=int,default=3)
    p.add_argument("--min-images",type=int,default=100)
    p.add_argument("--min-agreement",type=float,default=.7)
    p.add_argument("--max-position-disagreement",type=float,default=.1)
    a=p.parse_args();root=Path(a.run)
    load=lambda f:json.loads(Path(f).read_text())
    packet=load(root/"public/packet.json");validate_packet(packet)
    mapping=load(root/"private_mapping.json");manifest=load(root/"manifest.json")
    if digest(mapping)!=manifest["mapping_sha256"] or packet["packet_sha256"]!=manifest["packet_sha256"]:raise ValueError("Mismatched calibration files")
    if manifest["config"]["split"] not in {"calibration","dev"}:raise ValueError("Calibration needs a separate dev/calibration split")
    if a.min_human<3 or a.min_images<2:raise ValueError("Need at least 3 human raters and 2 images")
    tasks={x["task_id"] for x in packet["tasks"]};human=defaultdict(dict)
    for f in a.human:
        value=load(f);rows=value["ratings"] if isinstance(value,dict) else value
        for row in rows:
            validate_rating(row)
            if row["task_id"] not in tasks or row["packet_sha256"]!=packet["packet_sha256"]:raise ValueError("Human packet mismatch")
            if row["rater_id"] in human[row["task_id"]]:raise ValueError("Duplicate human rating")
            human[row["task_id"]][row["rater_id"]]=row["winner"]
    journal=read_jsonl(a.judge);judges={};identities=set()
    for row in journal:
        if row["task_id"] not in tasks or row["packet_sha256"]!=packet["packet_sha256"]:raise ValueError("Judge packet mismatch")
        if row["task_id"] in judges:raise ValueError("Duplicate judge row")
        identities.add((row.get("model"),row["rater_id"]))
        judges[row["task_id"]]=row["winner"] if row.get("status")=="ok" else None
    if len(identities)!=1:raise ValueError("One judge identity per calibration record")
    units=defaultdict(list)
    for key in mapping:units[key["unit"]].append(key)
    comparisons=[];disagree=0
    for keys in units.values():
        if len(keys)!=2 or {k["swapped"] for k in keys}!={True,False}:raise ValueError("Incomplete mirror mapping")
        normalize=lambda label,k:None if label in {None,"unjudgeable"} else "tie" if label=="tie" else "left" if (label=="A")!=k["swapped"] else "right"
        raters=set(human[keys[0]["task_id"]])&set(human[keys[1]["task_id"]])
        votes=[]
        for rid in raters:
            v=[normalize(human[k["task_id"]][rid],k) for k in keys]
            if v[0] is not None and v[0]==v[1]:votes.append(v[0])
        gold=None
        if len(votes)>=a.min_human:
            for label in ("left","right","tie"):
                if votes.count(label)>len(votes)/2:gold=label
        pred=[normalize(judges.get(k["task_id"]),k) for k in keys]
        if None not in pred and pred[0]!=pred[1]:disagree+=1
        consistent=pred[0] is not None and pred[0]==pred[1]
        comparisons.append(dict(image_id=keys[0]["image_id"],gold=gold,prediction=pred[0] if consistent else None,
                                agreement=None if gold is None or not consistent else int(gold==pred[0])))
    images=defaultdict(list)
    for r in comparisons:images[r["image_id"]].append(r["agreement"])
    # Strict all-units-correct image endpoint avoids treating candidates as independent trials.
    hits=sum(all(x==1 for x in v) for v in images.values());n=len(images)
    bounds=wilson(hits,n);rate=disagree/len(units)
    record=dict(schema="hcj.calibration.v1",packet_sha256=packet["packet_sha256"],judge=list(identities)[0],
                n_images=n,n_units=len(units),image_all_units_correct=hits/n if n else None,
                wilson95_image_all_units_correct=bounds,position_disagreement=rate,
                criteria=dict(min_images=a.min_images,min_agreement_lower_bound=a.min_agreement,max_position_disagreement=a.max_position_disagreement),
                passed=bool(n>=a.min_images and bounds and bounds[0]>=a.min_agreement and rate<=a.max_position_disagreement),
                comparisons=comparisons,scope="Strict image-level all-units agreement; thresholds are project policy, not paper standards")
    record["calibration_id"]=digest(record);write_json(a.out,record)
    print(json.dumps({k:record[k] for k in ("calibration_id","passed","n_images","position_disagreement")},indent=2))


if __name__=="__main__":main()
