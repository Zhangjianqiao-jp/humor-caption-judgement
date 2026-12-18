"""Image-cluster inference; mirror views are never independent observations."""
import itertools
import math
import random
from collections import defaultdict
from statistics import mean
from .core import digest, validate_packet, validate_rating


def passk(n, c, k):
    if not all(type(v) is int for v in (n, c, k)) or not 0 <= c <= n or not 1 <= k <= n:
        raise ValueError("Require 0<=c<=n and 1<=k<=n")
    return 1.0 if n - c < k else 1 - math.comb(n - c, k) / math.comb(n, k)


def quantile(values, p):
    values = sorted(values)
    pos = (len(values) - 1) * p
    low = int(pos)
    high = min(low + 1, len(values) - 1)
    return values[low] * (1 - pos + low) + values[high] * (pos - low)


def interval(values, seed=20261218, repeats=10000):
    if len(values) < 2:
        return None
    rng = random.Random(seed)
    draws = [mean(rng.choices(values, k=len(values))) for _ in range(repeats)]
    return [quantile(draws, .025), quantile(draws, .975)]


def signflip(values, seed=20261218, repeats=10000):
    centered = [x - .5 for x in values]
    if len(values) < 2:
        return None
    observed = abs(mean(centered))
    if len(values) <= 16:
        draws = itertools.product((-1, 1), repeat=len(values))
        hits = sum(abs(mean(x * s for x, s in zip(centered, signs))) >= observed - 1e-12 for signs in draws)
        return hits / (2 ** len(values))
    rng = random.Random(seed)
    hits = sum(abs(mean(x * rng.choice((-1, 1)) for x in centered)) >= observed - 1e-12 for _ in range(repeats))
    return (hits + 1) / (repeats + 1)


def holm(ps):
    ordered = sorted((p, i) for i, p in enumerate(ps) if p is not None)
    result, bound = [None] * len(ps), 0
    for j, (p, i) in enumerate(ordered):
        bound = max(bound, min(1., (len(ordered) - j) * p))
        result[i] = bound
    return result


def automatic(task):
    """Predeclared format policy for single-caption tasks only."""
    if len(task["A"]) != 1 or len(task["B"]) != 1:
        return None
    a, b = task["A"][0], task["B"][0]
    if not a["valid"] or not b["valid"]:
        return "tie" if a["valid"] == b["valid"] else ("A" if a["valid"] else "B")
    if a["text"].strip() == b["text"].strip():
        return "tie"
    return None


