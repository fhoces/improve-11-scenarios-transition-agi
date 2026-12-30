# Improvement report: Scenarios for the Transition to AGI

| | |
|---|---|
| Study | Scenarios for the Transition to AGI |
| Authors | Anton Korinek and Donghyun Suh, 2024 |
| Version used | NBER Working Paper 32255, March 2024, https://www.nber.org/papers/w32255. Page numbers below are the numbers printed on the pages (the page of the PDF file is one more) |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 4 of 6: our code runs from start to end and gives another result on one of the three printed values compared (the year of the wage collapse, 3.58 against "about 3"); marks "our code", "parameters as printed", "savings rule and solution method chosen by us", "mixed scenario's weight not printed, not reproduced" |
| Date | 22 December 2026 |
| Done by | Claude Opus 5.6 (searches, code, checks, report); a second Claude Opus 5.6 agent (second check); the plan by Claude Fable 5.2, under the census project's improvement protocol |
| Cost | 3.58 dollars at API list prices: 1.86 for the searches, the code and its checks and 1.72 for the second check, both of 22 December |

## 1. Summary
The paper simulates output and wages under four paths of automation (Figure 8) and publishes no code. This work adds
Python code that solves the model from the printed parameters. It returns two of the three printed values compared and
misses the third: wages collapse in year 3.58 of the aggressive scenario, where the paper's text says "about 3 years". The
paper's own figure draws the collapse in year 3.6, so the miss is against the text and not against the figure. A score of
4 means that the analysis now runs from start to end and does not match every printed value.

## 2. What the authors published
The paper and slides. Places searched on 22 December 2026:

- arXiv: one version. Its source files hold the text and the figure images, and no code.
- Both authors' web pages: links to the paper and the slides. No code. The copy there is the same file as the one of the
  Centre for the Governance of AI, and it says the same about the simulation.
- The slides (46 pages, 22 March 2024): no solution method, savings rule or mixture weight.
- NBER, GitHub, OSF, Zenodo, DataCite and Hugging Face: nothing of the authors for this paper beyond the paper itself.
- Harvard Dataverse and openICPSR: not looked at. Both answered with a server error, again at the second check. SSRN was
  not opened.

## 3. What was improved
- `code/model.py` holds the equations: production in the two regions, wages, the return on capital and the automation paths.
- `code/fig8.py` solves the household's problem and simulates business as usual, baseline AGI and aggressive AGI. Two
  switches run a constant savings rate and the mixed scenario.
- `code/checks.py` tests the code and compares the results with the paper.
- `MODEL.md` lists each equation with its page.

## 4. How it was checked
The implementing agent ran the checks in `output/checks.txt`. A second agent ran everything again: all 17 output files came
back identical. It also solved the model with its own code and compared the runs with the paper's figure (`second-check/`).

| Printed in the paper | Printed | This work | Result |
|---|---|---|---|
| (a) business as usual, output growth, years 0 to 30 | approximately 2% | 1.62% | agrees when rounded |
| (b) baseline AGI, output growth after the collapse | 18% | 18.03% | agrees |
| (c) aggressive AGI, year of the wage collapse | about 3 | 3.58 | misses (rounds to 4) |
| (d) mixed scenario, year of the return to region 1 | around 9 | no value claimed | not reproduced: the paper does not print the weight |
| Initial labor share | 66% | 65.7% | agrees |

- The match rule, that each value rounds to the printed one, was fixed before the first run. The result is reported as it came out.
- The 18 percent follows from the paper's equation (15), and any correct code returns it. It is a weak test. It is a
  continuous rate, which is 19.8 percent a year when compounded once a year.
- The 1.62 percent is well below 2 percent. The output drawn in the paper's panel (a) also grows at 1.62 percent. Growth
  reaches 2 percent only in the long run (1.95 percent over years 200 to 300).
- Tests of the code: all pass. A second solution method gives the same paths. Halving the solver's tolerance changes nothing.
  Every path stays inside the bounds of Proposition 5.
