#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
"""animal-sound-taste-test: a pre-registered, calibrated re-test of
James, Woolley, Sakata, Hilton, Ryan & Mehr (2026), "Humans share acoustic
preferences with other animals", Science 391:1246-1249, doi 10.1126/science.aea1202,
on the authors' public data (github.com/themusiclab/animal-sounds, CC BY-NC-SA 4.0,
pinned at commit 4e22ccc). Nothing from that repository is redistributed here:
the files are downloaded at run time and checked against their git blob SHA-1.

Made with AI agents working for MV2 of Munim, Inc. See PREREG.md for the plan,
the headline rules and the forecasts. Standard library + numpy only.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import re
import sys
import time
import traceback
import urllib.request

import numpy as np

COMMIT = "4e22cccb430296045c52de8384e0e43b38ad6aee"
BASE = "https://raw.githubusercontent.com/themusiclab/animal-sounds/" + COMMIT + "/"
FILES = {
    "data/animal-sounds-data.csv": ("5848f8a9f4b3e8bae0bdcb0ed5daba8fb5b1617e", 15000484),
    "experiment/stim-list.js": ("ea013ee5bc7a200cbc83c7280657750b2fc0b9ed", 19583),
    "experiment/experiment.js": ("5aba05a59fb4475892beb8048cd1ab3c7bc9ff47", 18493),
    "experiment/animalSounds_plugin.js": ("5cb103b7ce21b732b43bc0579fb3410e705f9624", 14710),
}
REQUIRED = ["correct", "StimID", "Species", "Category", "AnimalStrength", "user_id"]
CANDIDATES = {
    "selection": ["selection", "response", "key", "choice", "key_press", "button"],
    "audio_1": ["audio_1", "audio1", "Sound1", "sound_1", "stim1", "audio_left"],
    "audio_2": ["audio_2", "audio2", "Sound2", "sound_2", "stim2", "audio_right"],
    "order": ["order", "Quality"],
    "good": ["GoodAudio"],
    "bad": ["BadAudio"],
}
STRENGTH_CUT = 66.0  # the paper's main analysis set: AnimalStrength > 66 (2:1 odds)
NA_STRINGS = ("NA", "NAN", "NULL", "NONE")

PRIORS = {"P1": 0.85, "P2": 0.55, "P3": 0.90, "P4": 0.80, "P5": 0.70, "P6": 0.70,
          "P7": 0.95, "P8": 0.75, "P9": 0.80, "P10": 0.55, "P11": 0.55, "P12": 0.60,
          "P13": 0.35, "P14": 0.40, "P15": 0.60, "P16": 0.85, "P17": 0.85, "P18": 0.70,
          "P19": 0.90, "P20": 0.50}


# ----------------------------------------------------------------- download
def git_blob_sha1(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _local_name(rel):
    return rel.replace("/", "__")


def fetch(rel, dest_dir, tries=4):
    url = BASE + rel
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "calibrated-claims-check/1.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            path = os.path.join(dest_dir, _local_name(rel))
            with open(path, "wb") as f:
                f.write(data)
            return path, data
        except Exception as e:  # network trouble: retry
            last = repr(e)
            time.sleep(5 * (i + 1))
    raise RuntimeError("download failed %s: %s" % (url, last))


def get_files(data_dir):
    manifest = {"commit": COMMIT, "files": {}}
    paths = {}
    ok = True
    for rel, (sha, size) in FILES.items():
        path = os.path.join(data_dir, _local_name(rel))
        data = None
        if os.path.exists(path):
            with open(path, "rb") as f:
                data = f.read()
            if git_blob_sha1(data) != sha:
                data = None
        if data is None:
            path, data = fetch(rel, data_dir)
        got = git_blob_sha1(data)
        entry = {"url": BASE + rel, "bytes": len(data), "expected_bytes": size,
                 "git_blob_sha1": got, "expected_git_blob_sha1": sha,
                 "sha256": hashlib.sha256(data).hexdigest(),
                 "ok": (got == sha and len(data) == size)}
        manifest["files"][rel] = entry
        ok = ok and entry["ok"]
        paths[rel] = path
    manifest["all_ok"] = ok
    return manifest, paths


# ------------------------------------------------------------------ parsing
_STRIP = re.compile(r"[\[\]\"'\s]")
_EXT = re.compile(r"\.(mp3|wav|ogg|m4a|flac|aif|aiff)$", re.I)


def audio_key(v):
    """Sound identity from a file name, URL or id: the last digit run of the
    base name without extension (animalSounds_001.mp3 -> 1)."""
    if v is None:
        return None
    s = _STRIP.sub("", str(v))
    if not s or s.upper() in NA_STRINGS:
        return None
    s = s.replace("\\", "/").split("/")[-1]
    s = _EXT.sub("", s)
    digits = re.findall(r"\d+", s)
    if digits:
        return int(digits[-1])
    return s.lower() or None


def parse_selection(v):
    if v is None:
        return None
    s = _STRIP.sub("", str(v)).upper()
    if s in ("F", "LEFT", "L"):
        return "F"
    if s in ("J", "RIGHT", "R"):
        return "J"
    return None


def parse_order(v):
    if v is None:
        return None
    s = _STRIP.sub("", str(v)).upper()
    return s or None


def parse_bin(v):
    s = str(v).strip().upper() if v is not None else ""
    if s in ("1", "1.0", "TRUE", "T"):
        return 1
    if s in ("0", "0.0", "FALSE"):
        return 0
    return None


def parse_float(v):
    try:
        x = float(str(v).strip())
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def clean(v):
    s = "" if v is None else str(v).strip()
    return "" if s.upper() in NA_STRINGS else s


def resolve(header, names):
    low = {}
    for h in header:
        low.setdefault(h.strip().lower(), h)
    for n in names:
        if n.lower() in low:
            return low[n.lower()]
    return None


_ITEM = re.compile(r'\{\s*Sound1:\s*"([^"]+)"\s*,\s*Sound2:\s*"([^"]+)"\s*,\s*Quality:\s*"([^"]+)"'
                   r'\s*,\s*Species:\s*"([^"]+)"\s*,\s*Category:\s*"([^"]+)"\s*\}')


def parse_stimlist(text):
    return [{"Sound1": m.group(1), "Sound2": m.group(2), "Quality": m.group(3),
             "Species": m.group(4), "Category": m.group(5)} for m in _ITEM.finditer(text)]


def stimlist_good_map(items):
    """frozenset({k1, k2}) -> key of the animal-preferred sound, per the experiment's own
    scoring rule (F with 'AB' is scored as agreeing, so 'AB' = Sound1 preferred).
    None when the label is AA/BB or two items disagree."""
    out = {}
    for it in items:
        k1, k2 = audio_key(it["Sound1"]), audio_key(it["Sound2"])
        if k1 is None or k2 is None or k1 == k2:
            continue
        q = it["Quality"].upper()
        good = k1 if q == "AB" else (k2 if q == "BA" else None)
        key = frozenset((k1, k2))
        if key in out and out[key] != good:
            out[key] = None
        else:
            out.setdefault(key, good)
    return out


# ------------------------------------------------------------------- coding
def first_is_good_f1(a1, a2, good, bad):
    if a1 is None or a2 is None or good is None or bad is None or good == bad:
        return None
    if a1 == good and a2 == bad:
        return True
    if a1 == bad and a2 == good:
        return False
    return None


def first_is_good_f2(a1, a2, gmap):
    if a1 is None or a2 is None or a1 == a2:
        return None
    g = gmap.get(frozenset((a1, a2)))
    if g is None:
        return None
    return a1 == g


def code_from_file(sel, first_good):
    """1 = chose the animal-preferred sound, judged from which sound actually played first."""
    if sel is None or first_good is None:
        return None
    return 1 if (sel == "F") == first_good else 0


def code_from_label(sel, order):
    """The experiment's in-game rule: F with 'AB' or J with 'BA' counts as agreeing."""
    if sel is None or order not in ("AB", "BA"):
        return None
    return 1 if (sel == "F") == (order == "AB") else 0


