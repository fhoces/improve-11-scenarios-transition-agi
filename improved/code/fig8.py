"""Simulates the scenarios of Figure 8.
   python3 code/fig8.py                     main run: Euler equation, panels a, b, c
   python3 code/fig8.py --savings constant  switch: constant savings rate 0.56
   python3 code/fig8.py --mixed [--mix-T 5] panel d over a grid of weights (the paper prints no weight)
"""
import argparse, csv, os, sys
import numpy as np
from scipy.integrate import solve_ivp, solve_bvp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as m

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")
PANELS = {"a": dict(scenario="pareto"), "b": dict(scenario="power", T=20.0), "c": dict(scenario="power", T=5.0)}


def integrate(C0, K0, t0, t1, sc, savings="euler", tol=1e-11, guard=False):
    """Forward path with a stop at each region change and at T. Returns segments, status, region changes."""
    u = lambda t: m.unautomated(t, **sc)
    T = sc.get("T")
    marks = [x for x in ([T] if T else []) if t0 < x < t1] + [t1]
    t, y, segs, changes = t0, np.array([K0, C0], float), [], []
    # sign just after t0 decides the region
    gap = lambda t, K: K * float(u(t)) - (1 - float(u(t))) * m.L
    reg = 1 if gap(t, K0) > 0 else 2
    for end in marks:
        while t < end - 1e-13:
            if reg == 1 and float(u(0.5 * (t + end))) == 0.0:
                reg = 2
            def rhs(s, z, reg=reg):
                Y, w, R = m.prices(z[0], u(s), reg)
                if savings == "constant":
                    return [m.S_INF * Y - m.DELTA * z[0], 0.0]
                return [Y - m.DELTA * z[0] - z[1], z[1] * (R - m.RHO - m.DELTA) / m.ETA]
            ev = [lambda s, z: gap(s, z[0])]
            ev[0].direction = -1 if reg == 1 else 1
            if guard:
                ev.append(lambda s, z: m.prices(z[0], u(s))[2] - (m.RHO + m.DELTA)); ev[1].direction = -1
                ev.append(lambda s, z: z[0] - 0.99 * K0); ev[2].direction = -1
            else:
                ev.append(lambda s, z: z[0] - 1e-3)
            for e in ev:
                e.terminal = True
            sol = solve_ivp(rhs, (t, end), y, method="DOP853", rtol=tol, atol=tol * 1e-2, events=ev, dense_output=True)
            segs.append((t, sol.t[-1], sol.sol, reg))
            t, y = sol.t[-1], sol.y[:, -1]
            if sol.status != 1:
                continue
            if len(sol.t_events[0]):
                reg = 3 - reg
                changes.append((t, reg))
            elif guard:
                return segs, ("low" if len(sol.t_events[1]) else "high"), changes, y
            else:
                return segs, "high", changes, y
    return segs, "end", changes, y


def solve_euler(sc, tol=1e-11, K0=m.K0, t0=0.0, horizon=400.0):
    """Bisection on consumption at t0. Returns consumption and the bracket width left."""
    lo, hi = 1e-6, float(m.prices(K0, m.unautomated(t0, **sc))[0]) * 5
    exact = sc["scenario"] == "power"
    def side(C):
        if exact:                       # exact condition at T: C = (R2 - G2)(K + A L / R2)
            _, st, _, y = integrate(C, K0, t0, sc["T"], sc, tol=tol)
            return "high" if st == "high" or y[1] > (m.R2 - m.G2) * (y[0] + m.A * m.L / m.R2) else "low"
        return integrate(C, K0, t0, t0 + horizon, sc, tol=tol, guard=True)[1]
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid <= lo or mid >= hi:
            break
        s = side(mid)
        if s == "end":
            return mid, hi - lo
        lo, hi = (mid, hi) if s == "low" else (lo, mid)
    return 0.5 * (lo + hi), hi - lo


def path(sc, savings="euler", tol=1e-11, years=30.0, step=0.1, C0=None):
    if savings == "euler" and C0 is None:
        C0, _ = solve_euler(sc, tol)
    segs, st, changes, _ = integrate(C0 or 0.0, m.K0, 0.0, years, sc, savings, tol)
    t = np.round(np.arange(0, years + step / 2, step), 10)
    K, C, reg = np.empty_like(t), np.empty_like(t), np.empty_like(t, int)
    for a, b, f, r in segs:
        k = (t >= a - 1e-12) & (t <= b + 1e-12)
        z = f(np.clip(t[k], a, b)); K[k], C[k], reg[k] = z[0], z[1], r
    u = m.unautomated(t, **sc)
    Y, w, R = m.prices(K, u, reg)
    if savings == "constant":
        C = (1 - m.S_INF) * Y
    return dict(year=t, Phi=1 - u, K=K, C=C, Y=Y, wage_bill=w * m.L, returns_to_capital=R * K, region=reg), changes, C0


