import unittest
from humor_judgement.core import digest
from humor_judgement.confirmatory import register, assess
import test_evaluation


class FixedPanelTests(unittest.TestCase):
    def setUp(self):
        self.fixture = test_evaluation.EvaluationTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.cfg.update(fixed_panel=["r1", "r2", "r3"], min_raters=3)

    def test_mirror_disagreement_retained(self):
        from humor_judgement.analysis import analyze
        p, k, m = self.fixture.build()
        rows = []
        for rid in self.fixture.cfg["fixed_panel"]:
            batch = self.fixture.ratings(p, k)
            for r in batch:
                r.update(rater_id=rid, winner="A")
            rows.extend(batch)
        report = analyze(p, k, m, rows, 100)
        self.assertEqual(report["results"][0]["estimate"], .5)
        self.assertEqual(report["complete_units"], 4)
        self.assertEqual(report["rater_diagnostics"]["r1"]["mirror_disagreement_units"], 4)
        self.assertEqual(report["rater_diagnostics"]["r1"]["usable_units"], 4)

    def test_missing_fixed_rater_remains_missing(self):
        from humor_judgement.analysis import analyze
        p, k, m = self.fixture.build()
        report = analyze(p, k, m, self.fixture.ratings(p, k), 100)
        self.assertIsNone(report["results"][0]["estimate"])
        self.assertEqual(report["rater_diagnostics"]["r2"]["missing_or_unjudgeable_units"], 4)


class ConfirmatoryTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {"packet_sha256": "packet", "n_images": 1000,
            "data_integrity": {"exact_overlap_status": "passed", "audit_sha256": "fixture", "non_test_inventory_count": 2}, "config": {
            "protocol": "pairwise", "split": "test", "dataset": "heldout",
            "comparisons": [["proposed", "text"]], "n": 1, "trials": 1,
            "fixed_panel": ["a", "b", "c"], "min_raters": 3}}
        self.spec = {"study_id": "study", "alpha": .05, "minimum_advantage": .05,
            "min_images": 1000, "rater_types": dict.fromkeys("abc", "human"),
            "evidence": dict.fromkeys(["independent_image_sampling", "matched_baselines",
                "heldout_and_deduplicated", "independent_blinded_human_panel",
                "frozen_method_and_no_optional_stopping"], "External audit record required")}
        self.report = {"schema": "hcj.report.v1", "manifest_sha256": digest(self.manifest), "packet_sha256": "packet",
            "config": self.manifest["config"], "panel_policy": "fixed_panel_mirror_average",
            "units": [dict(unit=str(i), left="proposed", right="text", image_id=str(i), complete=True, score=.7)
                      for i in range(1000)]}

    def test_support_is_explicitly_conditional(self):
        r = assess(self.report, self.manifest, register(self.manifest, self.spec))
        self.assertEqual(r["status"], "conditional_statistical_support")
        self.assertTrue(r["external_checks_required"])

    def test_missing_and_tiny_advantage_do_not_pass(self):
        reg = register(self.manifest, self.spec)
        self.report["units"][0]["complete"] = False
        self.assertEqual(assess(self.report, self.manifest, reg)["status"], "insufficient_evidence")
        for r in self.report["units"]:
            r.update(complete=True, score=.51)
        self.assertFalse(assess(self.report, self.manifest, reg)["results"][0]["statistical_criterion_met"])

    def test_tampering_rejected(self):
        reg = register(self.manifest, self.spec)
        reg["spec"]["minimum_advantage"] = 0
        with self.assertRaises(ValueError):
            assess(self.report, self.manifest, reg)

    def test_llm_primary_and_nonpairwise_rejected(self):
        self.spec["rater_types"]["a"] = "llm"
        with self.assertRaises(ValueError):
            register(self.manifest, self.spec)
        self.spec["rater_types"]["a"] = "human"
        self.manifest["config"]["protocol"] = "homer_passk"
        with self.assertRaises(ValueError):
            register(self.manifest, self.spec)

    def test_placeholder_registration_rejected(self):
        self.spec["study_id"] = "REPLACE_ME"
        with self.assertRaises(ValueError):
            register(self.manifest, self.spec)

    def test_formal_registration_requires_split_audit(self):
        self.manifest.pop("data_integrity")
        with self.assertRaises(ValueError):
            register(self.manifest, self.spec)

    def test_family_bound_penalizes_more_comparisons(self):
        first = assess(self.report, self.manifest, register(self.manifest, self.spec))
        self.manifest["config"]["comparisons"].append(["proposed", "baseline2"])
        self.report["manifest_sha256"] = digest(self.manifest)
        second = assess(self.report, self.manifest, register(self.manifest, self.spec))
        self.assertLess(second["results"][0]["simultaneous_one_sided_lower_bound"],
                        first["results"][0]["simultaneous_one_sided_lower_bound"])
        self.assertEqual(second["status"], "insufficient_evidence")

    def test_invalid_scores_and_duplicate_units_rejected(self):
        reg = register(self.manifest, self.spec)
        for score in (float("inf"), float("nan"), 1.1, -.1, True):
            self.report["units"][0]["score"] = score
            with self.assertRaises(ValueError):
                assess(self.report, self.manifest, reg)
        self.report["units"][0]["score"] = .7
        self.report["units"].append(dict(self.report["units"][0]))
        with self.assertRaises(ValueError):
            assess(self.report, self.manifest, reg)