def coding_verdict(published, file_coded, label_coded, first_good, min_n=1000):
    pf = [(p, f) for p, f in zip(published, file_coded) if p is not None and f is not None]
    pl = [(p, l) for p, l in zip(published, label_coded) if p is not None and l is not None]
    fg = [g for g in first_good if g is not None]
    res = {"n_file_checked": len(pf), "n_label_checked": len(pl), "n_position_known": len(fg),
           "match_file": (sum(1 for p, f in pf if p == f) / len(pf)) if pf else None,
           "match_label": (sum(1 for p, l in pl if p == l) / len(pl)) if pl else None,
           "share_good_first": (sum(1 for g in fg if g) / len(fg)) if fg else None}
    if len(pf) < min_n:
        v = "CODING_UNVERIFIABLE"
    elif res["match_file"] >= 0.99:
        v = "CODING_CONFIRMED"
    elif len(pl) >= min_n and res["match_label"] >= 0.99:
        v = "CODING_FROM_UNFLIPPED_LABEL"
    else:
        v = "CODING_MIXED"
    res["verdict"] = v
    sg = res["share_good_first"]
    res["order_flag"] = bool(sg is not None and len(fg) >= min_n and not (0.4 <= sg <= 0.6))
    return res


def label_mismatch(order, first_good):
    pairs = [(o, g) for o, g in zip(order, first_good) if o in ("AB", "BA") and g is not None]
    if not pairs:
        return None, 0
    return sum(1 for o, g in pairs if (o == "AB") != g) / len(pairs), len(pairs)