def two_point(H, tmax=None):
    """Cross-check for panel (a): two-point solver in detrended logs, with capital growth 0.02 at year H."""
    g = m.LAMBDA_G / (1 - m.SIGMA)
    sc = PANELS["a"]
    def rhs(t, z):
        K, C = np.exp(z[0] + g * t), np.exp(z[1] + g * t)
        Y, w, R = m.prices(K, m.unautomated(t, **sc))
        return np.vstack([(Y - C) / K - m.DELTA - g, (R - m.RHO - m.DELTA) / m.ETA - g])
    def bc(a, b):
        return np.array([a[0] - np.log(m.K0), rhs(np.array([H]), b[:, None])[0, 0]])
    x = np.linspace(0, H, 2001)
    z = np.vstack([np.full_like(x, np.log(m.K0)), np.full_like(x, np.log(1.6))])
    s = solve_bvp(rhs, bc, x, z, tol=1e-9, max_nodes=200000)
    assert s.success, s.message
    def f(t):
        t = np.asarray(t, float); y = s.sol(t)
        K, C = np.exp(y[0] + g * t), np.exp(y[1] + g * t)
        Y, w, R = m.prices(K, m.unautomated(t, **sc))
        return K, C, Y, w, R
    return f


def save(p, name):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(p.keys())
        for row in zip(*p.values()):
            wr.writerow([f"{x:.6g}" if not isinstance(x, (int, np.integer)) else int(x) for x in row])


def growth(p, a, b):
    i, j = [int(np.argmin(abs(p["year"] - x))) for x in (a, b)]
    return np.log(p["Y"][j] / p["Y"][i]) / (b - a)


def draw(ps, name, titles):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(ps)
    fig, ax = plt.subplots(2, n, figsize=(4 * n, 6), height_ratios=[3, 1], squeeze=False, layout="constrained")
    for k, (p, ti) in enumerate(zip(ps, titles)):
        y, a, b = p["year"], ax[0, k], ax[1, k]
        a.plot(y, p["Y"], color="blue", label="Output")
        a.fill_between(y, p["wage_bill"], p["Y"], color="red", alpha=.2, label="Returns to capital")
        a.fill_between(y, 1e-9, p["wage_bill"], color="green", alpha=.2, label="Wage bill")
        a.set(yscale="log", title=ti, xlabel="Year", ylim=(p["wage_bill"].min() * .9, p["Y"].max() * 1.15))
        u = 1 - p["Phi"]; q = u > 1e-3
        b.plot(y[q], u[q], color="blue"); b.set(yscale="log", xlabel="Year", xlim=a.get_xlim())
        a.grid(alpha=.4); b.grid(alpha=.4)
    ax[0, 0].legend(fontsize=8); ax[0, 0].set_ylabel("Output"); ax[1, 0].set_ylabel("Unautomated tasks")
    fig.savefig(os.path.join(OUT, name), dpi=130); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--savings", choices=["euler", "constant"], default="euler")
    ap.add_argument("--mixed", action="store_true"); ap.add_argument("--mix-T", type=float, default=5.0)
    o = ap.parse_args(); os.makedirs(OUT, exist_ok=True)
    tag = "" if o.savings == "euler" else "constant_s_"
    if o.mixed:
        return mixed(o)
    ps, lines = [], []
    for k, sc in PANELS.items():
        p, ch, C0 = path(sc, o.savings); ps.append(p); save(p, f"fig8_{tag}{k}.csv")
        first = [t for t, r in ch if r == 2]
        lines.append([k, f"{p['C'][0]:.6f}", f"{growth(p, 0, 30):.5f}", f"{growth(p, 25, 30):.5f}",
                      f"{first[0]:.3f}" if first else "never", f"{p['Y'][-1]:.4f}"])
    with open(os.path.join(OUT, f"values_{tag or 'euler_'}abc.tsv"), "w") as f:
        f.write("panel\tconsumption_year0\toutput_growth_0_30\toutput_growth_25_30\tyear_wage_reaches_A\toutput_year30\n")
        for l in lines:
            f.write("\t".join(l) + "\n"); print("\t".join(l))
    draw(ps, f"fig8_{tag}abc.png", ["(a) Business as usual", "(b) Baseline AGI", "(c) Aggressive AGI"])


def mixed(o):
    """Panel (d) over a grid of weights. No weight is chosen: the paper prints none."""
    show, rows = [], []
    for w in np.round(np.arange(0.50, 0.951, 0.05), 2):
        sc = dict(scenario="mixed", T=o.mix_T, weight=float(w))
        p, ch, C0 = path(sc, o.savings)
        enter = next((t for t, r in ch if r == 2), None)
        back = next((t for t, r in ch if r == 1), None)
        pas = next((float(t) for t, x in zip(p["year"], p["wage_bill"]) if back and t > back and x >= p["wage_bill"][0]), None)
        rows.append([w, enter, back, pas, p["Y"][-1]])
        if w in (0.6, 0.7, 0.8, 0.9):
            show.append((w, p))
    name = f"fig8_mixed_T{o.mix_T:g}" + ("" if o.savings == "euler" else "_constant_s")
    with open(os.path.join(OUT, name + ".tsv"), "w") as f:
        f.write("weight\tyear_enters_region2\tyear_returns_to_region1\tyear_wage_bill_passes_year0_level\toutput_year30\n")
        for r in rows:
            l = "\t".join("none by year 30" if x is None else f"{x:.2f}" for x in r); f.write(l + "\n"); print(l)
    draw([p for _, p in show], name + ".png", [f"(d) Mixed, weight {w:g}" for w, _ in show])


if __name__ == "__main__":
    main()
