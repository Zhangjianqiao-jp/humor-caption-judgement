"""Conservative, prespecified pairwise superiority analysis.

Hashes bind artifacts, not chronology or the truth of researcher declarations.
"""
import math
from collections import defaultdict
from datetime import datetime, timezone
from statistics import mean
from .core import digest, canonical


def register(manifest, spec):
    if any(token in canonical(spec) for token in ("REPLACE", "FILL_ME")):
        raise ValueError("Replace all registration template placeholders")
    cfg = manifest["config"]
    integrity = manifest.get("data_integrity", {})
    if (integrity.get("exact_overlap_status") != "passed" or not integrity.get("audit_sha256")
            or integrity.get("non_test_inventory_count", 0) < 1):
        raise ValueError("Formal registration requires a bound split audit with test and non-test inventories")
    if cfg["protocol"] != "pairwise" or cfg["split"] != "test":
        raise ValueError("Confirmatory v1 supports held-out test pairwise comparisons only")
    panel = cfg.get("fixed_panel", [])
    if (len(panel) < 3 or any(not isinstance(x, str) or not x.strip() for x in panel)
            or len(set(panel)) != len(panel) or cfg["min_raters"] != len(panel)):
        raise ValueError("Predeclare at least three fixed raters; min_raters must equal panel size")
    if set(spec["rater_types"]) != set(panel) or set(spec["rater_types"].values()) != {"human"}:
        raise ValueError("Primary confirmatory panel must consist of declared human raters")
    if (type(spec["alpha"]) not in (int, float) or type(spec["minimum_advantage"]) not in (int, float)
            or not 0 < spec["alpha"] <= .05 or not 0 <= spec["minimum_advantage"] < .5):
        raise ValueError("Require alpha <= .05 and advantage in [0,.5)")
    if type(spec["min_images"]) is not int or spec["min_images"] < 2:
        raise ValueError("Prespecify independent image count, at least two")
    if cfg["dataset"].lower().startswith("demo"):
        raise ValueError("Demo data cannot support confirmatory inference")
    for key in ("independent_image_sampling", "matched_baselines", "heldout_and_deduplicated",
                "independent_blinded_human_panel", "frozen_method_and_no_optional_stopping"):
        if not isinstance(spec["evidence"].get(key), str) or not spec["evidence"][key].strip():
            raise ValueError("Missing evidence description: " + key)
    if not spec.get("study_id") or not cfg["comparisons"]:
        raise ValueError("Study ID and full comparison family required")
    record = {"schema": "hcj.registration.v1", "manifest_sha256": digest(manifest),
              "packet_sha256": manifest["packet_sha256"], "spec": spec,
              "created_utc": datetime.now(timezone.utc).isoformat(),
              "chronology": "UNVERIFIED: archive this hash independently before any test ratings or results"}
    record["registration_sha256"] = digest(record)
    return record


def assess(report, manifest, registration):
    if report.get("schema") != "hcj.report.v1" or not isinstance(report.get("units"), list):
        raise ValueError("Expected an HCJ analysis report")
    unit_ids = set()
    for unit in report["units"]:
        score = unit.get("score")
        if (not isinstance(unit.get("unit"), str) or not unit["unit"] or unit["unit"] in unit_ids
                or type(unit.get("complete")) is not bool
                or (score is not None and (type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 1))
                or (unit["complete"] and score is None)):
            raise ValueError("Malformed, duplicated or out-of-range analysis unit")
        if "images" in manifest and unit["image_id"] not in manifest["images"]:
            raise ValueError("Analysis contains an image outside the manifest")
        unit_ids.add(unit["unit"])
    unsigned = {k: v for k, v in registration.items() if k != "registration_sha256"}
    if registration.get("registration_sha256") != digest(unsigned):
        raise ValueError("Registration hash mismatch")
    # Revalidate declarations and protocol, including a complete comparison family.
    register(manifest, registration["spec"])
    if registration["manifest_sha256"] != digest(manifest) or report.get("manifest_sha256") != digest(manifest):
        raise ValueError("Report/registration/manifest mismatch")
    if report["packet_sha256"] != registration["packet_sha256"]:
        raise ValueError("Packet mismatch")
    if report.get("panel_policy") != "fixed_panel_mirror_average" or report["config"] != manifest["config"]:
        raise ValueError("Report must use the registered fixed-panel analysis")
    spec, cfg = registration["spec"], manifest["config"]
    family = [tuple(x) for x in cfg["comparisons"]]
    results = []
    for left, right in family:
        images = defaultdict(list)
        for unit in report["units"]:
            if (unit["left"], unit["right"]) == (left, right):
                images[unit["image_id"]].append(unit)
        expected = cfg["n"] * cfg["trials"]
        complete = len(images) == manifest["n_images"] and all(
            len(rows) == expected and all(r["complete"] and r["score"] is not None for r in rows)
            for rows in images.values())
        n = len(images)
        estimate = mean(mean(r["score"] for r in rows) for rows in images.values()) if complete else None
        # One-sided Hoeffding bound, Bonferroni over ALL preregistered comparisons.
        # Independent image-level bounded outcomes, conditional on this fixed panel.
        radius = math.sqrt(math.log(len(family) / spec["alpha"]) / (2 * n)) if n else None
        lower = max(0., estimate - radius) if estimate is not None else None
        passed = complete and n >= spec["min_images"] and lower > .5 + spec["minimum_advantage"]
        results.append({"left": left, "right": right, "n_images": n, "complete": complete,
                        "estimate": estimate, "simultaneous_one_sided_lower_bound": lower,
                        "required_preference": .5 + spec["minimum_advantage"],
                        "statistical_criterion_met": passed})
    return {"schema": "hcj.confirmatory.v1", "registration_sha256": registration["registration_sha256"],
            "data_integrity": manifest["data_integrity"],
            "report_sha256": digest(report), "family_alpha": spec["alpha"], "results": results,
            "status": "conditional_statistical_support" if all(r["statistical_criterion_met"] for r in results)
                      else "insufficient_evidence",
            "method": "One-sided Hoeffding + Bonferroni; independent image units; fixed panel",
            "external_checks_required": ["Verify preregistration timestamp predates test inspection",
                "Audit inventory completeness and near duplicates; exact-byte checks do not establish absence of pretraining exposure",
                "Audit dataset separation, baseline reruns and budget/model parity against evidence",
                "Verify independent qualified humans, blinding, image sampling and no optional stopping"],
            "scope": "Conditional on declared design and fixed panel: preference on this sampling population. "
                     "Does not establish universal humor quality, any particular causal mechanism, or superiority to historical paper scores."}