# -------------------------------------------------------------------- stats
def factorize(vals):
    idx = {}
    out = np.empty(len(vals), dtype=np.int64)
    for i, v in enumerate(vals):
        out[i] = idx.setdefault(v, len(idx))
    return out, list(idx.keys())


def group_means(y, g, n_g):
    s = np.bincount(g, weights=np.asarray(y, float), minlength=n_g)
    c = np.bincount(g, minlength=n_g).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return s / c, c


def trial_ci(y):
    """The authors' interval: mean +/- 1.96 * sd / sqrt(n_trials) (analysis.R meanPref_CI)."""
    y = np.asarray(y, float)
    n = y.size
    m = float(y.mean())
    se = float(y.std(ddof=1) / math.sqrt(n))
    return {"mean": m, "se": se, "lo": m - 1.96 * se, "hi": m + 1.96 * se, "n": int(n)}


def boot_counts(rng, n):
    return np.bincount(rng.integers(0, n, n), minlength=n).astype(float)


def pigeonhole(y, a_idx, b_idx, reps, rng):
    """Percentile CI of a mean under a one- or two-way (crossed) cluster bootstrap
    (Owen 2007 'pigeonhole' bootstrap): resample clusters of each factor independently."""
    y = np.asarray(y, float)
    n_a = int(a_idx.max()) + 1
    n_b = int(b_idx.max()) + 1 if b_idx is not None else 0
    out = np.empty(reps)
    for r in range(reps):
        w = boot_counts(rng, n_a)[a_idx]
        if b_idx is not None:
            w = w * boot_counts(rng, n_b)[b_idx]
        sw = w.sum()
        out[r] = np.dot(w, y) / sw if sw > 0 else np.nan
    out = out[np.isfinite(out)]
    return {"mean": float(y.mean()), "lo": float(np.percentile(out, 2.5)),
            "hi": float(np.percentile(out, 97.5)), "reps_ok": int(out.size)}


_SIGNS = {}


def sign_matrix(k):
    if k not in _SIGNS:
        codes = np.arange(2 ** k, dtype=np.int64)[:, None]
        bits = (codes >> np.arange(k, dtype=np.int64)[None, :]) & 1
        _SIGNS[k] = (bits * 2 - 1).astype(float)
    return _SIGNS[k]


def signflip_mc(d, reps, rng, chunk=20000):
    d = np.asarray(d, float)
    k = d.size
    obs = float(d.mean())
    tol = 1e-12
    ge = ge2 = done = 0
    while done < reps:
        m = min(chunk, reps - done)
        s = rng.integers(0, 2, size=(m, k)) * 2 - 1
        st = s @ d / k
        ge += int(np.sum(st >= obs - tol))
        ge2 += int(np.sum(np.abs(st) >= abs(obs) - tol))
        done += m
    return {"k": int(k), "obs": obs, "p_one": (ge + 1) / (reps + 1),
            "p_two": (ge2 + 1) / (reps + 1), "exact": False, "reps": int(reps)}


def signflip_exact(d):
    """Exact sign-flip test of mean(d) > 0 (one-sided) and |mean(d)| (two-sided)."""
    d = np.asarray(d, float)
    k = d.size
    if k == 0:
        return {"k": 0, "obs": None, "p_one": None, "p_two": None, "exact": True}
    if k > 20:
        return signflip_mc(d, 200000, np.random.default_rng(7))
    stats = sign_matrix(k) @ d / k
    obs = float(d.mean())
    tol = 1e-12
    return {"k": int(k), "obs": obs, "p_one": float(np.mean(stats >= obs - tol)),
            "p_two": float(np.mean(np.abs(stats) >= abs(obs) - tol)), "exact": True}


def species_devs(pair_mean, pair_species, n_sp):
    s = np.bincount(pair_species, weights=np.asarray(pair_mean, float) - 0.5, minlength=n_sp)
    c = np.bincount(pair_species, minlength=n_sp).astype(float)
    keep = c > 0
    return s[keep] / c[keep]


def binom_upper_p(m, k):
    if k <= 0:
        return None
    return sum(math.comb(k, j) for j in range(m, k + 1)) / 2.0 ** k


def within_slope(x, y, grp):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n_g = int(grp.max()) + 1
    mx, _ = group_means(x, grp, n_g)
    my, _ = group_means(y, grp, n_g)
    xc = x - mx[grp]
    yc = y - my[grp]
    den = float(np.dot(xc, xc))
    return float(np.dot(xc, yc) / den) if den > 1e-12 else None


