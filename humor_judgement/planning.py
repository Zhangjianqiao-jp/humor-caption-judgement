"""Conservative planning for method-independent fixed-panel pairwise studies."""
import math
from .core import validate_config


def plan(cfg, spec, expected_preference, power=.8):
    validate_config(cfg)
    if cfg["protocol"] != "pairwise" or not cfg.get("fixed_panel"):
        raise ValueError("Planning requires pairwise comparisons and a fixed panel")
    values = (expected_preference, power, spec["alpha"], spec["minimum_advantage"])
    if any(type(v) not in (int, float) or not math.isfinite(v) for v in values):
        raise ValueError("Planning inputs must be finite numbers")
    alpha, delta = spec["alpha"], spec["minimum_advantage"]
    if not 0 < alpha <= .05 or not 0 <= delta < .5 or not 0 < power < 1:
        raise ValueError("Invalid alpha, advantage or power")
    if not .5 + delta < expected_preference <= 1:
        raise ValueError("Expected preference must exceed the prespecified superiority threshold")
    family = len(cfg["comparisons"])
    # Under E[X] >= expected_preference and independent X in [0,1],
    # failure to cross the superiority bound has probability at most 1-power.
    a = math.sqrt(math.log(family / alpha))
    b = math.sqrt(math.log(1 / (1 - power)))
    margin = expected_preference - (.5 + delta)
    n = math.floor((a + b) ** 2 / (2 * margin ** 2)) + 1
    if type(spec["min_images"]) is not int or spec["min_images"] < 2:
        raise ValueError("min_images must be an integer >=2")
    n = max(n, spec["min_images"])
    units = n * cfg["n"] * cfg["trials"] * family
    return {"schema": "hcj.plan.v1", "independent_images": n,
            "expected_true_preference_assumption": expected_preference,
            "target_power_per_comparison": power, "family_alpha": alpha,
            "superiority_threshold": .5 + delta,
            "required_observed_preference_strictly_above": .5 + delta + math.sqrt(math.log(family/alpha)/(2*n)),
            "comparison_units": units, "mirror_tasks": units * 2,
            "maximum_rating_decisions": units * 2 * len(cfg["fixed_panel"]),
            "assumptions": ["Independent image-level bounded outcomes; fixed panel and no optional stopping",
                "True mean reaches the assumed preference for every comparison being powered",
                "Power is per comparison, not simultaneous success probability for the entire family",
                "Complete ratings; no dropout allowance; decisions count both mirror views",
                "Conservative Hoeffding planning; does not predict the method's performance"],
            "reference": "https://doi.org/10.1080/01621459.1963.10500830"}
