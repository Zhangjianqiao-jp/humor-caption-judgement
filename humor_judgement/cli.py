import argparse
import json
import shutil
from pathlib import Path
from .core import prepare, read_jsonl, write_json, write_jsonl, prompt_for
from .analysis import analyze
from .confirmatory import register, assess
from .planning import plan
from .data_audit import audit_splits
from .review_bundle import export_review


def main():
    p = argparse.ArgumentParser(description="Humor caption judgement: prepare, rate, analyze")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("prepare")
    b.add_argument("--generations", required=True)
    b.add_argument("--config", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--forbidden-images", help="JSON array of train/dev image IDs")
    b.add_argument("--split-audit", help="Hashed inventory audit covering evaluation images and supplied train/dev/calibration")
    d = sub.add_parser("audit-data")
    d.add_argument("--inventory", required=True, help="JSONL: dataset, split, image_id, image_path")
    d.add_argument("--out", required=True)
    a = sub.add_parser("analyze")
    a.add_argument("--run", required=True)
    a.add_argument("--ratings", nargs="+", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--bootstrap", type=int, default=10000)
    w = sub.add_parser("workbench")
    w.add_argument("--run", required=True)
    w.add_argument("--web-source", default="web")
    q = sub.add_parser("prompts")
    q.add_argument("--packet", required=True)
    q.add_argument("--out", required=True)
    for command in ("register", "confirm"):
        c = sub.add_parser(command)
        c.add_argument("--run", required=True)
        c.add_argument("--out", required=True)
        if command == "register":
            c.add_argument("--spec", required=True)
        else:
            c.add_argument("--registration", required=True)
            c.add_argument("--report", required=True)
    planner = sub.add_parser("plan")
    planner.add_argument("--config", required=True)
    planner.add_argument("--spec", required=True)
    planner.add_argument("--expected-preference", type=float, required=True)
    planner.add_argument("--power", type=float, default=.8)
    planner.add_argument("--out", required=True)
    portable = sub.add_parser("export-review")
    portable.add_argument("--public", required=True)
    portable.add_argument("--out", required=True)
    portable.add_argument("--web-source", default="web")
    portable.add_argument("--max-mib", type=int, default=64)
    args = p.parse_args()
    load = lambda path: json.loads(Path(path).read_text(encoding="utf-8"))
    if args.cmd == "export-review":
        print(json.dumps(export_review(args.public, args.web_source, args.out, args.max_mib*1024*1024), indent=2))
    elif args.cmd == "audit-data":
        result = audit_splits(read_jsonl(args.inventory))
        write_json(args.out, result)
        Path(args.out).chmod(0o600)
        print("Exact overlap:", result["exact_overlap_status"], "; near duplicates: NOT_CHECKED")
        if result["exact_overlap_status"] == "blocked":
            raise SystemExit(2)
    elif args.cmd == "plan":
        write_json(args.out, plan(load(args.config), load(args.spec), args.expected_preference, args.power))
        print("Planning assumptions saved:", args.out)
    elif args.cmd in ("register", "confirm"):
        manifest = load(Path(args.run) / "manifest.json")
        result = register(manifest, load(args.spec)) if args.cmd == "register" else assess(
            load(args.report), manifest, load(args.registration))
        write_json(args.out, result)
        print("Saved:", args.out)
    elif args.cmd == "prepare":
        result = prepare(read_jsonl(args.generations), load(args.config), args.out,
                         load(args.forbidden_images) if args.forbidden_images else (),
                         load(args.split_audit) if args.split_audit else None)
        print(json.dumps({k: result[k] for k in ("n_images", "n_tasks", "packet_sha256")}, indent=2))
    elif args.cmd == "analyze":
        root = Path(args.run)
        rows = []
        for file in args.ratings:
            if Path(file).suffix == ".jsonl":
                # Journal failures remain missing in the expected packet denominator.
                rows.extend(r for r in read_jsonl(file) if r.get("status", "ok") == "ok")
            else:
                value = load(file)
                rows.extend(value["ratings"] if isinstance(value, dict) else value)
        report = analyze(load(root / "public/packet.json"), load(root / "private_mapping.json"),
                         load(root / "manifest.json"), rows, args.bootstrap)
        write_json(args.out, report)
        print("Report saved:", args.out)
    elif args.cmd == "workbench":
        # Never copy the private mapping, manifest or generation source into public/.
        target = Path(args.run) / "public"
        if not (target / "packet.json").is_file():
            raise ValueError("Missing prepared packet")
        for name in ("index.html", "app.js", "style.css", "literature.json"):
            shutil.copyfile(Path(args.web_source) / name, target / name)
        print("Serve ONLY this directory:", target)
    elif args.cmd == "prompts":
        packet = load(args.packet)
        write_jsonl(args.out, [{"task_id": t["task_id"], "image": t["image"],
                               "prompt": prompt_for(t)} for t in packet["tasks"]])


if __name__ == "__main__":
    main()