def perm_within(x, grp, rng):
    x = np.asarray(x, float).copy()
    for g in np.unique(grp):
        ii = np.flatnonzero(grp == g)
        x[ii] = x[rng.permutation(ii)]
    return x


def slope_test(x, y, grp, reps, rng):
    obs = within_slope(x, y, grp)
    if obs is None:
        return {"slope": None, "p_one": None, "reps": 0}
    ge = 0
    for _ in range(reps):
        s = within_slope(perm_within(x, grp, rng), y, grp)
        if s is not None and s >= obs - 1e-15:
            ge += 1
    return {"slope": obs, "p_one": (ge + 1) / (reps + 1), "reps": int(reps)}


def claim_verdict(b1, b2, species_flip):
    if b1["lo"] <= 0.5:
        return "FAILS_CALIBRATION"
    p = species_flip.get("p_one")
    if p is not None and p <= 0.05 and b2["lo"] > 0.5:
        return "SURVIVES_SPECIES_LEVEL"
    return "SURVIVES_PAIR_LEVEL_ONLY"


# -------------------------------------------------------------- calibration
def simulate_null(rng, pair_idx, pair_species, n_pairs, sd, shared):
    """A world where humans' pair-level preferences vary as much as in the data but
    are unrelated to which sound the animals preferred (random sign per pair, or one
    random sign per species when shared=True)."""
    e = np.abs(rng.normal(0.0, sd, n_pairs))
    if shared:
        n_sp = int(pair_species.max()) + 1
        sgn = (rng.integers(0, 2, n_sp) * 2 - 1)[pair_species]
    else:
        sgn = rng.integers(0, 2, n_pairs) * 2 - 1
    q = np.clip(0.5 + sgn * e, 0.01, 0.99)
    return (rng.random(pair_idx.size) < q[pair_idx]).astype(float)


def calibrate(rng, user_idx, pair_idx, sp_idx, pair_species, n_pairs, n_sp, sd, sims, reps,
              flip_reps=2000):
    out = {}
    for name, shared in (("N1_pairs_independent", False), ("N2_species_shared_sign", True)):
        rej = {"trial_ci": 0, "B1_user_x_pair": 0, "B2_user_x_species": 0,
               "species_flip_two_sided": 0, "pair_flip_two_sided": 0}
        for _ in range(sims):
            y = simulate_null(rng, pair_idx, pair_species, n_pairs, sd, shared)
            t = trial_ci(y)
            rej["trial_ci"] += int(t["lo"] > 0.5 or t["hi"] < 0.5)
            b1 = pigeonhole(y, user_idx, pair_idx, reps, rng)
            rej["B1_user_x_pair"] += int(b1["lo"] > 0.5 or b1["hi"] < 0.5)
            b2 = pigeonhole(y, user_idx, sp_idx, reps, rng)
            rej["B2_user_x_species"] += int(b2["lo"] > 0.5 or b2["hi"] < 0.5)
            pm, _ = group_means(y, pair_idx, n_pairs)
            sf = signflip_exact(species_devs(pm, pair_species, n_sp))
            rej["species_flip_two_sided"] += int(sf["p_two"] is not None and sf["p_two"] <= 0.05)
            pf = signflip_mc(pm - 0.5, flip_reps, rng)
            rej["pair_flip_two_sided"] += int(pf["p_two"] <= 0.05)
        res = {k: v / float(sims) for k, v in rej.items()}
        res["sims"] = int(sims)
        res["boot_reps"] = int(reps)
        out[name] = res
    return out


