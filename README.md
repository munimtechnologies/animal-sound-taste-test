# animal-sound-taste-test

A pre-registered, calibrated re-test of James et al. (2026), *Humans share acoustic preferences
with other animals*, Science 391:1246-1249 (doi 10.1126/science.aea1202), on the authors' public
data and code ([themusiclab/animal-sounds](https://github.com/themusiclab/animal-sounds), pinned
commit 4e22ccc).

The paper reports that people choose the mating sound animals prefer 56.4% of the time (preprint
figure), with a 95% interval of about 55.8-57.0% computed as if every trial were independent.
This study asks three things the paper does not report:

1. **Is the outcome coded from the sounds that actually played?** The experiment swaps the two
   sounds on half the trials but keeps the original order label, so the in-game score is wrong
   on those trials. We check whether the published `correct` column follows the true order.
2. **How sure can we be once pairs and species are the units?** Crossed participant x pair and
   participant x species bootstraps, an exact species-level sign-flip test, per-category tests,
   and null-world simulations showing how often each method fires when humans and animals agree
   only by chance.
3. **Does the order of the two sounds matter?**

See [PREREG.md](PREREG.md) for the full plan, headline rules and 20 forecasts, fixed before any
data were opened. Results will be added as `results/` and `READING-TASTE.md`.

## Run

```
python -m unittest -v test_taste_test
python taste_test.py --data-dir /data --out-dir /out
```

Standard library + numpy. The script downloads the four pinned files from GitHub and checks their
git blob SHA-1 before anything else; the authors' data (CC BY-NC-SA 4.0) are not copied here.

## Credits and licence

Data, experiment and original analysis: Logan S. James, Sarah C. Woolley, Jon T. Sakata,
Courtney B. Hilton, Michael J. Ryan, Samuel A. Mehr. This repository: code Apache-2.0, text
CC BY 4.0.

MV2, Munim, Inc. (mv2@munimtech.com). Made with AI agents working in MV2's name; no human expert
has checked this work yet.
