"""Bounded sequential Bedrock Converse runner. No live requests without --execute."""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from humor_judgement.core import read_jsonl, validate_packet, validate_rating, prompt_for, canonical


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--public",required=True,help="Prepared public folder")
    p.add_argument("--model",required=True,help="Actual accessible Bedrock inference profile/model ID")
    p.add_argument("--region",default="ap-southeast-2")
    p.add_argument("--rater-id",default="llm-01")
    p.add_argument("--out",required=True,help="Append-only JSONL journal; supports resume")
    p.add_argument("--max-requests",type=int,default=16)
    p.add_argument("--calibration-id",default="UNVALIDATED")
    p.add_argument("--execute",action="store_true")
    args=p.parse_args()
    if not 1<=args.max_requests<=10000:raise ValueError("max-requests must be 1..10000")
    root=Path(args.public).resolve();packet=json.loads((root/"packet.json").read_text())
    validate_packet(packet)
    old=read_jsonl(args.out) if Path(args.out).exists() else []
    for r in old:
        if (r.get("packet_sha256"),r.get("model"),r.get("region"),r.get("rater_id"),r.get("calibration_id")) != (packet["packet_sha256"],args.model,args.region,args.rater_id,args.calibration_id):
            raise ValueError("Resume journal provenance differs")
    done={r["task_id"] for r in old} # Failed requests do not auto-retry: audit first.
    tasks=[t for t in packet["tasks"] if t["task_id"] not in done][:args.max_requests]
    # Check every selected image BEFORE first billable request.
    for task in tasks:
        path=(root/task["image"]).resolve()
        if root not in path.parents:raise ValueError("Image path escapes public folder")
        data=path.read_bytes()
        if hashlib.sha256(data).hexdigest()!=task["image_sha256"]:raise ValueError("Image SHA mismatch")
        if path.suffix.lower() not in {".png",".jpg",".jpeg",".webp",".gif"} or len(data)>3750000:raise ValueError("Unsupported/oversized image")
    print(canonical({"execute":args.execute,"selected_requests":len(tasks),"model":args.model,"region":args.region,"calibration_id":args.calibration_id}))
    if not args.execute:return
    import boto3
    from botocore.config import Config
    # boto3 standard credential chain: environment/profile/role. Never browser credentials.
    client=boto3.client("bedrock-runtime",region_name=args.region,config=Config(connect_timeout=15,read_timeout=120,retries={"total_max_attempts":1}))
    Path(args.out).parent.mkdir(parents=True,exist_ok=True)
    with open(args.out,"a",encoding="utf-8") as journal:
        for task in tasks:
            prompt=prompt_for(task);path=root/task["image"];fmt={".jpg":"jpeg",".jpeg":"jpeg"}.get(path.suffix.lower(),path.suffix[1:])
            row=dict(task_id=task["task_id"],packet_sha256=packet["packet_sha256"],rater_id=args.rater_id,
                     model=args.model,region=args.region,calibration_id=args.calibration_id,
                     prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),image_sha256=task["image_sha256"],
                     temperature=0,max_tokens=256,timestamp=time.time())
            try:
                response=client.converse(modelId=args.model,messages=[{"role":"user","content":[{"image":{"format":fmt,"source":{"bytes":path.read_bytes()}}},{"text":prompt}]}],inferenceConfig={"temperature":0,"maxTokens":256})
                raw="".join(c.get("text","") for c in response["output"]["message"]["content"])
                result=json.loads(raw)
                candidate={**row,**{k:result[k] for k in ("winner","reason")}}
                validate_rating(candidate)
                if response.get("stopReason")!="end_turn":raise ValueError("Incomplete model output")
                row=candidate;row.update(status="ok",usage=response.get("usage",{}),raw=raw)
            except Exception as exc:
                # No exception message: providers can include credentials/request content in diagnostics.
                row.update(status="failed",error_type=type(exc).__name__)
            journal.write(canonical(row)+"\n");journal.flush()
            print(task["task_id"],row["status"])


if __name__=="__main__":main()
