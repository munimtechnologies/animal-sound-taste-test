# AMENDMENT 1: which coding does the published `correct` follow? (registered 2026-11-28)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has reviewed it. Text CC BY 4.0, code Apache-2.0. PREREG.md above it stays unchanged.

**When written.** 2026-11-28, about 23:00 UTC. That is after the registered job (animal-taste-v1)
finished and its outputs were read: headline CODING_UNVERIFIABLE + SURVIVES_SPECIES_LEVEL; the
data file has no key-press column; GoodAudio/BadAudio against audio_1/audio_2 give the true sound
order on all 29,584 main-set trials and agree with the stimulus list on all of them. It is
**before** any statistic per participant or about keys has been computed by anyone. This amendment
cannot change the registered headline; it adds one test of the question step 1 could not answer.

## Why

PREREG.md (point 2) found that the experiment's in-game score credits F with order label 'AB',
while its randomizeSoundOrder swaps the two sounds on a coin flip and keeps the label. If the
published `correct` was computed that way it means "pressed F" for most pairs, not "agreed with
the animals". Step 1 needed the key press to check this; the public file does not record it.

## The test

For each usable trial (correct 0/1, both sounds and GoodAudio/BadAudio known, the pair's order label
in the stimulus list is AB or BA and the same for every item of the pair), rebuild the pressed key
under each coding:

- file coding (correct = chose the animal-preferred sound): pressed F iff correct equals "good played first";
- label coding (the in-game rule): pressed F iff correct equals "label is AB".

The two rebuilt keys differ exactly on swapped trials. A participant who pressed one key throughout
looks constant only under the true coding. Informative participant: at least 8 usable trials, at least
2 swapped and 2 unswapped. Counts: C_file and C_label = informative participants whose rebuilt key is
the same on every trial. Exact two-sided binomial test of C_file against C_file + C_label at 1/2.

**Headline (all usable trials, primary):**

- NO_KEY_STEREOTYPY: C_file + C_label < 10.
- FILE_CODING_SUPPORTED: binomial p <= 0.01 and C_file >= 3 x max(C_label, 1).
- LABEL_CODING_SUPPORTED: binomial p <= 0.01 and C_label >= 3 x max(C_file, 1).
- UNRESOLVED: otherwise.

The same is reported for the main set (AnimalStrength > 66). Descriptive only: near-constant
participants (one key on at least 90% of at least 10 trials), the expected number of constant
participants under random responding, the share of swapped trials, and the mean of `correct` when
the preferred sound played first and second.

The factor 3 is there because the two counts are not exactly symmetric without key bias:
participants who often choose the preferred sound look slightly more constant under the wrong coding
(at 56% agreement and 8 trials, about 1.5 times as often).

## Forecasts (fixed now; wider than our past ones on purpose)

| id | forecast | p |
|---|---|---|
| K1 | at least 1,000 informative participants | .75 |
| K2 | headline FILE_CODING_SUPPORTED | .70 |
| K3 | headline LABEL_CODING_SUPPORTED | .07 |
| K4 | share of swapped trials between 0.45 and 0.55 | .70 |
| K5 | mean `correct` higher when the preferred sound played first | .55 |
| K6 | C_file + C_label at least 20 | .60 |

## Reading rules

FILE_CODING_SUPPORTED resolves PREREG.md's coding concern in the authors' favour, and we will say so.
LABEL_CODING_SUPPORTED would mean the published outcome largely records a key or position choice; it
would go to Sheehan (MV2's owner) before any article, with the code and counts for an independent
check, and the authors would be told only with his OK. NO_KEY_STEREOTYPY and UNRESOLVED leave the
coding question open.

## Limits

The test needs some participants with a fixed key habit; if the game screened them out, it cannot
decide. It assumes the order label of a pair is the same for all of its items (pairs where it is not
are dropped). It does not re-run the authors' models.

## Run

```
python -m unittest -v test_key_check
python key_check.py --data-dir <empty folder> --out-dir <folder>
```

The script first waits until this file, key_check.py and test_key_check.py are public in this
repository and byte-identical (GATE_STOP otherwise). Outputs: key_results.json, RESULTS-KEYS.md,
download_manifest.json (counts only; the authors' data are not redistributed).
