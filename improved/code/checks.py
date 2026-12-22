"""Tests of the model and of the runs. Writes output/checks.txt. python3 code/checks.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.integrate import solve_bvp
from scipy.optimize import brentq
import model as m, fig8 as f
out, bad = [], 0
def ck(name, ok, val=""):
    global bad
    bad += not ok
    out.append(f"{'passed' if ok else 'FAILED'}  {name}  {val}"); print(out[-1])
def note(s): out.append("note    " + s); print(out[-1])

# model.py
u0 = 1 - m.PHI0
Y, w, R = [float(x) for x in m.prices(m.K0, u0)]
ck("year 0: output 2.137, labor share 0.657, return 0.1595", abs(Y-2.137)<5e-4 and abs(w/Y-.657)<5e-4 and abs(R-.1595)<5e-5, f"{Y:.4f} {w/Y:.4f} {R:.4f}")
ck("labor share rounds to the printed 66 percent", round(100*w/Y)==66)
ck("wage bill plus returns to capital equals output", abs(w+R*m.K0-Y)<1e-12)
K = m.PHI0/u0
a, b = m.prices(K, u0, 1), m.prices(K, u0, 2)
ck("output, wage and return are continuous at the region boundary", max(abs(float(x-y)) for x,y in zip(a,b))<1e-12)
ck("wage in region 2 is 0.5", float(m.prices(2.0, .1)[1])==.5)
ck("1 - Phi in year 30 of panel a is 0.290", abs(float(m.unautomated(30,"pareto"))-.290)<5e-4)
ck("full automation in year 20 (b) and 5 (c), not before", all(float(m.unautomated(T,"power",T))==0 and float(m.unautomated(T-.01,"power",T))>0 for T in (20,5)))
ck("equation (15) gives 0.18 and the long-run savings rate is 0.56", abs(m.G2-.18)<1e-12 and abs(m.S_INF-.56)<1e-12)
ck("business as usual is case 3 of Proposition 7, growth 0.02", m.LAMBDA_G<=m.G2*(1-m.SIGMA) and abs(m.LAMBDA_G/(1-m.SIGMA)-.02)<1e-12, f"thresholds {m.G2*(1-m.SIGMA):.2f} and {m.G2:.2f}")
Ku = float(m.capital_upper(u0))
ck("equation (16) returns R = rho + delta", abs(float(m.prices(Ku,u0)[2])-.14)<1e-9, f"K+ = {Ku:.3f}")
for r in (.14,.16,.18):
    k = brentq(lambda x: float(m.prices(x,u0)[2])-r, 1.6, 50); y,ww,_=m.prices(k,u0)
    note(f"initial capital with return {r}: K = {k:.3f}, labor share {float(ww/y):.3f} (printed: 4.6 and 66 percent)")

# runs
def low(T): return brentq(lambda t: float(m.K0*m.unautomated(t,"power",T)-(1-m.unautomated(t,"power",T))), 0, T-1e-9)
P = {}
for k, sc in f.PANELS.items():
    P[k] = f.path(sc)
    p, ch, C0 = P[k]; u = 1-p["Phi"]
    lo = m.prices(m.K0, u)
    ck(f"({k}) capital, output and wage at or above the fixed-capital path", (p["K"]>=m.K0-1e-9).all() and (p["Y"]>=lo[0]-1e-9).all() and (p["wage_bill"]>=lo[1]-1e-9).all())
    ck(f"({k}) capital at or below equation (16)", (p["K"]<=m.capital_upper(u)*(1+1e-9)).all())
    q, ch2, _ = f.path(sc, tol=5e-12)
    ck(f"({k}) halving the tolerance moves nothing", max(np.max(abs(q[z]/p[z]-1)) for z in ("K","C","Y"))<1e-5 and all(abs(x[0]-y[0])<1e-4 for x,y in zip(ch,ch2)), f"largest relative change {max(np.max(abs(q[z]/p[z]-1)) for z in ('K','C','Y')):.1e}")
    t, h = p["year"], 1e-3
for k, T in (("b",20.),("c",5.)):
    p, ch, C0 = P[k]
    j = int(round(T*10)); KT, CT = p["K"][j], p["C"][j]
    ck(f"({k}) end condition at year {T:g}", abs(CT/(.22*(KT+1.25))-1)<1e-6, f"{CT/(.22*(KT+1.25))-1:.1e}")
    W = (KT+1.25)*np.exp(.18*(p["year"][j:]-T))-1.25
    ck(f"({k}) capital after T equals the closed form", np.max(abs(p["K"][j:]/W-1))<1e-5, f"{np.max(abs(p['K'][j:]/W-1)):.1e}")
    g = f.growth(p, T+5, 30)
    ck(f"({k}) output growth from year {T+5:g} to 30 is 0.18 to two decimals", round(g,2)==.18, f"{g:.4f}")
    e = [t for t,r in ch if r==2][0]
    ck(f"({k}) region 2 no earlier than with capital fixed", e>=low(T)-1e-6, f"{e:.3f} against {low(T):.3f}")
    s = 1-p["C"][-1]/p["Y"][-1]
    note(f"({k}) savings rate in year 30: {s:.3f}; long-run value 0.56")
# panel a: second method
A2, A4 = f.two_point(200), f.two_point(400)
t = P["a"][0]["year"]
ck("(a) two-point solver, horizon 200 against 400, years 0 to 30", np.max(abs(A2(t)[2]/A4(t)[2]-1))<1e-6, f"{np.max(abs(A2(t)[2]/A4(t)[2]-1)):.1e}")
ck("(a) bisection against the two-point solver, years 0 to 30", max(np.max(abs(P['a'][0][z]/A4(t)[i]-1)) for i,z in ((0,'K'),(1,'C'),(2,'Y')))<1e-5, f"{np.max(abs(P['a'][0]['K']/A4(t)[0]-1)):.1e}")
A8 = f.two_point(1000)
gs = [float(np.log(A8(y+100)[2]/A8(y)[2])/100) for y in (200,300,500,700)]
ck("(a) output growth rises to the 0.02 of Proposition 7 in the long run", all(np.diff(gs)>0) and abs(gs[-1]-.02)<5e-5, f"years 700 to 800: {gs[-1]:.5f}")
note(f"(a) output growth, years 200 to 300: {gs[0]:.5f}, against 0.02. The approach is slow, because Phi nears 1 at only 1 percent a year")
# panels b and c before full automation: second method
for k, T in (("b",20.),("c",5.)):
    sc, p = f.PANELS[k], P[k][0]
    def rhs(t, z):
        KK, C = np.exp(z); Y, w, R = m.prices(KK, m.unautomated(t, **sc))
        return np.vstack([(Y-C)/KK-m.DELTA, (R-m.RHO-m.DELTA)/m.ETA])
    x = np.linspace(0, T, 1001)
    s = solve_bvp(rhs, lambda a,b: np.array([a[0]-np.log(m.K0), b[1]-np.log(.22*(np.exp(b[0])+1.25))]), x, np.log(np.vstack([m.K0+x, 1.6+.2*x])), tol=1e-7, max_nodes=100000)
    j = p["year"]<=T
    e = np.max(abs(np.exp(s.sol(p["year"][j]))/np.vstack([p["K"][j],p["C"][j]])-1))
    ck(f"({k}) bisection against the two-point solver, years 0 to {T:g}", s.success and e<1e-5, f"{e:.1e}")

# the comparison with the printed values (rule fixed in out/choices.tsv before the first run)
ga = f.growth(P["a"][0],0,30); gb = f.growth(P["b"][0],25,30); yc = [x for x,r in P["c"][1] if r==2][0]; yb=[x for x,r in P["b"][1] if r==2][0]
def match(name, ok, val): out.append(f"{'AGREES' if ok else 'MISSES'}  {name}  {val}"); print(out[-1])
match("(a) output growth, years 0 to 30: printed approximately 2 percent", round(100*ga)==2, f"{100*ga:.2f} percent")
match("(b) output growth after the collapse: printed 18 percent", round(100*gb)==18, f"{100*gb:.2f} percent")
match("(c) year of the wage collapse: printed about 3", round(yc)==3, f"{yc:.2f}")
wb = P["b"][0]["wage_bill"]; i=int(wb.argmax())
match("(b) wages grow, then collapse before full automation (year 20)", i>0 and yb<20, f"peak in year {t[i]:.1f}, {100*(wb[i]/wb[0]-1):.0f} percent above year 0; collapse complete in year {yb:.2f}")
ls = P["a"][0]["wage_bill"]/P["a"][0]["Y"]
match("(a) small decline in the labor share", 0<ls[0]-ls[-1]<.1, f"{ls[0]:.3f} to {ls[-1]:.3f}")
note(f"growth ratio (b) over (a): {gb/ga:.1f}; printed 'ten times faster'; 18 over 2 is 9")
out.append(f"{bad} failed")
open(os.path.join(f.OUT,"checks.txt"),"w").write("\n".join(out)+"\n"); print(out[-1]); sys.exit(bad>0)
