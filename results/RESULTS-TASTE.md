# RESULTS: animal-sound-taste-test (machine-written run output)

Headline: **CODING_UNVERIFIABLE + SURVIVES_SPECIES_LEVEL**

Pre-registration: PREREG.md. Source data: github.com/themusiclab/animal-sounds @ 4e22cccb430296045c52de8384e0e43b38ad6aee (CC BY-NC-SA 4.0; downloaded at run time, not redistributed).

Files verified: True

## Outcome coding

- verdict: CODING_UNVERIFIABLE (source of true sound order: None)
- published `correct` matches file-based coding: NA of 0 trials
- published `correct` matches the in-game label rule: NA of 0 trials
- animal-preferred sound played first: NA; order label disagrees with true order: NA (n=0)
- outcome used below: published correct

## Agreement with animals (AnimalStrength > 66)

- trials 29584, participants 4165, pairs 70, species 11
- trial_ci_authors_formula: mean 56.40%, 95% CI 55.83% to 56.96%
- B0_participants: mean 56.40%, 95% CI 55.79% to 57.03%
- B1_participants_x_pairs: mean 56.40%, 95% CI 52.60% to 60.04%
- B2_participants_x_species: mean 56.40%, 95% CI 50.63% to 63.50%
- pair level: mean of pair means 53.89%; 44 of 70 pairs above 50%; sign-flip p one-sided 0.0053
- species level: 9 of 11 species above 50%; exact sign-flip p one-sided 0.0107, two-sided 0.0215; sign test p 0.0327
- claim verdict: SURVIVES_SPECIES_LEVEL

## Species

| species | category | pairs | trials | agreement (pair-weighted) |
|---|---|---|---|---|
| Hourglass treefrog | Frog | 1 | 619 | 72.05% |
| Pacific field cricket | Insect | 5 | 5750 | 71.81% |
| Midwife toad | Frog | 1 | 613 | 59.38% |
| Canary | Bird | 5 | 1106 | 59.07% |
| Colorado dwarf frog | Frog | 1 | 580 | 57.59% |
| Song sparrow | Bird | 20 | 4313 | 54.57% |
| Tungara frog | Frog | 8 | 4903 | 54.46% |
| Green tree frog | Frog | 4 | 2549 | 53.61% |
| Singing mouse | Mammal | 6 | 3263 | 53.43% |
| Zebra finch | Bird | 17 | 3723 | 45.69% |
| Bow-winged grasshopper | Insect | 2 | 2165 | 45.00% |

## Categories

| category | pairs | species | mean of pair means | sign-flip p (one-sided) |
|---|---|---|---|---|
| Bird | 42 | 3 | 51.51% | 0.2309 |
| Frog | 15 | 5 | 55.94% | 0.0032 |
| Insect | 7 | 2 | 64.15% | 0.0238 |
| Mammal | 6 | 1 | 53.43% | 0.0940 |

## Strength of animal preference vs human agreement (within-species permutation)

- strength_all: pairs 106, slope per 10 points 0.0259, p one-sided 0.0764
- strength_above_cut: pairs 70, slope per 10 points 0.0725, p one-sided 0.0097

## Position

- not computable (sound order not recoverable)

## Calibration (null worlds; share of simulations rejecting 50%)

- between-pair SD used: 0.1205
- N1_pairs_independent: {"trial_ci": 0.77, "B1_user_x_pair": 0.02, "B2_user_x_species": 0.05, "species_flip_two_sided": 0.03, "pair_flip_two_sided": 0.02, "sims": 200, "boot_reps": 200}
- N2_species_shared_sign: {"trial_ci": 0.84, "B1_user_x_pair": 0.38, "B2_user_x_species": 0.075, "species_flip_two_sided": 0.03, "pair_flip_two_sided": 0.53, "sims": 200, "boot_reps": 200}

## Forecasts

| id | prior | outcome |
|---|---|---|
| P1 | 0.85 | True |
| P2 | 0.55 | False |
| P3 | 0.90 | None |
| P4 | 0.80 | None |
| P5 | 0.70 | None |
| P6 | 0.70 | None |
| P7 | 0.95 | True |
| P8 | 0.75 | True |
| P9 | 0.80 | True |
| P10 | 0.55 | True |
| P11 | 0.55 | True |
| P12 | 0.60 | True |
| P13 | 0.35 | False |
| P14 | 0.40 | True |
| P15 | 0.60 | False |
| P16 | 0.85 | None |
| P17 | 0.85 | True |
| P18 | 0.70 | True |
| P19 | 0.90 | True |
| P20 | 0.50 | True |

Brier (machine, 15 graded): 0.1473

Made with AI agents working for MV2 of Munim, Inc.; no human expert has checked this output.
