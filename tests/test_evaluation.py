import copy
import itertools
import json
import tempfile
import unittest
from pathlib import Path
from humor_judgement.core import prepare, digest, validate_packet, validate_rating
from humor_judgement.analysis import passk, analyze, holm, interval


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.cfg=dict(protocol="pairwise",dataset="fixture",split="test",language="en",culture="fixture",
                      systems=["proposed","text"],comparisons=[["proposed","text"]],n=2,trials=1,seed=42,min_raters=1,
                      provenance={"proposed":{"revision":"fixture-1"},"text":{"revision":"fixture-1"}})
        self.rows=[]
        for image_id in ("i1","i2"):
            path=self.root/(image_id+".png");path.write_bytes(image_id.encode())
            for system in self.cfg["systems"]:
                for seed in (1,2):
                    self.rows.append(dict(image_id=image_id,system_id=system,trial=0,seed=seed,caption=system+str(seed),valid=True,
                                          image_path=str(path),**{k:self.cfg[k] for k in ("dataset","split","language","culture")}))

    def build(self):
        out=self.root/"run";m=prepare(self.rows,self.cfg,out)
        return json.loads((out/"public/packet.json").read_text()),json.loads((out/"private_mapping.json").read_text()),m

    def ratings(self,packet,mapping,left_win=True):
        return [dict(task_id=k["task_id"],rater_id="r1",packet_sha256=packet["packet_sha256"],
                     winner=("B" if k["swapped"] else "A") if left_win else ("A" if k["swapped"] else "B")) for k in mapping]

    def test_passk_matches_all_subsets(self):
        for n in range(1,9):
            for c in range(n+1):
                for k in range(1,n+1):
                    labels=[1]*c+[0]*(n-c)
                    combinations=list(itertools.combinations(labels,k))
                    exact=sum(any(x) for x in combinations)/len(combinations)
                    self.assertAlmostEqual(passk(n,c,k),exact)

    def test_mirrors_not_independent(self):
        p,k,m=self.build();r=analyze(p,k,m,self.ratings(p,k),100)
        self.assertEqual(r["n_units"],4);self.assertEqual(r["results"][0]["n_images"],2)
        self.assertEqual(r["results"][0]["estimate"],1)

    def test_missing_does_not_become_win(self):
        p,k,m=self.build();r=analyze(p,k,m,[],100)
        self.assertIsNone(r["results"][0]["estimate"])
        self.assertEqual(r["results"][0]["missing_outcome_bounds"],[0,1])

    def test_position_bias_is_unresolved(self):
        p,k,m=self.build();rows=self.ratings(p,k)
        for row in rows:row["winner"]="A"
        r=analyze(p,k,m,rows,100)
        self.assertEqual(r["inconsistent_rater_mirror_pairs"],4)
        self.assertIsNone(r["results"][0]["estimate"])

    def test_ties(self):
        p,k,m=self.build();rows=self.ratings(p,k)
        for row in rows:row["winner"]="tie"
        self.assertEqual(analyze(p,k,m,rows,100)["results"][0]["estimate"],.5)

    def test_duplicate_ratings_rejected(self):
        p,k,m=self.build();rows=self.ratings(p,k)
        with self.assertRaises(ValueError):analyze(p,k,m,rows+[rows[0]],100)

    def test_wrong_packet_rejected(self):
        p,k,m=self.build();rows=self.ratings(p,k);rows[0]["packet_sha256"]="wrong"
        with self.assertRaises(ValueError):analyze(p,k,m,rows,100)

    def test_mapping_tamper_rejected(self):
        p,k,m=self.build();k[0]["left"]="tampered"
        with self.assertRaises(ValueError):analyze(p,k,m,[],100)

    def test_packet_tamper_rejected(self):
        p,k,m=self.build();p["tasks"][0]["A"][0]["text"]="changed"
        with self.assertRaises(ValueError):validate_packet(p)

    def test_unequal_seed_budget_rejected(self):
        self.rows.pop()
        with self.assertRaises(ValueError):self.build()

    def test_duplicate_generation_rejected(self):
        self.rows.append(self.rows[0])
        with self.assertRaises(ValueError):self.build()

    def test_train_overlap_rejected(self):
        with self.assertRaises(ValueError):prepare(self.rows,self.cfg,self.root/"run",["i1"])

    def test_same_image_different_ids_rejected(self):
        (self.root/"i2.png").write_bytes((self.root/"i1.png").read_bytes())
        with self.assertRaises(ValueError):self.build()

    def test_stratum_rejected(self):
        self.rows[0]["culture"]="different"
        with self.assertRaises(ValueError):self.build()

    def test_private_mapping_outside_public(self):
        p,k,m=self.build();public=self.root/"run/public"
        self.assertFalse((public/"private_mapping.json").exists())
        for task in p["tasks"]:
            self.assertNotIn("system_id",task)
            self.assertNotIn("left",task)
            self.assertNotIn("swapped",task)

    def test_invalid_generation_counts_as_failure(self):
        for row in self.rows:
            if row["system_id"]=="proposed":row["valid"]=False;row["caption"]=""
        p,k,m=self.build();r=analyze(p,k,m,[],100)
        self.assertEqual(r["results"][0]["estimate"],0)

    def test_identical_captions_automatic_tie(self):
        for row in self.rows:row["caption"]="same"
        p,k,m=self.build();self.assertEqual(analyze(p,k,m,[],100)["results"][0]["estimate"],.5)

    def test_passk_tie_is_not_half_success(self):
        self.cfg.update(protocol="homer_passk",ks=[1,2])
        p,k,m=self.build();rows=self.ratings(p,k)
        for row in rows:row["winner"]="tie"
        self.assertEqual([r["estimate"] for r in analyze(p,k,m,rows,100)["results"]],[0,0])

    def test_passk_fixed_reference(self):
        self.cfg.update(protocol="homer_passk",ks=[1,2])
        p,k,m=self.build()
        for task in p["tasks"]:
            candidates=[c["text"] for side in ("A","B") for c in task[side]]
            self.assertIn("text1",candidates)

    def test_paired_passk_delta_and_scores(self):
        self.cfg.update(protocol="homer_passk",ks=[1,2],systems=["proposed","text","direct"],
                        comparisons=[["proposed","text"],["direct","text"]])
        self.cfg["provenance"]["direct"]={"revision":"fixture-1"}
        self.rows.extend({**r,"system_id":"direct","caption":"direct"+str(r["seed"])} for r in list(self.rows) if r["system_id"]=="proposed")
        p,k,m=self.build();rows=self.ratings(p,k)
        for row,key in zip(rows,k):
            if key["left"]=="direct":row["winner"]="A" if key["swapped"] else "B"
            row["scores"]={"A":{"humor":4},"B":{"humor":2}}
        result=analyze(p,k,m,rows,100)
        self.assertEqual([r["estimate"] for r in result["paired_passk_differences"]],[1,1])
        self.assertTrue(result["descriptive_scores"])

    def test_partial_passk_bounds(self):
        self.cfg.update(protocol="homer_passk",ks=[1,2])
        p,k,m=self.build();rows=self.ratings(p,k)
        # One missing mirror makes that candidate unresolved, without dropping the image.
        rows.pop()
        report=analyze(p,k,m,rows,100)
        self.assertIsNone(report["results"][0]["estimate"])
        self.assertLess(report["results"][0]["missing_outcome_bounds"][0],1)
        self.assertEqual(report["results"][0]["missing_outcome_bounds"][1],1)

    def test_both_invalid_still_in_denominator(self):
        for row in self.rows:row["valid"]=False;row["caption"]=""
        p,k,m=self.build();report=analyze(p,k,m,[],100)
        self.assertEqual(report["results"][0]["estimate"],.5)
        self.assertEqual(report["results"][0]["n_images"],2)

    def test_template_placeholders_rejected(self):
        self.cfg["provenance"]["proposed"]["revision"]="FILL_ME"
        with self.assertRaises(ValueError):self.build()

    def test_group_budget_preserved(self):
        self.cfg["protocol"]="group_overall"
        p,k,m=self.build()
        self.assertEqual(len(p["tasks"]),4)
        self.assertTrue(all(len(t["A"])==len(t["B"])==2 for t in p["tasks"]))
        self.assertEqual(analyze(p,k,m,self.ratings(p,k),100)["results"][0]["estimate"],1)

    def test_holm(self):self.assertEqual(holm([.01,.03,.04,None]),[.03,.06,.06,None])
    def test_single_image_no_ci(self):self.assertIsNone(interval([1]))
    def test_scores_reject_bool(self):
        with self.assertRaises(ValueError):validate_rating(dict(rater_id="r",winner="A",scores={"A":{"humor":True}}))
    def test_min_raters(self):
        self.cfg["min_raters"]=3;p,k,m=self.build()
        self.assertIsNone(analyze(p,k,m,self.ratings(p,k),100)["results"][0]["estimate"])
    def test_repeat_preparation_does_not_overwrite(self):
        self.build()
        with self.assertRaises(FileExistsError):self.build()


if __name__=="__main__":unittest.main()
