# The model of Figure 8, equation by equation

Source: Korinek and Suh, "Scenarios for the Transition to AGI", NBER Working Paper 32255, March 2024. Page numbers are
the printed ones (PDF page minus 1). Every line was read on the rendered page on 22 December 2026.

| Piece | Equation | Page |
|---|---|---|
| Region threshold | (3): Phi(I-hat) = (K/L) / (1 + K/L). (8): region 1 when K/L > kappa = Phi/(1 - Phi), region 2 when K/L <= kappa | 10, 11 |
| Output, region 1 | (4): Y = A [K^((s-1)/s) Phi^(1/s) + L^((s-1)/s) (1-Phi)^(1/s)]^(s/(s-1)), s = sigma | 10 |
| Return, region 1 | (6): R = A^((s-1)/s) Y^(1/s) K^(-1/s) Phi^(1/s) | 11 |
| Wage, region 1 | (7): w = A^((s-1)/s) Y^(1/s) L^(-1/s) (1-Phi)^(1/s) | 11 |
| Region 2 | (5): Y = A (K + L), w = R = A | 10 |
| Household | (12): maximize the integral of exp(-rho t) u(C) | 18 |
| Capital | (13): dK/dt = Y - delta K - C | 18 |
| Euler equation | (14): (dC/dt)/C = (R - rho - delta) / eta | 18 |
| Growth in region 2 | (15): (A - rho - delta) / eta | 18 |
| Long-run savings rate | s = (A - rho - delta + eta delta) / (A eta) | 18 |
| Upper bound of capital | (16) | 19 |
| Automation index | I = I0 exp(g t) | 17 |
| Business as usual | Phi(i) = 1 - exp(-lambda log i), so 1 - Phi falls at rate lambda g; lambda g = 0.01 | 17, 25 |
| Two AGI cases | Phi(i) = 1 - (1 - log i / log Imax)^beta, beta = 1, Imax = I0 exp(g T), T = 20 or 5; Phi = 1 after T | 17 |
| Mixed case | Phi = omega [power function] + (1 - omega) [Pareto]; omega not printed | 17 |
| Long run, business as usual | Proposition 7, case 3: growth lambda g / (1 - sigma) when lambda g <= (1 - sigma)(A - rho - delta)/eta | 22 |

Table 2 (p. 23): rho 0.04, eta 2, delta 0.1, sigma 0.5, A 0.5, L 1, Phi0 0.608, K0 4.6.

## What follows from these lines (our derivations)

- With beta = 1 and log I = log I0 + g t: 1 - Phi = g (T - t) / (log I0 + g T). It is a straight line in t that is 0 at
  T, so 1 - Phi = (1 - Phi0)(1 - t/T). Only Phi0 and T are needed.
- Business as usual: 1 - Phi = (1 - Phi0) exp(-0.01 t).
- After T, in the two AGI cases, dK/dt = (A - delta) K + A L - C. With C growing at g_C = 0.18 and r = A - delta = 0.4, the
  only path that is neither explosive nor runs capital down is C = (r - g_C)(K + A L / r) = 0.22 (K + 1.25).
- The long-run savings rate is 0.56.
- Mixed case. The formula as printed uses one index for both parts. Phi0 = 0.608 for the Pareto part alone needs
  lambda log I0 = 0.936. For the power part alone it needs log I0 = 1.551 g T, that is lambda log I0 = 0.078 with T = 5
  and 0.310 with T = 20 when lambda g = 0.01. So the two parts cannot share one index and both start at 0.608. We give
  each part its own path: 1 - Phi = 0.392 [omega max(0, 1 - t/T) + (1 - omega) exp(-0.01 t)].