- One test failed on the first run. It asked for 2.0 percent growth by years 200 to 300. The slow convergence is a
  property of the model, so the test was rewritten to look at later years. No result changed. The second check supports the
  new test: the distance from 2 percent shrinks by the factor 0.37 per century, the rate at which unautomated tasks vanish.
  This holds with a horizon of 1,000 and of 1,500 years.
- The second solution, written without the first one's code, gives the same collapse years: 3.58 in (c) and 18.61 in (b).

**Why (c) misses.** The second check found no error in the code. It read the curves off the image files the authors posted
with the paper on arXiv. This was done after the runs, and no choice was changed because of it.

- In the paper's own panel (c) the wage reaches its floor in year 3.6. The text's "about 3" is looser than its figure.
- The runs follow the drawn curves. The median gap in output is under 0.1 percent in (a), 0.3 percent in (b) and 2.3 percent
  in (c). With a plain time step of 0.1 year the gap in (c) falls to 0.4 percent, so most of it comes from the step size.
- Counting time otherwise does not explain the miss. The drawn axis starts at year 0, as ours does. With yearly periods the
  collapse falls in year 4.
- An initial capital of 4.19 gives 3.49, which rounds to 3. The paper prints 4.6, and 4.6 is kept.
- A constant savings rate of 0.3 gives 3.07, but then growth after the collapse would settle at 5 percent and not at 18.
  The rate of 0.56, which gives 18 percent, is far from the drawn curves.

## 5. What it does not do
- It does not reproduce the mixed scenario, panel (d). The paper does not print its weight, so no result is claimed. The code
  runs a range of weights. The text's return "around year 9" needs a weight between 0.85 and 0.90. The drawn panel fits a
  weight of 0.80 (median gap in output 0.6 percent), and there the return comes in year 6.4. So the text and the figure
  disagree. In the figure the wage bill passes 1 in year 8.8, which may be what the text means.
- It does not cover the extensions of section 4 (Figures 9 to 13).
- It does not test the parameters. They are taken as printed. The paper calls the first five standard and cites no source.
- It is not the authors' code, and the authors have not confirmed the choices below.

## 6. Choices the paper does not state
All are in `out/choices.tsv`, and one added by the second check is in `out/choices-second-check.tsv`. The ones that matter:

- **Savings.** Households save optimally (the paper's Euler equation). With a constant savings rate of 0.56, growth in (a)
  is 2.58 percent and the collapse in (c) comes in year 3.78.
- **Utility.** Constant relative risk aversion of 2.
- **Solution.** A search on consumption in year 0, with an exact end condition once automation is full.
- **Collapse year.** The first year the wage equals its floor of 0.5.
- **Growth.** The change in the log of output per year: years 0 to 30 in (a), years 25 to 30 in (b).
- **Mixed scenario.** Full automation of its fast part in 5 years. No weight is chosen.

## 7. How to get the data
None is needed. The parameters are in Table 2 of the paper (p. 23) and the automation rate is on p. 25.

## 8. How to run it
Python 3.11 with the packages of `requirements.txt` (numpy 1.26.4, scipy 1.13.1, matplotlib 3.10.0, pillow 11.0.0).

From the folder `improved/`:

```
pip install -r requirements.txt
python3 code/fig8.py
python3 code/checks.py
python3 second-check/independent.py
```

Each takes seconds. No input file is needed. `README.md` lists the switches. The last comparison of the second check,
`second-check/against_figure.py`, needs the images of Figure 8 from the authors' arXiv source files. They are not in this
repository, and the script stops with a message that says where to get them.

## 9. Files
There is no folder of original materials: the authors published no code or data. In `improved/`: `README.md`;
`requirements.txt`; `MODEL.md`, the equations with their pages; `code/`, the programs; `output/`, the simulated paths,
values, panels and checks; `out/`, the choices and the first run as it came out; `second-check/`, the second solution, the
comparison with the figure and its results.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
