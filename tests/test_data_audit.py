import copy
import hashlib
import tempfile
import unittest
from pathlib import Path
from humor_judgement.data_audit import audit_splits, validate_split_audit
from humor_judgement.core import prepare
import test_evaluation


class DataAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.rows = []
        for split in ("train", "dev", "calibration", "test"):
            path = self.root / (split + ".png")
            path.write_bytes(split.encode())
            self.rows.append(dict(dataset="fixture", split=split, image_id=split, image_path=str(path)))

    def test_renamed_file_leakage_detected_across_datasets(self):
        self.rows[-1]["image_path"] = self.rows[0]["image_path"]
        self.rows[-1]["dataset"] = "renamed-dataset"
        r = audit_splits(self.rows)
        self.assertEqual(r["exact_overlap_status"], "blocked")
        self.assertEqual(len(r["exact_cross_split_groups"]), 1)

    def test_ids_reused_with_changed_bytes_blocked(self):
        self.rows[-1]["image_id"] = "train"
        self.assertEqual(audit_splits(self.rows)["exact_overlap_status"], "blocked")

    def test_valid_audit_keeps_near_duplicates_unknown(self):
        r = audit_splits(self.rows)
        h = {"test": hashlib.sha256(b"test").hexdigest()}
        integrity = validate_split_audit(r, h, "fixture", "test")
        self.assertEqual(integrity["near_duplicate_status"], "NOT_CHECKED")
        self.assertEqual(integrity["non_test_inventory_count"], 3)

    def test_tamper_and_coverage_mismatch_rejected(self):
        r = audit_splits(self.rows)
        with self.assertRaises(ValueError):
            validate_split_audit(r, {"test": "changed"}, "fixture", "test")
        r["inventory"][0]["sha256"] = "tampered"
        with self.assertRaises(ValueError):
            validate_split_audit(r, {}, "fixture", "test")

    def test_repeated_generation_rows_do_not_inflate_inventory(self):
        self.assertEqual(audit_splits(self.rows * 3)["unique_inventory_images"], 4)

    def test_prepare_binds_inventory_before_creating_output(self):
        fixture = test_evaluation.EvaluationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        inventory = [dict(dataset="fixture", split="test", image_id=r["image_id"], image_path=r["image_path"])
                     for r in fixture.rows]
        inventory.append(self.rows[0])
        audit = audit_splits(inventory)
        manifest = prepare(fixture.rows, fixture.cfg, self.root/"valid-run", split_audit=audit)
        self.assertEqual(manifest["data_integrity"]["audit_sha256"], audit["audit_sha256"])
        bad = copy.deepcopy(fixture.rows)
        Path(bad[0]["image_path"]).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            prepare(bad, fixture.cfg, self.root/"bad-run", split_audit=audit)
        self.assertFalse((self.root/"bad-run").exists())
