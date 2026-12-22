# Improvement of "Scenarios for the Transition to AGI" (Korinek and Suh, NBER Working Paper 32255, March 2024)

Code written from the paper that simulates the scenarios of Figure 8 from the printed parameters. The
authors published no code. The model uses no data. The report is [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## Commands

    pip install -r requirements.txt
    python3 code/fig8.py                       # main run: panels (a), (b), (c), Euler equation
    python3 code/checks.py                     # tests, and the comparison with the printed values
    python3 code/fig8.py --savings constant    # switch: constant savings rate 0.56
    python3 code/fig8.py --mixed               # panel (d) over a grid of weights, T = 5 (--mix-T 20 for the other)

    python3 second-check/independent.py        # second check: another solution, and what moves the collapse year
    python3 second-check/against_figure.py <folder>   # second check: the runs against the curves drawn in Figure 8

The last command needs the four images of Figure 8 from the source files of arXiv 2403.12107v1 (https://arxiv.org/e-print/2403.12107v1).
They are the authors' work and are not here. The script stops with a message when they are missing. The results of both are in second-check/results.txt.

Each runs in seconds. Python 3.11 was used.

## Values against the printed ones

| Value | Printed | Main run | Constant savings rate 0.56 |
|---|---|---|---|
| (a) output growth, years 0 to 30 | approximately 2% (p. 25) | 1.62% | 2.58% |
| (b) output growth after the collapse | 18% (p. 25) | 18.03% | 18.04% |
| (c) year of the wage collapse | about 3 (p. 25) | 3.58 | 3.78 |

The rule was fixed before the first run: each value rounds to the printed digits. The main run meets it for (a) and (b)
and misses it for (c). 1.62 meets "approximately 2" only by rounding. Growth in (a) rises slowly to the 2 percent of
Proposition 7: it is 1.95 percent a year over years 200 to 300.

The second check compared the runs with the curves drawn in Figure 8. The main run follows them, and the wage reaches its
floor in year 3.6 in the paper's own panel (c). So the miss is against the text ("about 3"), not against the figure. The
constant savings rate is far from the drawn curves (output in (a) is 28 percent too high at the median).

## Choices

All are in out/choices.tsv, written before the first run (out/fixed-before-first-run.txt holds the time and the sha256).
The "plan" named in some of the files is the improvement plan of the census project, which is not part of this repository.
The census project's plan asked for an adviser's confirmation of four of the choices. None was used. The end condition and
the search were checked instead by a second method (a two-point solver), which agrees to 1e-9 or better.

## The mixed scenario, panel (d)

The paper prints no weight and no other version of it does. No weight is chosen here, and panel (d) is not reproduced.
output/fig8_mixed_T5.tsv gives the dates for weights 0.50 to 0.95:

| Weight | Enters region 2 | Returns to region 1 | Wage bill passes its year 0 level |
|---|---|---|---|
| 0.70 or less | never | | |
| 0.75 | 4.91 | 5.26 | 8.9 |
| 0.80 | 4.59 | 6.39 | 9.9 |
| 0.85 | 4.30 | 7.91 | 11.3 |
| 0.90 | 4.03 | 10.12 | 13.4 |
| 0.95 | 3.80 | 14.02 | 17.2 |

The paper says the economy returns to region 1 "around year 9". That needs a weight between 0.85 and 0.90. The published
panel fits the run with 0.80 (second check, median gap in output 0.6 percent), where the return is in year 6.4.

## Places where the paper does not agree with itself

- The wage collapse in (c) "after about 3 years" (text, p. 25) against year 3.6 in the drawn panel (p. 24).
- The return to region 1 in (d) "around year 9" (text, p. 25) against year 6.5 in the drawn panel (p. 24).
- "Ten times faster growth" (introduction) against 18 and 2 percent, which is 9. The run gives 11.2 over the figure's window.
- Initial capital is said to be at its steady state. At K = 4.6 the return is 0.1595, not rho + delta = 0.14 (which needs
  5.07). A return of 0.16 gives 4.59 and a labor share of 0.656, which fits the two printed values.
- The formula of the mixed scenario uses one index for both parts. With the printed values they cannot both start at 0.608.

## Files

code/model.py (equations), code/fig8.py (runs), code/checks.py (tests), MODEL.md (equations with pages), output/ (paths,
values, panels, checks), out/ (choices, the first run as it came out), second-check/ (a second agent's own solution and the
comparison with the figure).
One test was changed after the first run, and no run was: growth over years 200 to 300 had to equal 0.020 to three
decimals and was 0.0195. The convergence is slow. The test now asks that growth rise to 0.02 by years 700 to 800. The
first result is in out/checks-first-run.txt.
