# Copyright 2026 MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
"""Unit tests for key_check.py (AMENDMENT-1-KEYS.md). Standard library only, synthetic data with
known answers. Run: python -m unittest -v test_key_check
Made with AI agents working in MV2's name (MV2, Munim, Inc.)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import key_check as K  # noqa: E402

S3, S7 = "animalSounds_003.mp3", "animalSounds_007.mp3"


def file_truth_correct(pressed_f, good_first):
    """Published `correct` if it records 'chose the animal-preferred sound'."""
    return 1 if pressed_f == good_first else 0


def label_truth_correct(pressed_f, lab_ab):
    """Published `correct` if it follows the in-game rule (F with 'AB' scores 1)."""
    return 1 if pressed_f == lab_ab else 0


def recs_always_f(n, coding):
    out = []
    for t in range(n):
        gf = (t % 2 == 0)
        c = file_truth_correct(True, gf) if coding == "file" else label_truth_correct(True, True)
        a1, a2 = (3, 7) if gf else (7, 3)
        out.append(K.trial_record(c, a1, a2, 3, 7, "AB"))
    return out


class TestTrialRecord(unittest.TestCase):
    def test_unswapped(self):
        r = K.trial_record(1, 3, 7, 3, 7, "AB")
        self.assertEqual((r["f1"], r["lab"], r["swapped"]), (True, True, False))
        self.assertEqual((r["key_file"], r["key_label"]), ("F", "F"))

    def test_swapped(self):
        # good sound (3) played second and was chosen: under file coding the key was J
        r = K.trial_record(1, 7, 3, 3, 7, "AB")
        self.assertEqual((r["f1"], r["lab"], r["swapped"]), (False, True, True))
        self.assertEqual((r["key_file"], r["key_label"]), ("J", "F"))

    def test_unusable(self):
        self.assertIsNone(K.trial_record(1, 3, 7, 3, 7, "AA"))
        self.assertIsNone(K.trial_record(1, 5, 7, 3, 7, "AB"))
        self.assertIsNone(K.trial_record(None, 3, 7, 3, 7, "AB"))
        self.assertIsNone(K.trial_record(1, 3, 7, 3, 3, "AB"))


class TestParsing(unittest.TestCase):
    def test_audio_key(self):
        self.assertEqual(K.audio_key("animalSounds_001.mp3"), 1)
        self.assertEqual(K.audio_key("stim/animalSounds_120.wav"), 120)
        self.assertIsNone(K.audio_key("NA"))
        self.assertIsNone(K.audio_key(None))

    def test_pair_quality(self):
        items = [{"Sound1": S3, "Sound2": S7, "Quality": "AB"},
                 {"Sound1": "x_010.mp3", "Sound2": "x_011.mp3", "Quality": "BA"},
                 {"Sound1": "x_011.mp3", "Sound2": "x_010.mp3", "Quality": "AB"},
                 {"Sound1": "x_020.mp3", "Sound2": "x_021.mp3", "Quality": "AA"}]
        pq = K.pair_quality(items)
        self.assertEqual(pq[frozenset((3, 7))], "AB")
        self.assertIsNone(pq[frozenset((10, 11))])
        self.assertIsNone(pq[frozenset((20, 21))])

    def test_parse_stimlist(self):
        text = 'var s = [{Sound1: "a_003.mp3", Sound2: "a_007.mp3", Quality: "AB", Species: "X", Category: "Bird"}];'
        items = K.parse_stimlist(text)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["Quality"], "AB")


class TestBinomial(unittest.TestCase):
    def test_values(self):
        self.assertIsNone(K.binom_two_sided(0, 0))
        self.assertAlmostEqual(K.binom_two_sided(5, 10), 1.0)
        self.assertAlmostEqual(K.binom_two_sided(0, 10), 2 / 1024)
        self.assertAlmostEqual(K.binom_two_sided(10, 10), 2 / 1024)
        self.assertAlmostEqual(K.binom_two_sided(2, 10), 112 / 1024)
        self.assertAlmostEqual(K.binom_two_sided(1, 1), 1.0)


class TestParticipants(unittest.TestCase):
    def test_always_f_under_file_truth(self):
        pc = K.participant_counts({"A": recs_always_f(8, "file")})
        self.assertEqual(pc["n_informative"], 1)
        self.assertEqual((pc["const_file"], pc["const_file_all_F"], pc["const_label"]), (1, 1, 0))
        self.assertAlmostEqual(pc["expected_const_random_responding"], 2 * 0.5 ** 8)
        self.assertEqual(pc["n_near_eligible"], 0)

    def test_always_f_under_label_truth(self):
        pc = K.participant_counts({"A": recs_always_f(8, "label")})
        self.assertEqual((pc["const_file"], pc["const_label"], pc["const_label_all_F"]), (0, 1, 1))

    def test_not_informative(self):
        unswapped = [K.trial_record(1, 3, 7, 3, 7, "AB") for _ in range(8)]
        pc = K.participant_counts({"B": recs_always_f(7, "file"), "C": unswapped})
        self.assertEqual(pc["n_participants"], 2)
        self.assertEqual(pc["n_informative"], 0)
        self.assertEqual(pc["const_file"] + pc["const_label"], 0)
        self.assertIsNone(pc["binomial_p_two_sided"])

    def test_near_constant(self):
        recs = recs_always_f(10, "file")
        pc = K.participant_counts({"A": recs})
        self.assertEqual((pc["n_near_eligible"], pc["near_file"], pc["near_label"]), (1, 1, 0))


class TestVerdict(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(K.verdict(12, 0, 0.0002), "FILE_CODING_SUPPORTED")
        self.assertEqual(K.verdict(2, 12, 0.003), "LABEL_CODING_SUPPORTED")
        self.assertEqual(K.verdict(5, 4, 0.5), "NO_KEY_STEREOTYPY")
        self.assertEqual(K.verdict(8, 6, 0.79), "UNRESOLVED")
        self.assertEqual(K.verdict(20, 8, 0.0357), "UNRESOLVED")


class TestAnalyse(unittest.TestCase):
    HEADER = ["user_id", "audio_1", "audio_2", "correct", "GoodAudio", "BadAudio", "AnimalStrength"]
    ITEMS = [{"Sound1": S3, "Sound2": S7, "Quality": "AB"}]

    def rows(self, coding):
        rows = []
        for u in range(10):
            for t in range(8):
                gf = (t % 2 == 0)
                a1, a2 = (S3, S7) if gf else (S7, S3)
                c = file_truth_correct(True, gf) if coding == "file" else label_truth_correct(True, True)
                rows.append(["u%d" % u, a1, a2, str(c), S3, S7, "80"])
        return rows

    def test_file_world(self):
        report, res = K.analyse(self.HEADER, self.rows("file"), self.ITEMS)
        self.assertEqual(report["missing"], [])
        self.assertEqual(report["unusable_rows"], 0)
        pc = res["all"]["participants"]
        self.assertEqual((pc["n_informative"], pc["const_file"], pc["const_label"]), (10, 10, 0))
        self.assertAlmostEqual(pc["binomial_p_two_sided"], 2 / 1024)
        self.assertEqual(res["headline"], "FILE_CODING_SUPPORTED")
        self.assertEqual(res["main"]["participants"]["verdict"], "FILE_CODING_SUPPORTED")
        tr = res["all"]["trials"]
        self.assertEqual(tr["n_trials"], 80)
        self.assertAlmostEqual(tr["share_swapped"], 0.5)
        self.assertAlmostEqual(tr["mean_correct_good_first"], 1.0)
        self.assertAlmostEqual(tr["mean_correct_good_second"], 0.0)

    def test_label_world(self):
        _, res = K.analyse(self.HEADER, self.rows("label"), self.ITEMS)
        self.assertEqual(res["headline"], "LABEL_CODING_SUPPORTED")

    def test_missing_column(self):
        report, res = K.analyse(self.HEADER[:4] + self.HEADER[5:], [], self.ITEMS)
        self.assertIsNone(res)
        self.assertEqual(report["missing"], ["GoodAudio"])

    def test_grade_none(self):
        g = K.grade(None)
        self.assertTrue(all(v is None for v in g.values()))
        self.assertEqual(K.brier(g), (None, 0))


class TestFilesPresent(unittest.TestCase):
    def test_gate_files_exist(self):
        for name in K.GATE_FILES:
            self.assertTrue(os.path.exists(os.path.join(K.HERE, name)), name)


if __name__ == "__main__":
    unittest.main()
