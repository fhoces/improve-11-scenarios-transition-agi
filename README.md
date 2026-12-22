# Improvement of "Scenarios for the Transition to AGI" (Korinek and Suh, NBER Working Paper 32255, March 2024)

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper by
the census project, that simulates the scenarios of Figure 8 from the parameters printed in the paper, with tests and a second check. Everything is
in `improved/`. It holds none of the authors' materials and no input data, because the model needs none. The code runs from start to end. It
returns two of the three printed values compared and misses the third: the wage collapse of the aggressive scenario comes in year 3.58, where the
text says "about 3".

## Where to get the original materials

- **The paper**: NBER Working Paper 32255, https://www.nber.org/papers/w32255 (also arXiv 2403.12107, https://arxiv.org/abs/2403.12107). The authors
  published no code and no data for it. Section 2 of the report lists the places searched.
- **Inputs**: none. The parameters are printed in Table 2 of the paper (p. 23) and the automation rate on p. 25.
- **Figure 8 images** (only for the comparison with the drawn curves, `improved/second-check/against_figure.py`): the source files of arXiv
  2403.12107v1, https://arxiv.org/e-print/2403.12107v1. They are the authors' work and are not in this repository. The other commands do not need them.

## Running

Python 3.11 with the packages of `improved/requirements.txt`. From `improved/`:

    pip install -r requirements.txt
    python3 code/fig8.py                  # main run: panels (a), (b), (c)
    python3 code/checks.py                # tests, and the comparison with the printed values
    python3 second-check/independent.py   # second check: another solution of the model

Each takes seconds. The switches are in `improved/README.md`.