# ----------------------------------------------------------------- analysis
def analyse(header, rows, items, cfg, rng):
    cols = {n: resolve(header, [n]) for n in REQUIRED}
    opt = {k: resolve(header, v) for k, v in CANDIDATES.items()}
    report = {"header": list(header), "n_rows": len(rows), "required_columns": cols,
              "optional_columns": opt,
              "missing_required": [n for n, c in cols.items() if c is None]}
    if report["missing_required"]:
        return report, None
    ix = {}
    for i, h in enumerate(header):
        ix.setdefault(h, i)

    def get(r, name):
        if name is None:
            return None
        i = ix[name]
        return r[i] if i < len(r) else None

    gmap = stimlist_good_map(items)
    report["stimlist_items"] = len(items)
    report["stimlist_pairs_with_known_good"] = sum(1 for v in gmap.values() if v is not None)
    recs = []
    unparsed = 0
    for r in rows:
        c = parse_bin(get(r, cols["correct"]))
        if c is None:
            unparsed += 1
        x = {"correct": c,
             "strength": parse_float(get(r, cols["AnimalStrength"])),
             "stim": clean(get(r, cols["StimID"])),
             "species": clean(get(r, cols["Species"])),
             "category": clean(get(r, cols["Category"])),
             "user": clean(get(r, cols["user_id"])),
             "sel": parse_selection(get(r, opt["selection"])),
             "a1": audio_key(get(r, opt["audio_1"])),
             "a2": audio_key(get(r, opt["audio_2"])),
             "order": parse_order(get(r, opt["order"])),
             "good": audio_key(get(r, opt["good"])),
             "bad": audio_key(get(r, opt["bad"]))}
        x["f1"] = first_is_good_f1(x["a1"], x["a2"], x["good"], x["bad"])
        x["f2"] = first_is_good_f2(x["a1"], x["a2"], gmap)
        recs.append(x)
    base = [x for x in recs if x["correct"] is not None and x["stim"] and x["species"] and x["user"]]
    S = [x for x in base if x["strength"] is not None and x["strength"] > STRENGTH_CUT]
    report.update({"unparsed_correct": unparsed, "n_base": len(base), "n_analysis": len(S)})
    if len(S) < 1000:
        return report, None

    av1 = sum(1 for x in S if x["f1"] is not None and x["sel"] is not None)
    av2 = sum(1 for x in S if x["f2"] is not None and x["sel"] is not None)
    both = [x for x in S if x["f1"] is not None and x["f2"] is not None]
    if av1 >= max(av2, 1):
        src = "GoodAudio/BadAudio"
    elif av2 > 0:
        src = "stim-list.js"
    else:
        src = None
    for x in recs:
        x["fg"] = x["f1"] if src == "GoodAudio/BadAudio" else (x["f2"] if src == "stim-list.js" else None)
        x["cf"] = code_from_file(x["sel"], x["fg"])
        x["cl"] = code_from_label(x["sel"], x["order"])
    coding = coding_verdict([x["correct"] for x in S], [x["cf"] for x in S],
                            [x["cl"] for x in S], [x["fg"] for x in S])
    mm, n_mm = label_mismatch([x["order"] for x in S], [x["fg"] for x in S])
    coding.update({"source": src, "avail_goodbad": av1, "avail_stimlist": av2,
                   "n_both_sources": len(both),
                   "goodbad_vs_stimlist_agreement":
                       (sum(1 for x in both if x["f1"] == x["f2"]) / len(both)) if both else None,
                   "label_mismatch_share": mm, "n_label_mismatch_checked": n_mm})
    recode = coding["verdict"] in ("CODING_FROM_UNFLIPPED_LABEL", "CODING_MIXED")
    coding["outcome_used"] = "file-based recode" if recode else "published correct"

    def yval(x):
        return x["cf"] if recode else x["correct"]

    A = [x for x in S if yval(x) is not None]
    y = np.array([yval(x) for x in A], float)
    user_idx, users = factorize([x["user"] for x in A])
    pair_idx, pair_keys = factorize([x["stim"] + "|" + x["species"] + "|" + x["category"] for x in A])
    sp_idx, sp_names = factorize([x["species"] for x in A])
    n_pairs, n_sp = len(pair_keys), len(sp_names)
    pair_species = np.zeros(n_pairs, dtype=np.int64)
    pair_species[pair_idx] = sp_idx
    pair_cat = [k.rsplit("|", 1)[1] for k in pair_keys]

    res = {"n_trials": int(y.size), "n_participants": len(users), "n_pairs": n_pairs,
           "n_species": n_sp, "strength_cut": STRENGTH_CUT}
    res["trial_ci_authors_formula"] = trial_ci(y)
    res["B0_participants"] = pigeonhole(y, user_idx, None, cfg.boot, rng)
    res["B1_participants_x_pairs"] = pigeonhole(y, user_idx, pair_idx, cfg.boot, rng)
    res["B2_participants_x_species"] = pigeonhole(y, user_idx, sp_idx, cfg.boot, rng)
    pm, pc = group_means(y, pair_idx, n_pairs)
    res["pair_level"] = {"mean_of_pair_means": float(pm.mean()),
                         "n_pairs_above_half": int(np.sum(pm > 0.5)),
                         "flip": signflip_mc(pm - 0.5, cfg.flip_reps, rng)}
    sd = species_devs(pm, pair_species, n_sp)
    k_above = int(np.sum(sd > 0))
    res["species_level"] = {"flip_exact": signflip_exact(sd), "n_species": int(sd.size),
                            "n_above_half": k_above,
                            "share_above_half": (k_above / float(sd.size)) if sd.size else None,
                            "sign_test_p_one": binom_upper_p(k_above, int(sd.size))}
    tm, tc = group_means(y, sp_idx, n_sp)
    sp_tab = []
    for s in range(n_sp):
        pp = np.flatnonzero(pair_species == s)
        cats = [pair_cat[j] for j in pp]
        sp_tab.append({"species": sp_names[s], "category": max(sorted(set(cats)), key=cats.count),
                       "n_pairs": int(pp.size), "n_trials": int(tc[s]),
                       "agreement_pair_weighted": float(pm[pp].mean()),
                       "agreement_trial_weighted": float(tm[s])})
    res["species_table"] = sp_tab
    cat_res = {}
    for cat in sorted(set(pair_cat)):
        pp = np.array([j for j in range(n_pairs) if pair_cat[j] == cat], dtype=np.int64)
        cat_res[cat] = {"n_pairs": int(pp.size),
                        "n_species": len(set(int(pair_species[j]) for j in pp)),
                        "n_trials": int(pc[pp].sum()),
                        "mean_of_pair_means": float(pm[pp].mean()),
                        "flip": signflip_mc(pm[pp] - 0.5, cfg.flip_reps, rng)}
    res["categories"] = cat_res

    def strength_block(rows_):
        B = [x for x in rows_ if x["strength"] is not None and yval(x) is not None]
        if len(B) < 10:
            return None
        yy = np.array([yval(x) for x in B], float)
        pi, pk = factorize([x["stim"] + "|" + x["species"] + "|" + x["category"] for x in B])
        si, _ = factorize([x["species"] for x in B])
        npk = len(pk)
        pmean, _ = group_means(yy, pi, npk)
        xs, _ = group_means(np.array([x["strength"] for x in B], float), pi, npk)
        psp = np.zeros(npk, dtype=np.int64)
        psp[pi] = si
        t = slope_test(xs, pmean, psp, cfg.slope_reps, rng)
        t["n_pairs"] = int(npk)
        t["slope_per_10_points"] = (t["slope"] * 10.0) if t["slope"] is not None else None
        return t

    res["strength_all"] = strength_block(base)
    res["strength_above_cut"] = strength_block(S)

    P = [x for x in A if x["fg"] is not None and x["sel"] is not None]
    if len(P) >= 1000:
        ui, _ = factorize([x["user"] for x in P])
        first = np.array([1.0 if x["sel"] == "F" else 0.0 for x in P])
        yy = np.array([yval(x) for x in P], float)
        g1 = np.array([bool(x["fg"]) for x in P])
        a_first = float(yy[g1].mean()) if g1.any() else None
        a_second = float(yy[~g1].mean()) if (~g1).any() else None
        bal = (a_first + a_second) / 2.0 if (a_first is not None and a_second is not None) else None
        res["position"] = {"n": len(P), "share_good_first": float(g1.mean()),
                           "chose_first": pigeonhole(first, ui, None, cfg.boot, rng),
                           "agree_when_good_first": a_first, "agree_when_good_second": a_second,
                           "balanced_agreement": bal, "raw_agreement": float(yy.mean())}
    else:
        res["position"] = None

    v = float(np.var(pm, ddof=1) - np.mean(pm * (1 - pm) / pc)) if n_pairs > 1 else 0.0
    sd_between = math.sqrt(max(v, 1e-6))
    cal = {"sd_between_pairs": sd_between}
    cal.update(calibrate(rng, user_idx, pair_idx, sp_idx, pair_species, n_pairs, n_sp,
                         sd_between, cfg.sims, cfg.reps))
    res["calibration"] = cal
    res["coding"] = coding
    res["claim_verdict"] = claim_verdict(res["B1_participants_x_pairs"],
                                         res["B2_participants_x_species"],
                                         res["species_level"]["flip_exact"])
    res["headline"] = coding["verdict"] + " + " + res["claim_verdict"]
    return report, res


