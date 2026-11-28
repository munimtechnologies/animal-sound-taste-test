#!/usr/bin/env python3
# Copyright 2026 MV2, Munim, Inc.
# SPDX-License-Identifier: Apache-2.0
"""Amendment 1 of animal-sound-taste-test (AMENDMENT-1-KEYS.md): which coding does the
published `correct` column of James et al. 2026 (Science 391:1246) follow?

The public file has no key-press column, so the registered coding check (PREREG.md, step 1)
could not run. But it does record which sound played first (audio_1 against GoodAudio), and
the experiment's stimulus list gives each pair's order label (Quality). Under each candidate
coding the key a participant pressed can be rebuilt from `correct`:
  file coding  (correct = chose the animal-preferred sound): pressed F  <=>  correct == good played first
  label coding (the in-game rule, F with 'AB' scores 1):    pressed F  <=>  correct == (Quality is 'AB')
The two rebuilt keys differ exactly on trials whose sounds were swapped. A participant who
pressed the same key on every trial looks constant only under the true coding; under the wrong
one their rebuilt keys flip on every swapped trial. So the coding under which many more
participants look constant is the one the column follows.

Made with AI agents working in MV2's name (MV2, Munim, Inc.). Standard library only.
The authors' data (github.com/themusiclab/animal-sounds, CC BY-NC-SA 4.0) are downloaded at
run time, checked against their git blob SHA-1 and never redistributed; only counts are written.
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

HERE = os.path.dirname(os.path.abspath(__file__))
COMMIT = "4e22cccb430296045c52de8384e0e43b38ad6aee"
BASE = "https://raw.githubusercontent.com/themusiclab/animal-sounds/" + COMMIT + "/"
FILES = {
    "data/animal-sounds-data.csv": ("5848f8a9f4b3e8bae0bdcb0ed5daba8fb5b1617e", 15000484),
    "experiment/stim-list.js": ("ea013ee5bc7a200cbc83c7280657750b2fc0b9ed", 19583),
}
REPO_RAW = "https://raw.githubusercontent.com/munimtechnologies/animal-sound-taste-test/main/"
GATE_FILES = ["AMENDMENT-1-KEYS.md", "key_check.py", "test_key_check.py"]
COLUMNS = ["correct", "user_id", "audio_1", "audio_2", "GoodAudio", "BadAudio", "AnimalStrength"]
STRENGTH_CUT = 66.0
MIN_TRIALS = 8      # informative participant: at least 8 usable trials ...
MIN_EACH = 2        # ... with at least 2 swapped and 2 unswapped trials
NEAR_MIN = 10       # near-constant check: at least 10 trials, one key on >= 90% of them
MIN_TOTAL = 10      # headline needs at least 10 constant participants in total
RATIO = 3.0         # ... and one coding with at least 3 times as many as the other
ALPHA = 0.01        # ... and an exact two-sided binomial p <= 0.01
NA_STRINGS = ("NA", "NAN", "NULL", "NONE")
PRIORS = {"K1": 0.75, "K2": 0.70, "K3": 0.07, "K4": 0.70, "K5": 0.55, "K6": 0.60}


# ----------------------------------------------------------------- download
def git_blob_sha1(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def http_get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "calibrated-claims-check/1.0",
                                                       "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except Exception as e:  # network trouble: retry
            last = repr(e)
            time.sleep(5 * (i + 1))
    raise RuntimeError("download failed %s: %s" % (url, last))


def get_files(data_dir):
    manifest = {"commit": COMMIT, "files": {}}
    paths = {}
    ok = True
    for rel, (sha, size) in FILES.items():
        path = os.path.join(data_dir, rel.replace("/", "__"))
        data = None
        if os.path.exists(path):
            with open(path, "rb") as f:
                data = f.read()
            if git_blob_sha1(data) != sha:
                data = None
        if data is None:
            data = http_get(BASE + rel)
            with open(path, "wb") as f:
                f.write(data)
        got = git_blob_sha1(data)
        entry = {"url": BASE + rel, "bytes": len(data), "expected_bytes": size,
                 "git_blob_sha1": got, "expected_git_blob_sha1": sha,
                 "ok": (got == sha and len(data) == size)}
        manifest["files"][rel] = entry
        ok = ok and entry["ok"]
        paths[rel] = path
    manifest["all_ok"] = ok
    return manifest, paths


def gate(tries=13, wait=300):
    """Wait until the amendment, this script and its tests are public and byte-identical."""
    diffs = []
    for i in range(tries):
        diffs = []
        for name in GATE_FILES:
            with open(os.path.join(HERE, name), "rb") as f:
                local = f.read()
            try:
                remote = http_get(REPO_RAW + name, tries=2)
            except Exception:
                diffs.append(name + ": fetch failed")
                continue
            if hashlib.sha256(local).hexdigest() != hashlib.sha256(remote).hexdigest():
                diffs.append(name + ": DIFFERENT")
        if not diffs:
            return True, []
        print("gate waiting (%d of %d): %s" % (i + 1, tries, "; ".join(diffs)), flush=True)
        if i < tries - 1:
            time.sleep(wait)
    return False, diffs


# ------------------------------------------------------------------ parsing
_STRIP = re.compile(r"[\[\]\"'\s]")
_EXT = re.compile(r"\.(mp3|wav|ogg|m4a|flac|aif|aiff)$", re.I)
_ITEM = re.compile(r'\{\s*Sound1:\s*"([^"]+)"\s*,\s*Sound2:\s*"([^"]+)"\s*,\s*Quality:\s*"([^"]+)"'
                   r'\s*,\s*Species:\s*"([^"]+)"\s*,\s*Category:\s*"([^"]+)"\s*\}')


def audio_key(v):
    """Sound identity: the last digit run of the base name (animalSounds_001.mp3 -> 1),
    as in taste_test.py."""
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


def parse_stimlist(text):
    return [{"Sound1": m.group(1), "Sound2": m.group(2), "Quality": m.group(3)}
            for m in _ITEM.finditer(text)]


def pair_quality(items):
    """frozenset({k1, k2}) -> 'AB' or 'BA' when every stimulus-list item of that pair carries
    the same order label; None when the label is AA/BB or items disagree."""
    seen = {}
    for it in items:
        k1, k2 = audio_key(it["Sound1"]), audio_key(it["Sound2"])
        if k1 is None or k2 is None or k1 == k2:
            continue
        seen.setdefault(frozenset((k1, k2)), set()).add(it["Quality"].strip().upper())
    out = {}
    for k, qs in seen.items():
        q = next(iter(qs)) if len(qs) == 1 else None
        out[k] = q if q in ("AB", "BA") else None
    return out


# ------------------------------------------------------------------ logic
def trial_record(correct, a1, a2, good, bad, q):
    """Rebuild the pressed key under both codings. None if the trial cannot be used."""
    if correct not in (0, 1) or None in (a1, a2, good, bad) or good == bad:
        return None
    if (a1, a2) == (good, bad):
        f1 = True
    elif (a1, a2) == (bad, good):
        f1 = False
    else:
        return None
    if q not in ("AB", "BA"):
        return None
    lab = (q == "AB")
    c = (correct == 1)
    return {"c": c, "f1": f1, "lab": lab, "swapped": f1 != lab,
            "key_file": "F" if c == f1 else "J",
            "key_label": "F" if c == lab else "J"}


def binom_two_sided(k, n):
    """Exact two-sided binomial test of k successes in n at p = 1/2 (big-integer arithmetic)."""
    if n <= 0:
        return None
    ck = math.comb(n, k)
    tail = sum(math.comb(n, i) for i in range(n + 1) if math.comb(n, i) <= ck)
    return min(1.0, tail / (2 ** n))


def participant_counts(by_user, min_trials=MIN_TRIALS, min_each=MIN_EACH, near_min=NEAR_MIN):
    r = {"n_participants": len(by_user), "n_informative": 0, "n_trials_informative": 0,
         "const_file": 0, "const_file_all_F": 0, "const_label": 0, "const_label_all_F": 0,
         "expected_const_random_responding": 0.0,
         "n_near_eligible": 0, "near_file": 0, "near_label": 0, "near_both": 0}
    for recs in by_user.values():
        n = len(recs)
        ns = sum(1 for x in recs if x["swapped"])
        if n < min_trials or ns < min_each or n - ns < min_each:
            continue
        r["n_informative"] += 1
        r["n_trials_informative"] += n
        kf = sum(1 for x in recs if x["key_file"] == "F")
        kl = sum(1 for x in recs if x["key_label"] == "F")
        if kf in (0, n):
            r["const_file"] += 1
            r["const_file_all_F"] += int(kf == n)
        if kl in (0, n):
            r["const_label"] += 1
            r["const_label_all_F"] += int(kl == n)
        r["expected_const_random_responding"] += 2.0 * 0.5 ** n
        if n >= near_min:
            r["n_near_eligible"] += 1
            nf = max(kf, n - kf) >= 0.9 * n
            nl = max(kl, n - kl) >= 0.9 * n
            r["near_file"] += int(nf)
            r["near_label"] += int(nl)
            r["near_both"] += int(nf and nl)
    r["binomial_p_two_sided"] = binom_two_sided(r["const_file"], r["const_file"] + r["const_label"])
    return r


def verdict(cf, cl, p, min_total=MIN_TOTAL, ratio=RATIO, alpha=ALPHA):
    if cf + cl < min_total:
        return "NO_KEY_STEREOTYPY"
    if p is not None and p <= alpha and cf >= ratio * max(cl, 1):
        return "FILE_CODING_SUPPORTED"
    if p is not None and p <= alpha and cl >= ratio * max(cf, 1):
        return "LABEL_CODING_SUPPORTED"
    return "UNRESOLVED"


def describe(recs):
    n = len(recs)
    if n == 0:
        return {"n_trials": 0}
    g1 = [x for x in recs if x["f1"]]
    g2 = [x for x in recs if not x["f1"]]
    mean = lambda xs: (sum(1 for x in xs if x["c"]) / len(xs)) if xs else None
    return {"n_trials": n,
            "share_swapped": sum(1 for x in recs if x["swapped"]) / n,
            "share_good_first": len(g1) / n,
            "mean_correct": mean(recs),
            "mean_correct_good_first": mean(g1),
            "mean_correct_good_second": mean(g2),
            "share_label_AB": sum(1 for x in recs if x["lab"]) / n}


def resolve(header, name):
    low = {}
    for h in header:
        low.setdefault(h.strip().lower(), h)
    return low.get(name.lower())


def analyse(header, rows, items):
    cols = {n: resolve(header, n) for n in COLUMNS}
    report = {"n_rows": len(rows), "columns": cols,
              "missing": [n for n, c in cols.items() if c is None]}
    if report["missing"]:
        return report, None
    ix = {}
    for i, h in enumerate(header):
        ix.setdefault(h, i)

    def get(r, name):
        i = ix[cols[name]]
        return r[i] if i < len(r) else None

    pq = pair_quality(items)
    report["stimlist_items"] = len(items)
    report["pairs_with_unique_label"] = sum(1 for v in pq.values() if v is not None)
    sets = {"all": {}, "main": {}}
    flat = {"all": [], "main": []}
    unusable = 0
    for r in rows:
        u = (get(r, "user_id") or "").strip()
        a1, a2 = audio_key(get(r, "audio_1")), audio_key(get(r, "audio_2"))
        q = pq.get(frozenset((a1, a2))) if (a1 is not None and a2 is not None) else None
        rec = trial_record(parse_bin(get(r, "correct")), a1, a2,
                           audio_key(get(r, "GoodAudio")), audio_key(get(r, "BadAudio")), q)
        if rec is None or not u or u.upper() in NA_STRINGS:
            unusable += 1
            continue
        flat["all"].append(rec)
        sets["all"].setdefault(u, []).append(rec)
        st = parse_float(get(r, "AnimalStrength"))
        if st is not None and st > STRENGTH_CUT:
            flat["main"].append(rec)
            sets["main"].setdefault(u, []).append(rec)
    report["unusable_rows"] = unusable
    res = {}
    for name in ("all", "main"):
        pc = participant_counts(sets[name])
        pc["verdict"] = verdict(pc["const_file"], pc["const_label"], pc["binomial_p_two_sided"])
        res[name] = {"participants": pc, "trials": describe(flat[name])}
    res["headline"] = res["all"]["participants"]["verdict"]
    return report, res


def grade(res):
    if res is None:
        return {k: None for k in PRIORS}
    a = res["all"]
    pc, tr = a["participants"], a["trials"]
    g = {"K1": pc["n_informative"] >= 1000,
         "K2": res["headline"] == "FILE_CODING_SUPPORTED",
         "K3": res["headline"] == "LABEL_CODING_SUPPORTED",
         "K4": tr.get("share_swapped") is not None and 0.45 <= tr["share_swapped"] <= 0.55,
         "K5": (tr.get("mean_correct_good_first") is not None
                and tr.get("mean_correct_good_second") is not None
                and tr["mean_correct_good_first"] > tr["mean_correct_good_second"]),
         "K6": pc["const_file"] + pc["const_label"] >= 20}
    return g


def brier(g):
    xs = [(PRIORS[k] - (1.0 if v else 0.0)) ** 2 for k, v in g.items() if v is not None]
    return (sum(xs) / len(xs)) if xs else None, len(xs)


def write_md(path, headline, manifest, report, res, g, b):
    L = ["# RESULTS-KEYS (machine-written by key_check.py)", "",
         "Amendment: AMENDMENT-1-KEYS.md. Headline: **%s**." % headline, "",
         "Pinned files verified: %s. Rows %s, unusable %s, stimulus pairs with one order label %s."
         % (manifest.get("all_ok"), report.get("n_rows"), report.get("unusable_rows"),
            report.get("pairs_with_unique_label")), ""]
    if res is not None:
        for name, title in (("all", "All trials (primary)"), ("main", "Main set, AnimalStrength > 66")):
            pc, tr = res[name]["participants"], res[name]["trials"]
            L += ["## " + title, "",
                  "| quantity | value |", "|---|---|",
                  "| participants / informative / their trials | %d / %d / %d |"
                  % (pc["n_participants"], pc["n_informative"], pc["n_trials_informative"]),
                  "| constant key under file coding (all F) | %d (%d) |" % (pc["const_file"], pc["const_file_all_F"]),
                  "| constant key under label coding (all F) | %d (%d) |" % (pc["const_label"], pc["const_label_all_F"]),
                  "| expected constant under random responding, each coding | %.2f |" % pc["expected_const_random_responding"],
                  "| exact binomial p, two-sided | %s |" % pc["binomial_p_two_sided"],
                  "| near-constant (>= 90%%, n >= 10): file / label / both, of eligible | %d / %d / %d of %d |"
                  % (pc["near_file"], pc["near_label"], pc["near_both"], pc["n_near_eligible"]),
                  "| verdict | %s |" % pc["verdict"],
                  "| trials; share swapped; share good first | %s; %s; %s |"
                  % (tr.get("n_trials"), tr.get("share_swapped"), tr.get("share_good_first")),
                  "| mean correct; when good first; when good second | %s; %s; %s |"
                  % (tr.get("mean_correct"), tr.get("mean_correct_good_first"), tr.get("mean_correct_good_second")),
                  ""]
    L += ["## Forecasts", "", "| id | prior | outcome |", "|---|---|---|"]
    L += ["| %s | %.2f | %s |" % (k, PRIORS[k], g[k]) for k in PRIORS]
    L += ["", "Brier: %s over %d graded." % (None if b[0] is None else round(b[0], 4), b[1]), "",
          "Made with AI agents working in MV2's name (MV2, Munim, Inc.); no human expert has checked this output."]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def dump(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--no-gate", action="store_true")
    cfg = ap.parse_args(argv)
    os.makedirs(cfg.out_dir, exist_ok=True)
    os.makedirs(cfg.data_dir, exist_ok=True)
    if not cfg.no_gate:
        ok, diffs = gate()
        if not ok:
            dump(os.path.join(cfg.out_dir, "key_results.json"), {"headline": "GATE_STOP", "diffs": diffs})
            print("GATE_STOP " + "; ".join(diffs))
            return 2
        print("gate passed: amendment, script and tests are public and identical", flush=True)
    manifest, report, res, headline = {}, {}, None, "LOADER_STOP"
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
            report, res = analyse(header, rows, items)
            if res is not None:
                headline = res["headline"]
        else:
            report["error"] = "pinned file check failed"
    except Exception as e:  # record and stop: LOADER_STOP
        report["error"] = repr(e)
        report["traceback"] = traceback.format_exc()
    g = grade(res)
    b = brier(g)
    dump(os.path.join(cfg.out_dir, "download_manifest.json"), manifest)
    dump(os.path.join(cfg.out_dir, "key_results.json"),
         {"headline": headline, "report": report, "results": res, "grades": g,
          "priors": PRIORS, "brier": b[0], "n_graded": b[1]})
    write_md(os.path.join(cfg.out_dir, "RESULTS-KEYS.md"), headline, manifest, report, res, g, b)
    print(headline)
    return 0


if __name__ == "__main__":
    sys.exit(main())
