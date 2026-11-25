# Copyright 2026 MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for taste_test.py (standard library + numpy only; no network, no real data)."""
import random
import types
import unittest

import numpy as np

import taste_test as T


def small_cfg():
    return types.SimpleNamespace(boot=40, sims=2, reps=20, flip_reps=2000, slope_reps=40)


def synthetic(label_coded=False, seed=1):
    """150 users x 8 pairs (4 species x 2 pairs); pair 8 has strength 50 (outside the main set).
    The order label is always 'AB' (as in the experiment's code), the true order is random."""
    rnd = random.Random(seed)
    header = ["user_id", "StimID", "Species", "Category", "AnimalStrength", "GoodAudio",
              "BadAudio", "audio_1", "audio_2", "order", "selection", "correct", "rt"]
    species = [("Zebra finch", "Bird"), ("Gelada", "Mammal"), ("Tungara frog", "Frog"),
               ("Fruitfly", "Insect")]
    rows = []
    for u in range(150):
        for j in range(8):
            sp, cat = species[j // 2]
            good, bad = 2 * j + 1, 2 * j + 2
            strength = "50" if j == 7 else str(70 + j)
            first_good = rnd.random() < 0.5
            a1, a2 = (good, bad) if first_good else (bad, good)
            chose_good = rnd.random() < 0.6
            sel = "F" if (chose_good == first_good) else "J"
            corr_file = 1 if chose_good else 0
            corr_label = 1 if sel == "F" else 0
            rows.append(["u%d" % u, "s%d" % j, sp, cat, strength,
                         "animalSounds_%03d" % good, "animalSounds_%03d" % bad,
                         '["https://x.org/quizzes/havoc/audio/animalSounds_%03d.mp3"]' % a1,
                         '["https://x.org/quizzes/havoc/audio/animalSounds_%03d.mp3"]' % a2,
                         "AB", sel, str(corr_label if label_coded else corr_file), "900"])
    js = "\n".join('{Sound1: "animalSounds_%03d", Sound2: "animalSounds_%03d", Quality: "AB", '
                   'Species: "%s", Category: "%s"},' % (2 * j + 1, 2 * j + 2, species[j // 2][0],
                                                       species[j // 2][1]) for j in range(8))
    return header, rows, T.parse_stimlist(js)


class TestParsing(unittest.TestCase):
    def test_blob_sha(self):
        self.assertEqual(T.git_blob_sha1(b""), "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")

    def test_audio_key(self):
        self.assertEqual(T.audio_key("https://x.org/quizzes/havoc/audio/animalSounds_001.mp3"), 1)
        self.assertEqual(T.audio_key('["https://x/audio/animalSounds_115.mp3"]'), 115)
        self.assertEqual(T.audio_key("animalSounds_002"), 2)
        self.assertIsNone(T.audio_key("NA"))
        self.assertIsNone(T.audio_key("  "))
        self.assertIsNone(T.audio_key(None))

    def test_small_parsers(self):
        self.assertEqual(T.parse_selection("f"), "F")
        self.assertEqual(T.parse_selection('"J"'), "J")
        self.assertIsNone(T.parse_selection("x"))
        self.assertEqual(T.parse_bin("TRUE"), 1)
        self.assertEqual(T.parse_bin("0"), 0)
        self.assertIsNone(T.parse_bin("NA"))
        self.assertIsNone(T.parse_float("NA"))
        self.assertEqual(T.parse_float("70.5"), 70.5)
        self.assertEqual(T.parse_order(' "ab" '), "AB")
        self.assertEqual(T.clean(" NA "), "")
        self.assertEqual(T.resolve(["User_ID", "x"], ["user_id"]), "User_ID")
        self.assertIsNone(T.resolve(["a"], ["b"]))

    def test_stimlist(self):
        js = ('export const bird_list = [\n'
              '{Sound1: "animalSounds_001", Sound2: "animalSounds_002", Quality: "AB", Species: "Zebra finch", Category: "Bird"},\n'
              '{Sound1: "animalSounds_116", Sound2: "animalSounds_118", Quality: "BA", Species: "Fruitfly", Category: "Insect"},\n'
              '{Sound1: "animalSounds_049", Sound2: "animalSounds_050", Quality: "AA", Species: "Zebra finch", Category: "Bird"}]')
        items = T.parse_stimlist(js)
        self.assertEqual(len(items), 3)
        g = T.stimlist_good_map(items)
        self.assertEqual(g[frozenset((1, 2))], 1)
        self.assertEqual(g[frozenset((116, 118))], 118)
        self.assertIsNone(g[frozenset((49, 50))])


class TestCoding(unittest.TestCase):
    def test_rules(self):
        self.assertIs(T.first_is_good_f1(1, 2, 1, 2), True)
        self.assertIs(T.first_is_good_f1(2, 1, 1, 2), False)
        self.assertIsNone(T.first_is_good_f1(3, 1, 1, 2))
        self.assertIs(T.first_is_good_f2(2, 1, {frozenset((1, 2)): 1}), False)
        self.assertEqual(T.code_from_file("F", True), 1)
        self.assertEqual(T.code_from_file("J", True), 0)
        self.assertEqual(T.code_from_file("J", False), 1)
        self.assertEqual(T.code_from_label("F", "AB"), 1)
        self.assertEqual(T.code_from_label("F", "BA"), 0)
        self.assertIsNone(T.code_from_label("F", "AA"))

    def test_verdicts(self):
        n = 2000
        fg = [i % 2 == 0 for i in range(n)]
        sel = ["F" if i % 3 else "J" for i in range(n)]
        cf = [T.code_from_file(s, g) for s, g in zip(sel, fg)]
        cl = [T.code_from_label(s, "AB") for s in sel]
        v = T.coding_verdict(cf, cf, cl, fg)
        self.assertEqual(v["verdict"], "CODING_CONFIRMED")
        self.assertFalse(v["order_flag"])
        self.assertAlmostEqual(v["match_label"], 0.5)
        v2 = T.coding_verdict(cl, cf, cl, fg)
        self.assertEqual(v2["verdict"], "CODING_FROM_UNFLIPPED_LABEL")
        v3 = T.coding_verdict(cf[:10], cf[:10], cl[:10], fg[:10])
        self.assertEqual(v3["verdict"], "CODING_UNVERIFIABLE")
        v4 = T.coding_verdict(cf, cf, cl, [True] * n)
        self.assertTrue(v4["order_flag"])
        mm, k = T.label_mismatch(["AB"] * n, fg)
        self.assertEqual(k, n)
        self.assertAlmostEqual(mm, 0.5)


class TestStats(unittest.TestCase):
    def test_signflip_exact(self):
        r = T.signflip_exact([0.1, 0.1])
        self.assertAlmostEqual(r["p_one"], 0.25)
        self.assertAlmostEqual(r["p_two"], 0.5)
        self.assertTrue(r["exact"])

    def test_signflip_mc(self):
        r = T.signflip_mc(np.full(12, 0.1), 5000, np.random.default_rng(0))
        self.assertLess(r["p_one"], 0.01)

    def test_pigeonhole_constant(self):
        rng = np.random.default_rng(0)
        y = np.ones(50)
        a = np.arange(50) % 10
        b = np.arange(50) % 5
        r = T.pigeonhole(y, a, b, 30, rng)
        self.assertEqual((r["lo"], r["hi"]), (1.0, 1.0))
        r0 = T.pigeonhole(y, a, None, 30, rng)
        self.assertEqual(r0["mean"], 1.0)

    def test_trial_ci(self):
        r = T.trial_ci([0, 1, 0, 1])
        self.assertAlmostEqual(r["mean"], 0.5)
        self.assertAlmostEqual(r["se"], (1.0 / 3.0) ** 0.5 / 2.0)

    def test_species_devs_and_binom(self):
        d = T.species_devs(np.array([0.6, 0.7, 0.4]), np.array([0, 0, 1]), 2)
        self.assertTrue(np.allclose(d, [0.15, -0.1]))
        self.assertAlmostEqual(T.binom_upper_p(4, 4), 1.0 / 16)
        self.assertAlmostEqual(T.binom_upper_p(0, 4), 1.0)

    def test_within_slope(self):
        grp = np.array([0, 0, 0, 1, 1, 1])
        self.assertAlmostEqual(T.within_slope([1, 2, 3, 1, 2, 3], [1, 2, 3, 5, 6, 7], grp), 1.0)
        self.assertIsNone(T.within_slope([1, 1, 1, 2, 2, 2], [1, 2, 3, 5, 6, 7], grp))
        t = T.slope_test(np.array([1., 2, 3, 1, 2, 3]), np.array([1., 2, 3, 5, 6, 7]), grp, 50,
                         np.random.default_rng(1))
        self.assertLessEqual(t["p_one"], 1.0)

    def test_claim_verdict(self):
        self.assertEqual(T.claim_verdict({"lo": 0.49}, {"lo": 0.6}, {"p_one": 0.01}), "FAILS_CALIBRATION")
        self.assertEqual(T.claim_verdict({"lo": 0.51}, {"lo": 0.51}, {"p_one": 0.01}), "SURVIVES_SPECIES_LEVEL")
        self.assertEqual(T.claim_verdict({"lo": 0.51}, {"lo": 0.49}, {"p_one": 0.01}), "SURVIVES_PAIR_LEVEL_ONLY")

    def test_simulate_null(self):
        rng = np.random.default_rng(3)
        y = T.simulate_null(rng, np.arange(100) % 10, np.arange(10) % 3, 10, 0.1, True)
        self.assertEqual(y.size, 100)
        self.assertTrue(set(np.unique(y)).issubset({0.0, 1.0}))


class TestEndToEnd(unittest.TestCase):
    def test_file_coded(self):
        header, rows, items = synthetic(label_coded=False)
        report, res = T.analyse(header, rows, items, small_cfg(), np.random.default_rng(5))
        self.assertEqual(report["missing_required"], [])
        self.assertEqual(report["n_analysis"], 150 * 7)
        self.assertIsNotNone(res)
        self.assertEqual(res["coding"]["verdict"], "CODING_CONFIRMED")
        self.assertEqual(res["coding"]["source"], "GoodAudio/BadAudio")
        self.assertAlmostEqual(res["coding"]["goodbad_vs_stimlist_agreement"], 1.0)
        self.assertEqual(res["n_pairs"], 7)
        self.assertEqual(res["n_species"], 4)
        self.assertTrue(res["headline"].startswith("CODING_CONFIRMED + "))
        self.assertIsNotNone(res["position"])
        g = T.grade({"all_ok": True}, report, res)
        self.assertEqual(set(g), set(T.PRIORS))
        self.assertTrue(g["P1"])
        self.assertTrue(g["P3"])
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "R.md")
            T.write_md(p, {"all_ok": True}, report, res, g, res["headline"])
            with open(p, encoding="utf-8") as f:
                txt = f.read()
            self.assertIn("CODING_CONFIRMED", txt)
            T.dump(os.path.join(d, "r.json"), {"results": res})
            T.write_md(os.path.join(d, "S.md"), {}, {"error": "x"}, None, T.grade({}, {"error": "x"}, None),
                       "LOADER_STOP")

    def test_label_coded(self):
        header, rows, items = synthetic(label_coded=True, seed=2)
        report, res = T.analyse(header, rows, items, small_cfg(), np.random.default_rng(6))
        self.assertEqual(res["coding"]["verdict"], "CODING_FROM_UNFLIPPED_LABEL")
        self.assertEqual(res["coding"]["outcome_used"], "file-based recode")

    def test_missing_columns(self):
        report, res = T.analyse(["a", "b"], [["1", "2"]], [], small_cfg(), np.random.default_rng(0))
        self.assertIsNone(res)
        self.assertIn("correct", report["missing_required"])


if __name__ == "__main__":
    unittest.main()
