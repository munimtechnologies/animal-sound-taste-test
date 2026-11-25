# PREREG: do humans really share animals' taste in sounds once the units are pairs and species? (registered 2026-11-25)

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human
expert has reviewed this plan. Text CC BY 4.0, code Apache-2.0. The data and code analysed are
the authors' (github.com/themusiclab/animal-sounds, CC BY-NC-SA 4.0); they are downloaded at run
time from a pinned commit and are not redistributed here.

Registered 2026-11-25 (about 04:30 UTC), before any data file of the study was opened. What was
read beforehand: press coverage, the bioRxiv/Science abstract numbers quoted in search results,
the repository's README, file list and commit list, `analysis.R`, `manuscript/animal-sounds.Rmd`,
`experiment/experiment.js`, `experiment/animalSounds_plugin.js` and `experiment/stim-list.js`.
One attempt to read only the header row of `data/animal-sounds-data.csv` failed (the file is
above the fetch size limit), so no column name or value of the data file has been seen.

## The claim

James, Woolley, Sakata, Hilton, Ryan & Mehr (2026), *Humans share acoustic preferences with other
animals*, Science 391:1246-1249, doi 10.1126/science.aea1202. About 4,000 people in an online game
heard 110 pairs of mating sounds from 16 species (birds, mammals, frogs, insects) and chose the
one they liked; earlier playback studies had established which sound females of each species
prefer. Humans chose the animal-preferred sound more often than chance (preprint: 56.4%, 95% CI
55.8-57.0% for pairs with at least 2:1 animal preference), more so when animal preference was
stronger, and the paper says agreement held in all four clades, insects included.

## Why test it

1. **The interval treats trials as independent.** `analysis.R` computes the reported 95% CI as
   `1.96 * sd(correct) / sqrt(nrow)` over all trials. Trials are clustered within about 110 pairs
   and 16 species (the generalisation the title makes), and within participants. The GLMM z-test
   has crossed random intercepts, but the headline interval does not.
2. **The outcome coding cannot be checked from the published code.** `correct` arrives precoded
   in the CSV. The experiment's own scoring rule (in `experiment.js`, end page) counts a response
   as agreeing when `F` is pressed with order `AB` or `J` with `BA`. Its `randomizeSoundOrder`
   swaps `Sound1`/`Sound2` on a coin flip but copies `Quality` unchanged (`...item,`), and the
   trial's `order` is taken from `Quality` (159 of 164 items are `AB`). So the stored `order`
   label is wrong on about half of the trials. If `correct` was computed with that rule, it
   records "chose the first sound", not "agreed with the animals". If it was computed from the
   file names (the CSV has `GoodAudio`/`BadAudio`), it is fine. Nobody has published this check.
3. **Position.** The left sound always plays first; the paper reports no test of a first/second
   bias, or of whether agreement differs by which position the preferred sound took.

Prior-work search (2026-11-25): Google/Science/bioRxiv/GitHub searches for reanalyses, comments
and replications. Two eLetters on the Science page: one partitions human preference variance
(shared vs idiosyncratic); one asks for perceptual-salience controls. Neither tests the coding,
the clustered uncertainty, species-level generalisation or position. The repository has no
issues on this.

## Data and loading (fixed)

Pinned commit `4e22cccb430296045c52de8384e0e43b38ad6aee`. Files and git blob SHA-1:
`data/animal-sounds-data.csv` 5848f8a9f4b3e8bae0bdcb0ed5daba8fb5b1617e (15,000,484 B);
`experiment/stim-list.js` ea013ee5bc7a200cbc83c7280657750b2fc0b9ed; `experiment/experiment.js`
5aba05a59fb4475892beb8048cd1ab3c7bc9ff47; `experiment/animalSounds_plugin.js`
5cb103b7ce21b732b43bc0579fb3410e705f9624. Any mismatch is a LOADER_STOP.

Required columns (case-insensitive): correct, StimID, Species, Category, AnimalStrength, user_id.
Optional columns searched for: selection (selection/response/key/choice/key_press/button),
audio_1, audio_2 (or Sound1/Sound2 and similar), order (order/Quality), GoodAudio, BadAudio.
Sound identity = last digit run in the file name (animalSounds_001.mp3 -> 1).

Main analysis set = the paper's: rows with `correct` in {0,1}, non-empty StimID, Species,
user_id, and AnimalStrength > 66. Repeated pairs within a participant are kept, as in the paper.
Fewer than 1,000 such rows is a LOADER_STOP.

## Step 1: outcome coding

True order per trial: from GoodAudio/BadAudio against audio_1/audio_2 (source F1); if that is
less available than the stim-list mapping (source F2: the item's `AB` means Sound1 is preferred,
`BA` Sound2, AA/BB unknown), F2 is used. File-based coding = chose the preferred sound given the
true order. Label coding = the in-game rule above. Over the main set:

- **CODING_CONFIRMED**: published `correct` equals the file-based coding on at least 99% of at
  least 1,000 checkable trials.
- **CODING_FROM_UNFLIPPED_LABEL**: not confirmed, and it equals the label coding on at least 99%.
- **CODING_MIXED**: neither.
- **CODING_UNVERIFIABLE**: fewer than 1,000 checkable trials.

If FROM_UNFLIPPED_LABEL or MIXED, every later step uses the file-based coding; otherwise the
published `correct`. An order flag is raised if the preferred sound played first in under 40% or
over 60% of trials.

## Step 2: calibrated agreement (main set)

- Authors' trial-level interval (reproduced exactly).
- B0: participant-cluster bootstrap. **B1: crossed participant x pair bootstrap** (Owen's
  pigeonhole bootstrap, 2,000 draws). **B2: crossed participant x species bootstrap.**
- Pair level: mean of pair means; sign-flip test of pair deviations from 50% (200,000 draws).
- **Species level: exact sign-flip test** over species deviations (each species = mean of its
  pairs' agreement minus 0.5; all 2^k sign patterns), one-sided for agreement above 50%; and a
  sign test on the count of species above 50%.
- Category level (the data's Category column): pair-level sign-flip within each category.
- Strength: pair-level agreement against AnimalStrength, pooled within-species slope, tested by
  permuting strength within species (10,000 draws), all pairs and the main set.
- Position: share choosing the first-played sound (participant bootstrap); agreement when the
  preferred sound came first vs second, and their average (position-balanced agreement).

Claim verdict:
- **FAILS_CALIBRATION**: B1 lower bound at or below 50%.
- **SURVIVES_SPECIES_LEVEL**: B1 lower bound above 50%, species sign-flip one-sided p <= 0.05
  and B2 lower bound above 50%.
- **SURVIVES_PAIR_LEVEL_ONLY**: otherwise.

Headline = coding verdict + claim verdict (LOADER_STOP if loading fails).

## Step 3: calibration

Two null worlds built on the real design (same participants, pairs, species and trial counts):
each pair's true human agreement is 0.5 +/- |e| with e ~ N(0, s), s = the between-pair SD of
agreement in the data (method of moments), and the sign random per pair (N1) or shared within a
species (N2), so humans have real pair-level preferences unrelated to the animals'. 200 worlds
each, 200 bootstrap draws per interval. Reported: how often each method rejects 50%.

## Forecasts (priors fixed now; graded by the job and checked by hand)

- P1 (0.85) all four files match the pinned SHA-1 and size, and all six required columns exist.
- P2 (0.55) at least 1,000 main-set trials can be checked against the true order.
- P3 (0.90) [if P2] CODING_CONFIRMED.
- P4 (0.80) [if P2] the preferred sound played first in 45-55% of trials.
- P5 (0.70) [if P2, label present] the stored order label disagrees with the true order in
  40-60% of labelled trials.
- P6 (0.70) [if P2] the participant-cluster 95% CI for choosing the first-played sound excludes 50%.
- P7 (0.95) the authors' trial-level 95% CI has half-width under 0.8 percentage points.
- P8 (0.75) the B1 interval is at least 3 times as wide as the authors' interval.
- P9 (0.80) B1 lower bound above 50%.
- P10 (0.55) species-level exact sign-flip one-sided p <= 0.05.
- P11 (0.55) B2 lower bound above 50%.
- P12 (0.60) at least 75% of species have agreement above 50%.
- P13 (0.35) at least four categories, every one with pair-level one-sided p <= 0.05.
- P14 (0.40) Insect pairs: one-sided p <= 0.05.
- P15 (0.60) within-species strength slope, all pairs: permutation p <= 0.05.
- P16 (0.85) [if P2] position-balanced agreement within 1 percentage point of raw agreement.
- P17 (0.85) under N1 the authors' interval excludes 50% in at least 20% of worlds.
- P18 (0.70) under N1 B1 excludes 50% in at most 8% of worlds.
- P19 (0.90) under N2 the species sign-flip (two-sided p <= 0.05) rejects in at most 7% of worlds.
- P20 (0.50) under N2 B1 excludes 50% in more than 10% of worlds.

## What this cannot test

It cannot say why humans and animals agree (the salience question in the eLetter), it does not
re-run the authors' GLMMs or acoustic-feature models, and it does not touch the RT result. The
CC BY-NC-SA data stay in their repository.

## Amendments

Any change after data are opened goes below as a dated AMENDMENT, written before reading outcome
statistics where possible, and the original text above stays.