# ------------------------------------------------------------------ grading
def grade(manifest, report, res):
    g = {k: None for k in PRIORS}
    g["P1"] = bool(manifest.get("all_ok")) and not report.get("missing_required") and "error" not in report
    if res is None:
        return g
    c = res["coding"]
    p2 = c["n_file_checked"] >= 1000
    g["P2"] = p2
    if p2:
        g["P3"] = c["verdict"] == "CODING_CONFIRMED"
        sg = c["share_good_first"]
        g["P4"] = (0.45 <= sg <= 0.55) if sg is not None else None
        mm = c["label_mismatch_share"]
        if mm is not None and c["n_label_mismatch_checked"] >= 1000:
            g["P5"] = 0.40 <= mm <= 0.60
        pos = res.get("position")
        if pos:
            g["P6"] = pos["chose_first"]["lo"] > 0.5 or pos["chose_first"]["hi"] < 0.5
            if pos["balanced_agreement"] is not None:
                g["P16"] = abs(pos["balanced_agreement"] - pos["raw_agreement"]) <= 0.01
    t = res["trial_ci_authors_formula"]
    tw = t["hi"] - t["lo"]
    b1 = res["B1_participants_x_pairs"]
    b2 = res["B2_participants_x_species"]
    g["P7"] = (tw / 2.0) < 0.008
    g["P8"] = (b1["hi"] - b1["lo"]) >= 3.0 * tw
    g["P9"] = b1["lo"] > 0.5
    g["P10"] = res["species_level"]["flip_exact"]["p_one"] <= 0.05
    g["P11"] = b2["lo"] > 0.5
    sh = res["species_level"]["share_above_half"]
    g["P12"] = sh is not None and sh >= 0.75
    cats = res["categories"]
    g["P13"] = len(cats) >= 4 and all(v["flip"]["p_one"] <= 0.05 for v in cats.values())
    ins = cats.get("Insect")
    g["P14"] = (ins["flip"]["p_one"] <= 0.05) if ins else None
    sa = res["strength_all"]
    g["P15"] = (sa["p_one"] <= 0.05) if (sa and sa.get("p_one") is not None) else None
    cal = res["calibration"]
    g["P17"] = cal["N1_pairs_independent"]["trial_ci"] >= 0.20
    g["P18"] = cal["N1_pairs_independent"]["B1_user_x_pair"] <= 0.08
    g["P19"] = cal["N2_species_shared_sign"]["species_flip_two_sided"] <= 0.07
    g["P20"] = cal["N2_species_shared_sign"]["B1_user_x_pair"] > 0.10
    return g


