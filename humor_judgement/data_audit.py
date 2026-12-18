"""Exact-byte split audit. No claim about near duplicates or pretraining exposure."""
import hashlib
from collections import defaultdict
from pathlib import Path
from .core import digest


def audit_splits(rows):
    if not rows:
        raise ValueError("An image inventory is required")
    images = {}
    for row in rows:
        for field in ("dataset", "split", "image_id", "image_path"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError("Missing/nontext inventory field: " + field)
        if row["split"] not in {"train", "dev", "calibration", "test"}:
            raise ValueError("Use canonical split names: train/dev/calibration/test")
        path = Path(row["image_path"])
        if not path.is_file():
            raise ValueError("Missing inventory image: " + str(path))
        key = tuple(row[k] for k in ("dataset", "split", "image_id"))
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        if key in images and images[key] != sha:
            raise ValueError("Same inventory identity refers to different bytes")
        images[key] = sha
    inventory = [dict(zip(("dataset", "split", "image_id"), key), sha256=sha)
                 for key, sha in sorted(images.items())]
    hashes, identities = defaultdict(list), defaultdict(list)
    for item in inventory:
        hashes[item["sha256"]].append(item)
        identities[item["dataset"], item["image_id"]].append(item)
    cross_split = [items for items in hashes.values() if len({r["split"] for r in items}) > 1]
    reused_id = [items for items in identities.values() if len({r["split"] for r in items}) > 1]
    aliases = [items for items in hashes.values() if len(items) > 1 and len({r["split"] for r in items}) == 1]
    report = {"schema": "hcj.split_audit.v1", "inventory": inventory,
              "input_rows": len(rows), "unique_inventory_images": len(inventory),
              "exact_cross_split_groups": cross_split, "reused_identity_groups": reused_id,
              "within_split_alias_groups": aliases,
              "exact_overlap_status": "blocked" if cross_split or reused_id else "passed",
              "near_duplicate_status": "NOT_CHECKED",
              "limits": ["Checks only supplied inventory; omitted training data remains unknown",
                         "Re-encoding/crops and related cartoon series require separate near-duplicate/cluster review",
                         "Cannot establish absence of exposure in pretrained or external models"]}
    report["audit_sha256"] = digest(report)
    return report


def validate_split_audit(report, image_hashes, dataset, split):
    unsigned = {k: v for k, v in report.items() if k != "audit_sha256"}
    if report.get("schema") != "hcj.split_audit.v1" or report.get("audit_sha256") != digest(unsigned):
        raise ValueError("Split audit integrity check failed")
    if report.get("exact_overlap_status") != "passed" or report.get("exact_cross_split_groups") or report.get("reused_identity_groups"):
        raise ValueError("Split audit contains overlap; resolve before evaluation")
    expected = {r["image_id"]: r["sha256"] for r in report["inventory"]
                if r["dataset"] == dataset and r["split"] == split}
    if expected != image_hashes:
        raise ValueError("Evaluation images/bytes differ from audited inventory")
    forbidden = {r["sha256"] for r in report["inventory"] if r["split"] != split}
    if forbidden.intersection(image_hashes.values()):
        raise ValueError("Exact image leakage across splits")
    return {"audit_sha256": report["audit_sha256"], "exact_overlap_status": "passed",
            "non_test_inventory_count": sum(r["split"] != "test" for r in report["inventory"]),
            "near_duplicate_status": "NOT_CHECKED",
            "scope": "Supplied inventory only; not evidence that inventory is exhaustive"}