def analyze(packet, mapping, manifest, ratings, repeats=10000):
    validate_packet(packet)
    if packet["packet_sha256"] != manifest["packet_sha256"] or digest(mapping) != manifest["mapping_sha256"]:
        raise ValueError("Manifest, mapping or packet do not match")
    if repeats < 100:
        raise ValueError("At least 100 bootstrap draws required")
    tasks = {x["task_id"]: x for x in packet["tasks"]}
    keys = {x["task_id"]: x for x in mapping}
    if set(tasks) != set(keys):
        raise ValueError("Mapping task coverage differs")
    cfg = manifest["config"]
    panel = cfg.get("fixed_panel")
    if panel is not None and (not panel or len(set(panel)) != len(panel) or
                              any(not isinstance(x, str) or not x.strip() for x in panel)):
        raise ValueError("fixed_panel must contain distinct nonempty rater IDs")
    by_task, seen, raters = defaultdict(dict), set(), set()
    for row in ratings:
        validate_rating(row)
        tid, rid = row.get("task_id"), row["rater_id"]
        if panel is not None and rid not in panel:
            raise ValueError("Rater outside the fixed panel")
        if tid not in tasks or row.get("packet_sha256") != packet["packet_sha256"]:
            raise ValueError("Unknown task or different packet hash")
        if (tid, rid) in seen:
            raise ValueError("Duplicate task/rater; merge edits before analysis")
        seen.add((tid, rid))
        raters.add(rid)
        by_task[tid][rid] = row
    units = defaultdict(list)
    for item in mapping:
        units[item["unit"]].append(item)
    scores, inconsistencies, automatic_count = [], 0, 0
    rater_diagnostics = {rid: {"expected_units": 0, "missing_or_unjudgeable_units": 0,
                             "mirror_disagreement_units": 0, "usable_units": 0}
                         for rid in (panel if panel is not None else raters)}
    for items in units.values():
        if len(items) != 2 or {i["swapped"] for i in items} != {False, True}:
            raise ValueError("Incomplete or malformed mirrors")
        folded = []
        # Exact copies and invalid output policy are observed without asking a judge.
        autos = [automatic(tasks[i["task_id"]]) for i in items]
        if all(x is not None for x in autos):
            automatic_count += 1
            first, winner = items[0], autos[0]
            score = .5 if winner == "tie" else float((winner == "B") == first["swapped"])
            complete = True
        else:
            for rid in (panel if panel is not None else raters):
                diagnostic = rater_diagnostics[rid]
                diagnostic["expected_units"] += 1
                rows = [by_task[i["task_id"]].get(rid) for i in items]
                if any(row is None for row in rows):
                    diagnostic["missing_or_unjudgeable_units"] += 1
                    continue
                normalized = []
                for key, row in zip(items, rows):
                    winner = row["winner"]
                    normalized.append(None if winner == "unjudgeable" else .5 if winner == "tie"
                                      else float((winner == "B") == key["swapped"]))
                if None in normalized:
                    diagnostic["missing_or_unjudgeable_units"] += 1
                    continue
                if normalized[0] != normalized[1]:
                    inconsistencies += 1
                    diagnostic["mirror_disagreement_units"] += 1
                    if panel is None:
                        continue
                folded.append(mean(normalized))
                diagnostic["usable_units"] += 1
            complete = len(folded) == len(panel) if panel is not None else len(folded) >= cfg["min_raters"]
            if cfg["protocol"] == "homer_passk":
                # A tie is not a strict win; tied majority becomes failure, not c=0.5.
                score = float(mean(folded) > .5) if complete else None
            else:
                score = mean(folded) if complete else None
        if cfg["protocol"] == "homer_passk" and complete:
            score = float(score > .5)
        scores.append({**{k: items[0][k] for k in ("unit", "image_id", "trial", "left", "right", "candidate_seed")},
                       "score": score if complete else None, "complete": complete,
                       "consistent_raters": len(folded) if panel is None else None,
                       "usable_raters": len(folded)})
    results, image_endpoints = [], {}
    for left, right in cfg["comparisons"]:
        subset = [r for r in scores if (r["left"], r["right"]) == (left, right)]
        endpoints = cfg["ks"] if cfg["protocol"] == "homer_passk" else [None]
        for k in endpoints:
            image_rows = defaultdict(list)
            if k is None:
                for r in subset:
                    image_rows[r["image_id"]].append((r["score"], 0. if r["score"] is None else r["score"],
                                                     1. if r["score"] is None else r["score"]))
            else:
                candidate_sets = defaultdict(list)
                for r in subset:
                    candidate_sets[r["image_id"], r["trial"]].append(r["score"])
                for (image_id, trial), values in candidate_sets.items():
                    if len(values) != cfg["n"]:
                        raise ValueError("Wrong pass@k candidate count")
                    known = sum(v for v in values if v is not None)
                    unknown = values.count(None)
                    lo, hi = passk(len(values), int(known), k), passk(len(values), int(known) + unknown, k)
                    image_rows[image_id].append((lo if not unknown else None, lo, hi))
            means, lows, highs = [], [], []
            for values in image_rows.values():
                means.append(mean(v[0] for v in values) if all(v[0] is not None for v in values) else None)
                lows.append(mean(v[1] for v in values))
                highs.append(mean(v[2] for v in values))
            complete = all(v is not None for v in means)
            observed = [v for v in means if v is not None]
            endpoint = "pass@" + str(k) if k else cfg["protocol"] + "_left_preference"
            image_endpoints[left, right, endpoint] = dict(zip(image_rows, means))
            results.append({"left": left, "right": right, "endpoint": endpoint,
                            "n_images": len(image_rows), "complete_images": len(observed),
                            "estimate": mean(observed) if complete else None,
                            "conditional_complete_image_mean": mean(observed) if observed else None,
                            "missing_outcome_bounds": [mean(lows), mean(highs)],
                            "ci95_image_bootstrap": interval(observed, cfg["seed"], repeats) if complete else None,
                            "p_two_sided_vs_half": signflip(observed, cfg["seed"], repeats) if complete and k is None else None,
                            "status": "complete" if complete else "incomplete"})
    adjusted = holm([r["p_two_sided_vs_half"] for r in results])
    for r, p in zip(results, adjusted):
        r["p_holm"] = p
    differences = []
    if cfg["protocol"] == "homer_passk":
        for first, second in itertools.combinations(image_endpoints, 2):
            if first[1:] != second[1:] or first[0] == second[0]:
                continue
            a, b = image_endpoints[first], image_endpoints[second]
            complete = set(a) == set(b) and all(a[i] is not None and b[i] is not None for i in a)
            values = [a[i] - b[i] for i in a] if complete else []
            differences.append({"left": first[0], "right": second[0], "reference": first[1],
                                "endpoint": first[2] + "_paired_delta", "n_images": len(a),
                                "estimate": mean(values) if values else None,
                                "ci95_image_bootstrap": interval(values, cfg["seed"], repeats) if values else None,
                                "p_two_sided_vs_zero": signflip([v+.5 for v in values], cfg["seed"], repeats) if values else None})
        for row, p in zip(differences, holm([r["p_two_sided_vs_zero"] for r in differences])):
            row["p_holm"] = p
    # Optional scores are descriptive, include explicit counts; never used to impute pairwise decisions.
    score_images = defaultdict(lambda: defaultdict(list))
    for row in ratings:
        key = keys[row["task_id"]]
        for side in ("A", "B"):
            method = key["left"] if (side == "A") != key["swapped"] else key["right"]
            for dimension, value in row.get("scores", {}).get(side, {}).items():
                score_images[method, dimension][key["image_id"]].append(value)
    descriptive = [{"system": method, "dimension": dimension, "n_images": len(images),
                    "n_scores": sum(map(len, images.values())),
                    "image_mean": mean(mean(v) for v in images.values()),
                    "scope": "optional descriptive scores; panel/mirror correlation not modeled"}
                   for (method, dimension), images in score_images.items()]
    return {"schema": "hcj.report.v1", "packet_sha256": packet["packet_sha256"],
            "manifest_sha256": digest(manifest), "ratings_sha256": digest(ratings),
            "data_integrity": manifest.get("data_integrity", {"exact_overlap_status": "NOT_PROVIDED", "near_duplicate_status": "NOT_CHECKED"}),
            "panel_policy": "fixed_panel_mirror_average" if panel is not None else "exploratory_consistency_filter",
            "rater_diagnostics": rater_diagnostics,
            "diagnostics_policy": "Descriptive only; never remove raters based on test-set disagreement. Automatic format/copy units excluded.",
            "stratum": {k: cfg[k] for k in ("dataset", "split", "language", "culture", "protocol")},
            "results": results, "n_raters": len(raters), "n_rating_rows": len(ratings),
            "inconsistent_rater_mirror_pairs": inconsistencies, "automatic_units": automatic_count,
            "n_units": len(scores), "complete_units": sum(x["complete"] for x in scores),
            "units": scores, "inference": "CI conditions on this panel; image-cluster resampling, not new-rater generalization",
            "paired_passk_differences": differences, "descriptive_scores": descriptive,
            "canonical_reproduction": False, "config": cfg}
