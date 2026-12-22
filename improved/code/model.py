"""The model of Korinek and Suh (2024), sections 2.3, 3.1 and 3.2. See MODEL.md for the pages."""
import numpy as np

# Table 2, p. 23, and p. 25 (lambda g)
RHO, ETA, DELTA, SIGMA, A, L, PHI0, K0 = 0.04, 2.0, 0.1, 0.5, 0.5, 1.0, 0.608, 4.6
LAMBDA_G = 0.01
G2 = (A - RHO - DELTA) / ETA                              # equation (15)
S_INF = (A - RHO - DELTA + ETA * DELTA) / (A * ETA)       # long-run savings rate, p. 18
R2 = A - DELTA                                            # net return in region 2
E = (SIGMA - 1) / SIGMA


def unautomated(t, scenario, T=None, weight=None):
    """1 - Phi at time t (section 3.1)."""
    t = np.asarray(t, float)
    pareto = (1 - PHI0) * np.exp(-LAMBDA_G * t)
    if scenario == "pareto":
        return pareto
    power = (1 - PHI0) * np.maximum(0.0, 1 - t / T)
    if scenario == "power":
        return power
    if scenario == "mixed":
        return weight * power + (1 - weight) * pareto
    raise ValueError(scenario)


def region(K, u):
    """1 when K/L > Phi/(1 - Phi), else 2 (equation 8). u = 1 - Phi."""
    return np.where(K * u > (1 - u) * L, 1, 2)


def prices(K, u, reg=None):
    """Output, wage, return on capital: equations (4) to (7)."""
    K, u = np.asarray(K, float), np.asarray(u, float)
    reg = region(K, u) if reg is None else reg
    phi = 1 - u
    uu = np.where(u > 0, u, 1e-300)
    Y1 = A * (K**E * phi**(1 / SIGMA) + L**E * uu**(1 / SIGMA))**(1 / E)
    w1 = A**E * Y1**(1 / SIGMA) * L**(-1 / SIGMA) * u**(1 / SIGMA)
    R1 = A**E * Y1**(1 / SIGMA) * K**(-1 / SIGMA) * phi**(1 / SIGMA)
    one = np.asarray(reg) == 1
    return np.where(one, Y1, A * (K + L)), np.where(one, w1, A), np.where(one, R1, A)


def capital_upper(u):
    """Upper bound of capital, equation (16); infinite when no solution exists."""
    phi, R = 1 - np.asarray(u, float), RHO + DELTA
    d = R**(SIGMA - 1) - A**(SIGMA - 1) * phi
    with np.errstate(all="ignore"):
        K = A**SIGMA * L * (1 - phi)**(1 / (SIGMA - 1)) * phi / d**(SIGMA / (SIGMA - 1))
    return np.where((phi < 1) & (d > 0), K, np.inf)
