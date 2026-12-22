"""Second check, part 1. A solution of the model that shares no line with code/, and what could move the collapse year.
Backward integration from full automation; the firm's choice of labor in automated tasks is solved, not read from the
region rule; the return on capital is a numerical derivative of output. python3 second-check/independent.py"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

RHO, ETA, DL, A, L, F0, K0 = .04, 2, .1, .5, 1, .608, 4.6


def output(K, P):
    if P >= 1:
        return A * (K + L)
    x = max(0., P * (K + L) - K)          # labor moved into automated tasks until all tasks get the same input
    return A / (P**2 / (K + x) + (1 - P)**2 / (L - x))


def ret(K, P):
    h = 1e-5 * K
    return (output(K + h, P) - output(K - h, P)) / (2 * h)


def share(T):
    return lambda t: F0 + (1 - F0) * min(t / T, 1)


def collapse(T, K0=K0, eta=ETA, rho=RHO):
    """First year labor and capital are perfect substitutes; also consumption in year 0."""
    P, gc, r = share(T), (A - rho - DL) / eta, A - DL
    f = lambda t, z: [output(z[0], P(t)) - DL * z[0] - z[1], z[1] * (ret(z[0], P(t)) - rho - DL) / eta]
    back = lambda KT: solve_ivp(f, (T, 0), [KT, (r - gc) * (KT + A * L / r)], rtol=1e-9, atol=1e-11,
                                dense_output=True, max_step=.05)
    s = back(brentq(lambda k: back(k).y[0, -1] - K0, K0 * .9, K0 * 12, xtol=1e-10))
    g = lambda t: s.sol(t)[0] * (1 - P(t)) - P(t) * L
    ts = np.linspace(0, T - 1e-9, 4001)
    i = np.flatnonzero(np.array([g(t) for t in ts]) <= 0)[0]
    return brentq(g, ts[i - 1], ts[i]), s.y[1, -1]


def constant_saving(s, T=5):
    P = share(T)
    ev = lambda t, z: z[0] * (1 - P(t)) - P(t)
    ev.terminal = True
    return solve_ivp(lambda t, z: [s * output(z[0], P(t)) - DL * z[0]], (0, T), [K0], events=ev, rtol=1e-10, atol=1e-12).t[-1]


def yearly(T=5):
    """Periods of one year: first period in region 2. Consumption in year 0 by bisection, end condition as after full automation."""
    P, b = share(T), 1 / (1 + RHO)
    g = (b * (1 + A - DL))**(1 / ETA)                    # growth factor of consumption once automation is full
    def fwd(C):
        K, o = K0, []
        for t in range(T + 1):
            o.append((t, K, C))
            K = (1 - DL) * K + output(K, P(t)) - C
            if K < .1:
                return o, 1.
            C *= (b * (1 + ret(K, P(t + 1)) - DL))**(1 / ETA)
        t, k, c = o[-1]
        return o, c - (1 + A - DL - g) * (k + A * L / (A - DL))
    o = fwd(brentq(lambda c: fwd(c)[1], .8, 2.0, xtol=1e-13))[0]
    return next(t for t, K, C in o if K * (1 - P(t)) <= P(t) * L), o


if __name__ == "__main__":
    print("Own solution: year of the collapse and consumption in year 0")
    for T in (20, 5):
        print("  T = %d: %.3f, %.5f" % ((T,) + collapse(T)))
    print("What moves the collapse year of panel (c) (parameters as printed unless named)")
    P = share(5)
    print("  capital held at 4.6: %.2f" % brentq(lambda t: K0 * (1 - P(t)) - P(t), 0, 4.999))
    for k in (4.19, 5.07):
        print(f"  initial capital {k}: {collapse(5, K0=k)[0]:.2f}")
    for e in (1.0001, 1.5, 3, 5):
        print(f"  risk aversion {e:g}: {collapse(5, eta=e)[0]:.2f}")
    for s in (.2, .3, .4, .5, .56):
        print(f"  constant savings rate {s}: {constant_saving(s):.2f}")
    print(f"  full automation in year 4 instead of 5: {collapse(4)[0]:.2f}")
    y, o = yearly()
    print(f"  periods of one year: first period on the wage floor is year {y}; capital by year", " ".join(f"{K:.2f}" for t, K, C in o))
    print("  long-run growth with a constant savings rate of 0.3: %.2f" % (.3 * A - DL))
