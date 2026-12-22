"""Second check, part 2. Compares the runs with the curves the authors drew in Figure 8.
The four images are in the source files of arXiv 2403.12107v1. They are the authors' work and are not in this repository.
python3 second-check/against_figure.py <folder with the images>"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
import fig8 as f
import model as m
from scipy.optimize import brentq

# file, pixel columns of years 0 and 30, two labelled ticks of the vertical axis (pixel row, value)
AX = dict(a=("Y_w_traditional.png", 402, 1663, (306, 3), (899, 2)), b=("Y_w_baseline_AGI.png", 332, 1661, (170, 100), (1255, 1)),
          c=("Y_w_aggressive_AGI.png", 332, 1661, (404, 100), (1286, 1)), d=("Y_w_mix.png", 364, 1662, (572, 10), (1217, 1)))


NEEDED = [v[0] for v in AX.values()]
if len(sys.argv) < 2 or not all(os.path.isfile(os.path.join(sys.argv[1], n)) for n in NEEDED):
    sys.exit("This check needs the four images of Figure 8 (" + ", ".join(NEEDED) + ") from the source files of arXiv 2403.12107v1\n"
             "(https://arxiv.org/e-print/2403.12107v1, a tar file). They are the authors' work and are not in this repository.\n"
             "Put them in one folder and run: python3 second-check/against_figure.py <folder>")


def read(k):
    n, x0, x1, (p1, v1), (p2, v2) = AX[k]
    im = np.asarray(Image.open(os.path.join(sys.argv[1], n)).convert("RGB")).astype(int)[:1476]
    assert im.shape[1] == 1752
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    row = np.arange(len(im))[:, None]
    blue = (b > 200) & (r < 60) & (g < 60) & (row > 31)
    green, red = (g - r > 15) & (g > 180) & (row > 300), (r - g > 40) & (r > 200) & (row > 300)   # below the legend
    val = lambda y: np.exp(np.log(v1) + (y - p1) * (np.log(v2) - np.log(v1)) / (p2 - p1))
    out = []
    for x in range(x0 + 3, x1 - 5):
        if min(abs(x - (x0 + (x1 - x0) * j / 6)) for j in range(7)) < 8:
            continue                                                                                # grid lines
        y = np.flatnonzero(blue[:, x]); y = y[y > 200] if (x - x0) / (x1 - x0) < .4 else y        # legend line
        u, l = np.flatnonzero(red[:, x]), np.flatnonzero(green[:, x])
        if len(y) and len(u) and len(l):
            out.append(((x - x0) / (x1 - x0) * 30, val(y.mean()), val((u.max() + l.min()) / 2)))
    return np.array(out).T


def explicit_step(T, h=.1):
    """The main run solved with a plain explicit step of 0.1 year, for years 0 to 30."""
    N = int(round(T / h))
    def fwd(C):
        K, o = m.K0, []
        for i in range(N + 1):
            Y, w, R = [float(x) for x in m.prices(K, (1 - m.PHI0) * max(0, 1 - i / N))]
            o.append((i * h, K, C, Y, w))
            if K < .1:
                return o, 1.
            K, C = K + h * (Y - m.DELTA * K - C), C * (1 + h * (R - m.RHO - m.DELTA) / m.ETA)
        return o, o[-1][2] - .22 * (o[-1][1] + 1.25)
    o = fwd(brentq(lambda c: fwd(c)[1], 1., 1.9, xtol=1e-14))[0]
    W = o[-1][1] + 1.25
    o += [(T + h * j, 0, 0, .5 * (W * 1.018**j - .25), .5) for j in range(1, int(30 / h) - N + 1)]
    return np.array(o).T


def gap(t, Y, W, yr, y, w):
    q = lambda a, b: "%.1f and %.1f" % tuple(100 * np.percentile(abs(np.interp(t, yr, a) / b - 1), [50, 99]))
    return f"output {q(y, Y)}, wage bill {q(w, W)}"


print("Gap to the drawn curve in percent, median and 99th percentile over the pixel columns")
for k in "abc":
    t, Y, W = read(k)
    for s in ("euler", "constant"):
        p = f.path(f.PANELS[k], s)[0]
        print(f"  ({k}) {s:9s}", gap(t, Y, W, p["year"], p["Y"], p["wage_bill"]))
    if k != "a":
        e = explicit_step(f.PANELS[k]["T"])
        print(f"  ({k}) euler, plain step of 0.1 year ", gap(t, Y, W, e[0], e[3], e[4]), f"; collapse {e[0][e[4] <= .5 + 1e-9][0]:.1f}")
        print(f"  ({k}) drawn wage bill first on its floor in year {t[W <= .5 * 1.01][0]:.2f}")
    else:
        print(f"  (a) growth of the drawn output, year {t[0]:.1f} to {t[-1]:.1f}: {100 * np.log(Y[-1] / Y[0]) / (t[-1] - t[0]):.2f} percent")
t, Y, W = read("d")
for w in (.75, .8, .85, .9):
    p, ch, _ = f.path(dict(scenario="mixed", T=5., weight=w))
    print(f"  (d) weight {w}", gap(t, Y, W, p["year"], p["Y"], p["wage_bill"]), "; in region 2 from year %.2f to %.2f" % (ch[0][0], ch[1][0]))
fl = t[W <= .5 * 1.01]
print(f"  (d) drawn wage bill on its floor from year {fl[0]:.2f} to {fl[-1]:.2f}, passes 1 in year {t[(t > 7) & (W >= 1)][0]:.2f}")
print("Panel (a), long run: distance of output growth from 0.02, per century, and its ratio to the century before")
for H in (1000, 1500):
    A = f.two_point(H)
    d = [.02 - float(np.log(A(y + 100)[2] / A(y)[2]) / 100) for y in range(200, 800, 100)]
    print(f"  horizon {H}:", " ".join(f"{x:.6f}" for x in d), "| ratios", " ".join(f"{b / a:.3f}" for a, b in zip(d, d[1:])), "| 1 - Phi falls by", round(float(np.exp(-1)), 3))