def brier(grades):
    sc = [(PRIORS[k] - (1.0 if v else 0.0)) ** 2 for k, v in grades.items() if v is not None]
    return (sum(sc) / len(sc), len(sc)) if sc else (None, 0)


# ------------------------------------------------------------------- output
def _f(v, nd=4):
    if v is None:
        return "NA"
    if isinstance(v, float):
        return ("%." + str(nd) + "f") % v
    return str(v)


def _pct(v):
    return "NA" if v is None else "%.2f%%" % (100.0 * v)


def write_md(path, manifest, report, res, grades, headline):
    L = ["# RESULTS: animal-sound-taste-test (machine-written run output)", "",
         "Headline: **%s**" % headline, "",
         "Pre-registration: PREREG.md. Source data: github.com/themusiclab/animal-sounds @ %s "
         "(CC BY-NC-SA 4.0; downloaded at run time, not redistributed)." % COMMIT, "",
         "Files verified: %s" % manifest.get("all_ok"), ""]
    if "error" in report:
        L += ["Error: `%s`" % report["error"], ""]
    if res is None:
        L += ["No analysis (see load_report.json).", ""]
    else:
        c = res["coding"]
        L += ["## Outcome coding", "",
              "- verdict: %s (source of true sound order: %s)" % (c["verdict"], c["source"]),
              "- published `correct` matches file-based coding: %s of %d trials" % (_pct(c["match_file"]), c["n_file_checked"]),
              "- published `correct` matches the in-game label rule: %s of %d trials" % (_pct(c["match_label"]), c["n_label_checked"]),
              "- animal-preferred sound played first: %s; order label disagrees with true order: %s (n=%d)"
              % (_pct(c["share_good_first"]), _pct(c["label_mismatch_share"]), c["n_label_mismatch_checked"]),
              "- outcome used below: %s" % c["outcome_used"], "",
              "## Agreement with animals (AnimalStrength > 66)", "",
              "- trials %d, participants %d, pairs %d, species %d" % (res["n_trials"], res["n_participants"], res["n_pairs"], res["n_species"])]
        for name in ("trial_ci_authors_formula", "B0_participants", "B1_participants_x_pairs", "B2_participants_x_species"):
            b = res[name]
            L.append("- %s: mean %s, 95%% CI %s to %s" % (name, _pct(b["mean"]), _pct(b["lo"]), _pct(b["hi"])))
        pl, sl = res["pair_level"], res["species_level"]
        L += ["- pair level: mean of pair means %s; %d of %d pairs above 50%%; sign-flip p one-sided %s"
              % (_pct(pl["mean_of_pair_means"]), pl["n_pairs_above_half"], res["n_pairs"], _f(pl["flip"]["p_one"])),
              "- species level: %d of %d species above 50%%; exact sign-flip p one-sided %s, two-sided %s; sign test p %s"
              % (sl["n_above_half"], sl["n_species"], _f(sl["flip_exact"]["p_one"]), _f(sl["flip_exact"]["p_two"]), _f(sl["sign_test_p_one"])),
              "- claim verdict: %s" % res["claim_verdict"], "",
              "## Species", "", "| species | category | pairs | trials | agreement (pair-weighted) |", "|---|---|---|---|---|"]
        for r in sorted(res["species_table"], key=lambda r: -r["agreement_pair_weighted"]):
            L.append("| %s | %s | %d | %d | %s |" % (r["species"], r["category"], r["n_pairs"], r["n_trials"], _pct(r["agreement_pair_weighted"])))
        L += ["", "## Categories", "", "| category | pairs | species | mean of pair means | sign-flip p (one-sided) |", "|---|---|---|---|---|"]
        for k, v in res["categories"].items():
            L.append("| %s | %d | %d | %s | %s |" % (k, v["n_pairs"], v["n_species"], _pct(v["mean_of_pair_means"]), _f(v["flip"]["p_one"])))
        L += ["", "## Strength of animal preference vs human agreement (within-species permutation)", ""]
        for name in ("strength_all", "strength_above_cut"):
            s = res[name]
            if s:
                L.append("- %s: pairs %d, slope per 10 points %s, p one-sided %s"
                         % (name, s["n_pairs"], _f(s["slope_per_10_points"]), _f(s["p_one"])))
        pos = res["position"]
        L += ["", "## Position", ""]
        if pos:
            L += ["- chose the first-played sound: %s (participant CI %s to %s)" % (_pct(pos["chose_first"]["mean"]), _pct(pos["chose_first"]["lo"]), _pct(pos["chose_first"]["hi"])),
                  "- agreement when the preferred sound came first %s, second %s, balanced %s, raw %s"
                  % (_pct(pos["agree_when_good_first"]), _pct(pos["agree_when_good_second"]), _pct(pos["balanced_agreement"]), _pct(pos["raw_agreement"]))]
        else:
            L.append("- not computable (sound order not recoverable)")
        cal = res["calibration"]
        L += ["", "## Calibration (null worlds; share of simulations rejecting 50%)", "",
              "- between-pair SD used: %s" % _f(cal["sd_between_pairs"])]
        for k in ("N1_pairs_independent", "N2_species_shared_sign"):
            L.append("- %s: %s" % (k, json.dumps({a: b for a, b in cal[k].items()})))
    b, n = brier(grades)
    L += ["", "## Forecasts", "", "| id | prior | outcome |", "|---|---|---|"]
    for k in PRIORS:
        L.append("| %s | %.2f | %s |" % (k, PRIORS[k], grades.get(k)))
    L += ["", "Brier (machine, %d graded): %s" % (n, _f(b)), "",
          "Made with AI agents working for MV2 of Munim, Inc.; no human expert has checked this output."]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def _json_default(o):
    if hasattr(o, "item"):
        return o.item()
    return str(o)


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, default=_json_default)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="/data")
    ap.add_argument("--out-dir", default="/out")
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--sims", type=int, default=200)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--flip-reps", type=int, default=200000)
    ap.add_argument("--slope-reps", type=int, default=10000)
    ap.add_argument("--seed", type=int, default=20261125)
    cfg = ap.parse_args(argv)
    os.makedirs(cfg.out_dir, exist_ok=True)
    os.makedirs(cfg.data_dir, exist_ok=True)
    rng = np.random.default_rng(cfg.seed)
    manifest, report, res = {}, {}, None
    headline = "LOADER_STOP"
    try:
        manifest, paths = get_files(cfg.data_dir)
        if manifest["all_ok"]:
            csv.field_size_limit(2 ** 31 - 1)
            with open(paths["data/animal-sounds-data.csv"], newline="", encoding="utf-8-sig",
                      errors="replace") as f:
                rd = csv.reader(f)
                header = next(rd)
                rows = list(rd)
            with open(paths["experiment/stim-list.js"], encoding="utf-8", errors="replace") as f:
                items = parse_stimlist(f.read())
            report, res = analyse(header, rows, items, cfg, rng)
            if res is not None:
                headline = res["headline"]
        else:
            report["error"] = "pinned file check failed (see download_manifest.json)"
    except Exception as e:  # record and stop: LOADER_STOP
        report["error"] = repr(e)
        report["traceback"] = traceback.format_exc()
    grades = grade(manifest, report, res)
    b, n = brier(grades)
    dump(os.path.join(cfg.out_dir, "download_manifest.json"), manifest)
    dump(os.path.join(cfg.out_dir, "load_report.json"), report)
    dump(os.path.join(cfg.out_dir, "results.json"), {"headline": headline, "results": res})
    dump(os.path.join(cfg.out_dir, "grade.json"), {"headline": headline, "grades": grades,
                                                   "priors": PRIORS, "brier": b, "n_graded": n})
    write_md(os.path.join(cfg.out_dir, "RESULTS-TASTE.md"), manifest, report, res, grades, headline)
    print(headline)
    return 0


if __name__ == "__main__":
    sys.exit(main())
