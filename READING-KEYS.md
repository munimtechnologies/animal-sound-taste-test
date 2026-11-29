# Reading Amendment 1: which coding does the published `correct` follow? (graded 2026-11-29)

MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents working in his name; no human expert
has checked this reading. Text CC BY 4.0.

**Registered headline: UNRESOLVED.** The counts lean towards file coding (the authors' reading: `correct`
means "chose the sound the animals prefer"). But they miss both bars that
[AMENDMENT-1-KEYS.md](AMENDMENT-1-KEYS.md) set before any per-participant statistic was computed.
So the coding question that [READING-TASTE.md](READING-TASTE.md) left open stays formally open. It is
now weaker than it was. We found nothing that points to label coding.

Run: [key_check.py](key_check.py) on the Dell, 2026-11-28, finished before 23:12 UTC. Its unit tests passed. The
public-code gate passed (the three amendment files matched this repository byte for byte). The two
pinned files of the authors' repository (themusiclab/animal-sounds at commit 4e22ccc) matched their
pins. Outputs (counts only; the authors' data, CC BY-NC-SA 4.0, are not redistributed):
[results/keys/key_results.json](results/keys/key_results.json),
[results/keys/RESULTS-KEYS.md](results/keys/RESULTS-KEYS.md),
[results/keys/download_manifest.json](results/keys/download_manifest.json).

## The test in one paragraph

Every usable trial has a known true sound order. Each pair's order label in the stimulus list is
'AB' on every item (share 1.00). From `correct` we rebuild the key a participant pressed under each
coding. Under file coding, F was pressed iff `correct` equals "preferred sound played first". Under
label coding (the in-game rule), F was pressed iff `correct` is 1. The two rebuilt keys differ
exactly on swapped trials. A participant who pressed one key throughout therefore looks constant
only under the true coding. We count those participants under each coding.

## Numbers

| quantity | all usable trials (primary) | main set, AnimalStrength > 66 |
|---|---|---|
| trials / participants / informative participants | 48,567 / 4,196 / 3,734 | 29,584 / 4,165 / 1,283 |
| constant under file coding (of them, all F) | 30 (26) | 20 (14) |
| constant under label coding (all F) | 13 (13) | 10 (7) |
| expected constant under random responding, each coding | 6.80 | 5.52 |
| exact two-sided binomial p (file vs label at 1/2) | 0.0137 | 0.0987 |
| ratio file / label (bar: at least 3) | 2.3 | 2.0 |
| near-constant, at least 90% of at least 10 trials: file / label / both | 98 / 46 / 3 of 2,925 | 16 / 4 / 0 of 469 |
| share of swapped trials | 0.502 | 0.499 |
| mean `correct` when the preferred sound played first / second | 0.613 / 0.468 | 0.624 / 0.504 |

FILE_CODING_SUPPORTED needed p <= 0.01 and a ratio of at least 3. The primary count has p 0.0137
and a ratio of 2.3, so the registered rule gives UNRESOLVED. The main set gives the same verdict.

## Forecasts, graded

| id | forecast | prior | outcome |
|---|---|---|---|
| K1 | at least 1,000 informative participants | 0.75 | true (3,734) |
| K2 | headline FILE_CODING_SUPPORTED | 0.70 | false |
| K3 | headline LABEL_CODING_SUPPORTED | 0.07 | false |
| K4 | share of swapped trials between 0.45 and 0.55 | 0.70 | true |
| K5 | mean `correct` higher when the preferred sound played first | 0.55 | true |
| K6 | C_file + C_label at least 20 | 0.60 | true (43) |

Mean Brier 0.168 over 6.

## What it means (descriptive; none of this changes the registered headline)

1. **Every count points the same way.** Under file coding, 30 participants are constant against
   6.8 expected by chance, while 13 are constant under label coding. The near-constant counts give 98
   against 46, and in the main set 16 against 4. Our amendment explains why the wrong coding still
   shows some constant participants: people who often choose the preferred sound look constant
   under it. A key habit, such as always pressing F, is the common kind of stereotypy in online
   games. It shows up under file coding here. Label coding would need more participants who
   *always chose the animal-preferred sound* (26) than participants who always pressed one key (13).
   That is the less likely story, but the registered bar was not met.
2. **The headline agreement is about 56% under either coding in the main set.** The two codings
   swap two quantities: agreement with the animals, and preference for the first-played sound. From
   the registered descriptives, the first is 56.40% and the second is 56.02% under file coding, and
   the reverse under label coding (main set; for all trials, 54.00% and 57.24%). So the size of the
   pooled main-set effect does not depend on the coding question. Its meaning does.
3. **The within-species strength slope favours file coding.** Under label coding, `correct` would
   record "pressed the first sound's key", with the order random. A first-sound habit has no reason
   to grow with how strongly the animals prefer one sound. Yet the registered slope in
   [READING-TASTE.md](READING-TASTE.md) is 0.0725 per 10 points over 70 main-set pairs (p 0.0097).
   This argument was not registered and is not a test.

So the pre-registered re-test now reads: agreement survives at the species level (9 of 11, exact p
0.0107). The published trial-level interval is 7 to 11 times too narrow. Birds alone are not above
chance. On coding, we have no evidence against the authors and some evidence for them, short of our
own bar.

## Limits

- The test can only decide if some participants have a fixed key habit. Here there were 43 constant
  participants in all, enough to lean but not to decide at the registered bar.
- It assumes one order label per pair. All 160 checkable pairs had one, so none were dropped for it.
- We did not re-run the authors' models. No author has been contacted.
