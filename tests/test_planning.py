import math
import unittest
from humor_judgement.planning import plan


class PlanningTests(unittest.TestCase):
    def setUp(self):
        self.cfg = dict(protocol="pairwise", dataset="fixture", split="test", language="en",
            culture="fixture", systems=["proposed", "baseline"], comparisons=[["proposed", "baseline"]],
            n=5, trials=1, seed=42, min_raters=3, fixed_panel=["a", "b", "c"],
            provenance={"proposed": {"revision": "fixture"}, "baseline": {"revision": "fixture"}})
        self.spec = dict(alpha=.05, minimum_advantage=.05, min_images=2)

    def test_power_bound_and_workload(self):
        result = plan(self.cfg, self.spec, .65, .8)
        n = result["independent_images"]
        threshold = .65 - math.sqrt(math.log(5)/(2*n))
        self.assertGreater(threshold, result["required_observed_preference_strictly_above"])
        self.assertEqual(result["maximum_rating_decisions"], n*5*2*3)

    def test_smaller_effect_needs_more_images(self):
        self.assertGreater(plan(self.cfg,self.spec,.6)["independent_images"],
                           plan(self.cfg,self.spec,.7)["independent_images"])

    def test_invalid_assumptions_rejected(self):
        for x in (.5,.55,float("nan"),float("inf"),True):
            with self.assertRaises(ValueError):
                plan(self.cfg,self.spec,x)
