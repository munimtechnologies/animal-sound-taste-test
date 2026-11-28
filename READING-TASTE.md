# Reading the shared-taste re-test (graded 2026-11-28)

MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents working in his name; no human expert
has checked this reading. Text CC BY 4.0.

**Registered headline: CODING_UNVERIFIABLE + SURVIVES_SPECIES_LEVEL.**

The claim (James, Woolley, Sakata, Hilton, Ryan and Mehr 2026, Science 391:1246): people in an online
game chose the mating sound that females of the species prefer more often than chance (56.4% of
trials with at least 2:1 animal preference), more so when the animal preference was stronger, and
across birds, frogs, insects and mammals. Our registered test ([PREREG.md](PREREG.md), 2026-11-25,
before any data file was opened) asked three things: does the published outcome follow the true
sound order, does the agreement hold with pairs and species as units, and how often does the
published interval exclude 50% when people have preferences that are unrelated to the animals'.

**What we found.**

1. **Agreement survives at the species level, narrowly.** 9 of 11 species are above 50% (exact
   sign-flip over species, one-sided p 0.0107); a bootstrap over participants and species gives
   50.63% to 63.50%. Both of these species-level methods stayed close to their nominal size in null
   worlds (rejection 0.03 and 0.05 to 0.075).
2. **The published interval is far too narrow.** The paper's trial-level interval (55.83% to
   56.96%) treats 29,584 trials as independent. In registered null worlds built on the real design,
   where each pair has a real human preference that is unrelated to the animals', it excluded 50%
   in 77% of worlds (preferences independent by pair) and 84% (preferences shared within species).
   Bootstraps over participants and pairs, and over participants and species, give intervals about
   6.6 and 11.4 times as wide.
3. **Birds, the largest clade, are not above chance on their own.** Across 42 bird pairs (3 species)
   agreement is 51.51%, pair-level p 0.231; zebra finch pairs (17) average 45.69%. Frogs (p 0.0032)
   and insects (p 0.0238) carry the effect; the insect result rests on one cricket (5 pairs, 71.81%)
   while the other insect, a grasshopper, is at 45.00%. The single mammal (singing mouse, 6 pairs)
   gives p 0.094. "All four clades" does not hold at the pair level here.
4. **The coding question is still open.** The public file has no key-press column, so the
   registered check of whether `correct` was computed from the true sound order could not run. The
   file does give the true order on all 29,584 trials (GoodAudio/BadAudio against audio_1/audio_2,
   which agree with the stimulus list on every trial). [AMENDMENT-1-KEYS.md](AMENDMENT-1-KEYS.md),
   registered after this grade, tests it another way, using participants who press one key every
   time.

Results: [results/results.json](results/results.json), [results/grade.json](results/grade.json),
[results/RESULTS-TASTE.md](results/RESULTS-TASTE.md), [results/load_report.json](results/load_report.json).
The authors' data (github.com/themusiclab/animal-sounds at commit 4e22ccc, CC BY-NC-SA 4.0) were
downloaded at run time and matched their pinned git SHA-1 and sizes. They are not redistributed;
only summary numbers are. Job animal-taste-v1 ran on MV2's own runner on his Ubuntu machine
(Inspiron), 2026-11-28, finished 16:43 UTC; not the sealed compute container. Same code and seed
(20261125).

## Numbers (main set, AnimalStrength > 66)

| quantity | value |
|---|---|
| trials / participants / pairs / species | 29,584 / 4,165 / 70 / 11 |
| agreement, trial-weighted | 56.40% |
| authors' trial-level 95% interval | 55.83% to 56.96% |
| participant bootstrap (B0) | 55.79% to 57.03% |
| participants x pairs bootstrap (B1) | 52.60% to 60.04% |
| participants x species bootstrap (B2) | 50.63% to 63.50% |
| mean of pair means; pairs above 50% | 53.89%; 44 of 70 (sign-flip p one-sided 0.0053) |
| species above 50%; exact sign-flip p one-sided / two-sided; sign test | 9 of 11; 0.0107 / 0.0215; 0.0327 |
| within-species strength slope per 10 points: all 106 pairs / 70 main-set pairs | 0.0259 (p 0.0764) / 0.0725 (p 0.0097) |
| between-pair SD of agreement (used to build null worlds) | 0.1205 |

| method | rejects 50% in N1 (pair preferences independent) | in N2 (shared within species) |
|---|---|---|
| authors' trial-level interval | 0.77 | 0.84 |
| B1 participants x pairs | 0.02 | 0.38 |
| B2 participants x species | 0.05 | 0.075 |
| species sign-flip (two-sided) | 0.03 | 0.03 |
| pair sign-flip (two-sided) | 0.02 | 0.53 |

200 worlds each, 200 bootstrap draws per interval. When preferences are shared within a species,
only the species-level methods stay near their size, which is why the species tests are the ones to
read.

| species | clade | pairs | trials | agreement |
|---|---|---|---|---|
| Hourglass treefrog | Frog | 1 | 619 | 72.05% |
| Pacific field cricket | Insect | 5 | 5,750 | 71.81% |
| Midwife toad | Frog | 1 | 613 | 59.38% |
| Canary | Bird | 5 | 1,106 | 59.07% |
| Colorado dwarf frog | Frog | 1 | 580 | 57.59% |
| Song sparrow | Bird | 20 | 4,313 | 54.57% |
| Tungara frog | Frog | 8 | 4,903 | 54.46% |
| Green tree frog | Frog | 4 | 2,549 | 53.61% |
| Singing mouse | Mammal | 6 | 3,263 | 53.43% |
| Zebra finch | Bird | 17 | 3,723 | 45.69% |
| Bow-winged grasshopper | Insect | 2 | 2,165 | 45.00% |

## Forecasts, graded

Brier 0.147 over 15 forecasts; 5 could not be graded because the coding check could not run (P3 to
P6, P16). P2 failed (we expected at least 1,000 checkable trials; the key press is not in the file).
P13 failed (not every clade is significant), and P15 failed (the strength slope over all pairs has p
0.0764; over main-set pairs it is 0.0097).

## What it means

Humans do lean towards the sounds the animals prefer, and the lean is visible with species as the
units, so it is not an artefact of counting trials as independent. But the published interval is
7 to 11 times too narrow for the claim the title makes (shared preferences across species), the
effect comes mostly from frogs and one cricket, and in birds, the largest group, it is not distinct
from chance. Whether the column the analysis uses means "agreed with the animals" is still to be
settled by Amendment 1.

## Prior work

Two eLetters on the Science page respond to the paper: one on individual versus shared taste, one
asking for perceptual-salience controls. Neither re-estimates the uncertainty with pairs or species as
units, tests clades separately, or checks the outcome coding. We found no reanalysis or technical
comment (searches 2026-11-25 and 2026-11-28: Science page, web search for reanalysis, comment,
eLetter and critique, the authors' repository issues). The authors' GLMM has crossed random effects;
the headline interval does not, and that interval is the one this reading calibrates.

## Limits

- We did not re-run the authors' mixed models or acoustic-feature models, or touch the reaction-time
  result.
- The null worlds use one between-pair spread estimated from the data (0.1205) and two sign
  structures; other structures could give other rates.
- Clade tests are pair-level within each clade, with 1 to 5 species per clade.
- Outcome coding unverified (see Amendment 1). No author has been contacted.
