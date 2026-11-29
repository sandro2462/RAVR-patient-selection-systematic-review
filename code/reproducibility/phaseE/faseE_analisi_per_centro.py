#!/usr/bin/env python3
"""MANITOBA 1, ravr_selection, Phase E: analysis by CENTRE (unit of analysis = centre, not publication).

Reads centres_long.csv (one row per centre and outcome) and writes faseE_risultati.json.
Dependencies: numpy and scipy only.

Usage:  python faseE_analisi_per_centro.py [centres_long.csv] [faseE_risultati.json]
        python faseE_analisi_per_centro.py --selftest

For each outcome:
 a) proportion per centre, Wilson 95% interval;
 b) Morgantown against all other centres summed: Fisher exact test; risk ratio with 95% CI
    (Mantel-Haenszel, one stratum) only when no event cell is zero;
 and, with at least 3 centres:
 c) exact test of homogeneity between centres (Fisher-Freeman-Halton);
 d) binomial-normal random-effects model on the logit scale (random intercept per centre), maximum
    likelihood with 40-node Gauss-Hermite quadrature: proportion with 95% profile-likelihood interval,
    tau squared, likelihood-ratio test of tau squared = 0 with halved p (boundary value), 95% prediction
    interval for a new centre only with at least 4 centres;
 e) sensitivity: leave one centre out; adding the small centres.
 If every centre has zero events: no model; total with exact Clopper-Pearson upper limit (one-sided 97.5%).

The functions wilson, mantel_haenszel_rr and fisher_freeman_halton_rx2 are copied verbatim from
faseD_analisi.py (Phase D); when that file is found, the script checks that the copies are identical.
"""
import csv
import json
import math
import os
import re
import sys

import numpy as np
from scipy import optimize, stats
from scipy.special import expit, gammaln, logsumexp

HERE = os.path.dirname(os.path.abspath(__file__))
PHASE_D = os.path.join(HERE, "..", "faseD_analisi.py")  # path adjusted for this deposit (computation unchanged)
N_NODES = 40
INDEX_CENTRE = "Morgantown"
OUTCOMES = ["operative_mortality", "stroke", "new_permanent_pacemaker",
            "reexploration_for_bleeding", "renal_failure_with_dialysis", "conversion_to_sternotomy"]


# ---------------------------------------------------------------- copied verbatim from faseD_analisi.py
def wilson(x, n, alpha=0.05):
    z = stats.norm.ppf(1 - alpha / 2)
    p = x / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return dict(x=x, n=n, p=p, lo=max(0.0, centre - half), hi=min(1.0, centre + half))


def fisher_freeman_halton_rx2(events, totals):
    """Exact test of homogeneity of proportions in an r x 2 table (complete enumeration)."""
    events, totals = list(events), list(totals)
    k, tot_events, tot_n = len(events), sum(events), sum(totals)

    def logp(xs):
        return sum(math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(n - x + 1) for x, n in zip(xs, totals)) \
            - (math.lgamma(tot_n + 1) - math.lgamma(tot_events + 1) - math.lgamma(tot_n - tot_events + 1))

    p_obs = logp(events)
    p_val = 0.0

    def rec(i, remaining, acc):
        nonlocal p_val
        if i == k - 1:
            if 0 <= remaining <= totals[i]:
                lp = logp(acc + [remaining])
                if lp <= p_obs + 1e-9:
                    p_val += math.exp(lp)
            return
        for x in range(0, min(totals[i], remaining) + 1):
            rec(i + 1, remaining - x, acc + [x])

    rec(0, tot_events, [])
    return min(1.0, p_val)


def mantel_haenszel_rr(rows):
    """rows: (events_1, n_1, events_2, n_2). Returns MH risk ratio (group 1 / group 2) and 95% CI
    (Greenland-Robins variance)."""
    num = sum(a * n2 / (n1 + n2) for a, n1, c, n2 in rows)
    den = sum(c * n1 / (n1 + n2) for a, n1, c, n2 in rows)
    rr = num / den
    p = sum(((a + c) * n1 * n2 - a * c * (n1 + n2)) / (n1 + n2) ** 2 for a, n1, c, n2 in rows)
    se = math.sqrt(p / (num * den))
    return dict(rr=rr, lo=rr * math.exp(-1.96 * se), hi=rr * math.exp(1.96 * se))
# ---------------------------------------------------------------- end of copied functions


def check_copied_functions():
    """True/False if faseD_analisi.py is found (copies identical or not), None if not found."""
    if not os.path.exists(PHASE_D):
        return None

    def body(text, name):
        m = re.search(r"^def " + name + r"\(.*?(?=^\S)", text, re.M | re.S)
        return m.group(0).strip() if m else None

    d, e = open(PHASE_D, encoding="utf-8").read(), open(os.path.abspath(__file__), encoding="utf-8").read()
    return all(body(d, f) is not None and body(d, f) == body(e, f)
               for f in ("wilson", "fisher_freeman_halton_rx2", "mantel_haenszel_rr"))


# ---------------------------------------------------------------- binomial-normal model
_X, _W = np.polynomial.hermite.hermgauss(N_NODES)
_Z = math.sqrt(2.0) * _X            # standard normal nodes
_LOGW = np.log(_W) - 0.5 * math.log(math.pi)


def loglik(mu, tau, x, n):
    """Marginal log-likelihood: x_i ~ Binomial(n_i, expit(mu + tau z)), z ~ N(0, 1)."""
    x, n = np.asarray(x, float), np.asarray(n, float)
    eta = mu + tau * _Z[None, :]                                   # 1 x nodes
    logc = gammaln(n + 1) - gammaln(x + 1) - gammaln(n - x + 1)
    # log expit(eta) = -log1p(exp(-eta)); log(1 - expit(eta)) = -log1p(exp(eta))
    lp = x[:, None] * (-np.logaddexp(0, -eta)) + (n - x)[:, None] * (-np.logaddexp(0, eta))
    return float(np.sum(logc + logsumexp(lp + _LOGW[None, :], axis=1)))


def _best_tau(mu, x, n):
    """Maximise over tau >= 0 for fixed mu. Returns (loglik, tau)."""
    best = (loglik(mu, 0.0, x, n), 0.0)
    grid = [0.05, 0.1, 0.2, 0.4, 0.7, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0]
    vals = [loglik(mu, t, x, n) for t in grid]
    j = int(np.argmax(vals))
    lo = 0.0 if j == 0 else grid[j - 1]
    hi = grid[min(j + 1, len(grid) - 1)] if j < len(grid) - 1 else 10.0
    r = optimize.minimize_scalar(lambda t: -loglik(mu, t, x, n), bounds=(lo, hi), method="bounded",
                                 options=dict(xatol=1e-7))
    if -r.fun > best[0] + 1e-10:
        best = (-r.fun, float(r.x))
    return best


def fit_binomial_normal(x, n, prediction=True):
    x, n = list(x), list(n)
    k, X, N = len(x), sum(x), sum(n)
    if X == 0 or X == N:
        raise ValueError("model not estimable: all centres have zero events (or all events)")
    mu0 = math.log(X / (N - X))
    ll0 = loglik(mu0, 0.0, x, n)                                    # tau = 0: common proportion
    prof = lambda m: _best_tau(m, x, n)[0]
    grid = np.arange(mu0 - 6, mu0 + 6.01, 0.25)                      # coarse global search: the profile can be bimodal
    j = int(np.argmax([prof(m) for m in grid]))
    r = optimize.minimize_scalar(lambda m: -prof(m), bounds=(grid[max(j - 1, 0)], grid[min(j + 1, len(grid) - 1)]),
                                 method="bounded", options=dict(xatol=1e-7))
    mu = float(r.x)
    ll, tau = _best_tau(mu, x, n)
    if ll < ll0:                                                    # numerical guard: tau = 0 solution is the maximum
        mu, tau, ll = mu0, 0.0, ll0
    lrt = 2 * (ll - ll0)
    lrt = 0.0 if lrt < 1e-6 else float(lrt)
    p_lrt = float(0.5 * stats.chi2.sf(lrt, 1)) if lrt > 0 else 1.0  # 50:50 mixture of chi2(0) and chi2(1)
    crit = stats.chi2.ppf(0.95, 1)
    g = lambda m: 2 * (ll - prof(m)) - crit

    def bound(direction):
        step, a = 0.5, mu
        for _ in range(80):
            b = a + direction * step
            if g(b) > 0:
                return optimize.brentq(g, min(a, b), max(a, b), xtol=1e-7)
            a, step = b, step * 1.5
        return direction * math.inf

    lo, hi = bound(-1), bound(+1)
    marginal = float(np.sum(np.exp(_LOGW) * expit(mu + tau * _Z)))
    out = dict(k=k, events=X, n=N, mu_logit=mu, tau2=tau ** 2, tau=tau,
               proportion_typical_centre=float(expit(mu)), ci_low=float(expit(lo)), ci_high=float(expit(hi)),
               ci_method="profile likelihood (95%)", proportion_marginal_mean=marginal,
               loglik=ll, loglik_tau0=ll0, lrt_tau2=lrt, p_lrt_tau2_halved=p_lrt, quadrature_nodes=N_NODES)
    if out["ci_low"] < 1e-4:
        out["ci_note"] = ("lower limit practically zero: at very low intercepts the profile is governed by very large tau, "
                          "where the 40-node non-adaptive quadrature is less accurate")
    if prediction and k >= 4:
        se = (hi - lo) / (2 * stats.norm.ppf(0.975)) if math.isfinite(lo) and math.isfinite(hi) else math.nan
        t = stats.t.ppf(0.975, k - 2)
        half = t * math.sqrt(tau ** 2 + se ** 2)
        out["prediction_interval_95"] = dict(lo=float(expit(mu - half)), hi=float(expit(mu + half)),
                                             method="expit(mu ± t(k-2) sqrt(tau2 + se2)); se from the profile interval")
    else:
        out["prediction_interval_95"] = None
    return out


# ---------------------------------------------------------------- analysis of one set of centres
def clopper_pearson_upper(x, n, level=0.975):
    return 1.0 if x == n else float(stats.beta.ppf(level, x + 1, n - x))


def analyse(centres, model=True):
    """centres: list of (name, events, n). Returns the full analysis of one outcome for these centres."""
    names = [c[0] for c in centres]
    x = [c[1] for c in centres]
    n = [c[2] for c in centres]
    R = dict(n_centres=len(centres), events=sum(x), patients=sum(n),
             centres=[dict(centre=nm, **wilson(a, b)) for nm, a, b in centres])
    if not centres:
        return R
    R["crude_total"] = wilson(sum(x), sum(n))
    if sum(x) == 0:
        R["all_zero"] = dict(events=0, n=sum(n), upper_limit_97_5_one_sided=clopper_pearson_upper(0, sum(n)),
                             method="Clopper-Pearson exact")
    if len(centres) == 2 and sum(x) > 0:        # sensitivity sets left with two centres: exact test only
        R["homogeneity_exact_p"] = fisher_freeman_halton_rx2(x, n)
    if len(centres) >= 3:
        R["homogeneity_exact_p"] = fisher_freeman_halton_rx2(x, n) if sum(x) > 0 else None
        if sum(x) > 0 and model:
            R["model"] = fit_binomial_normal(x, n)
        elif sum(x) == 0:
            R["model"] = None
    return R


def index_vs_others(centres):
    idx = [c for c in centres if c[0] == INDEX_CENTRE]
    oth = [c for c in centres if c[0] != INDEX_CENTRE]
    if not idx or not oth:
        return dict(done=False, reason="Morgantown or the other centres do not report this outcome")
    a, n1 = idx[0][1], idx[0][2]
    c, n2 = sum(o[1] for o in oth), sum(o[2] for o in oth)
    out = dict(done=True, morgantown=wilson(a, n1), others=wilson(c, n2), other_centres=[o[0] for o in oth],
               fisher_exact_p=float(stats.fisher_exact([[a, n1 - a], [c, n2 - c]])[1]))
    if a > 0 and c > 0:
        rr = mantel_haenszel_rr([(c, n2, a, n1)])
        out["risk_ratio_others_vs_morgantown"] = rr
    else:
        out["risk_ratio_others_vs_morgantown"] = None
        out["risk_ratio_note"] = "a cell is zero: proportions and Fisher test only"
    return out


def read_centres(fn):
    main, small, cons, meta = {}, {}, {}, {}
    for r in csv.DictReader(open(fn, encoding="utf-8")):
        o = r["outcome"]
        if r["table"] == "consortium_reference":
            cons[o] = (int(r["events"]), int(r["denominator"]))
            continue
        d = main if r["table"] == "main" else small
        d.setdefault(o, [])
        meta.setdefault(o, {"not_reported_main": [], "not_reported_small": [], "not_verified_on_pdf": []})
        if r["status"] == "riportato":
            d[o].append((r["centre"], int(r["events"]), int(r["denominator"])))
            if r["checked_on_pdf"] != "sì":
                meta[o]["not_verified_on_pdf"].append(r["centre"])
        else:
            meta[o]["not_reported_main" if r["table"] == "main" else "not_reported_small"].append(r["centre"])
    return main, small, cons, meta


def run(fn):
    main, small, cons, meta = read_centres(fn)
    R = dict(script="faseE_analisi_per_centro.py", input=os.path.basename(fn), unit_of_analysis="centre",
             copied_functions_identical_to_phaseD=check_copied_functions(), selftest=selftest(), outcomes={})
    for o in OUTCOMES:
        cm, cs = main.get(o, []), small.get(o, [])
        A = analyse(cm)
        A["not_reported"] = meta.get(o, {}).get("not_reported_main", [])
        A["not_verified_on_pdf"] = meta.get(o, {}).get("not_verified_on_pdf", [])
        A["morgantown_vs_others"] = index_vs_others(cm)
        if o in cons:
            A["consortium_reference"] = dict(wilson(*cons[o]), note="reference only; includes Morgantown, Barcelona and Riyadh patients")
        sens = {}
        if len(cm) >= 3:
            sens["leave_one_out"] = []
            for i, c in enumerate(cm):
                rest = cm[:i] + cm[i + 1:]
                a = analyse(rest)
                sens["leave_one_out"].append(dict(removed=c[0], n_centres=len(rest), events=a["events"], patients=a["patients"],
                                                  crude_total=a["crude_total"], homogeneity_exact_p=a.get("homogeneity_exact_p"),
                                                  model=a.get("model"), all_zero=a.get("all_zero")))
            verified = [c for c in cm if c[0] not in A["not_verified_on_pdf"]]
            if len(verified) != len(cm):
                a = analyse(verified)
                sens["only_centres_verified_on_pdf"] = dict(n_centres=len(verified), events=a["events"], patients=a["patients"],
                                                            crude_total=a["crude_total"], homogeneity_exact_p=a.get("homogeneity_exact_p"),
                                                            model=a.get("model"), all_zero=a.get("all_zero"))
        if cs:
            a = analyse(cm + cs)
            sens["with_small_centres"] = dict(added=[c[0] for c in cs], n_centres=len(cm + cs), events=a["events"], patients=a["patients"],
                                              small_centres=[dict(centre=nm, **wilson(x, n)) for nm, x, n in cs],
                                              crude_total=a["crude_total"], homogeneity_exact_p=a.get("homogeneity_exact_p"),
                                              model=a.get("model"), all_zero=a.get("all_zero"))
        A["sensitivity"] = sens
        R["outcomes"][o] = A
    return R


# ---------------------------------------------------------------- test of the model on cases with a known solution
def selftest():
    """1) Equal observed proportions in every centre: the maximum is tau2 = 0, mu = logit(pooled), LRT = 0.
    2) The quadrature reproduces a direct numerical integration of the marginal likelihood.
    3) Strongly heterogeneous centres: tau2 > 0 and the LRT rejects."""
    from scipy import integrate
    x, n = [5, 10, 20, 40], [50, 100, 200, 400]
    f = fit_binomial_normal(x, n)
    ok1 = f["tau2"] < 1e-6 and abs(f["proportion_typical_centre"] - 0.1) < 1e-5 and f["lrt_tau2"] < 1e-6
    w = wilson(75, 750)
    ok1 = ok1 and abs(f["ci_low"] - w["lo"]) < 0.004 and abs(f["ci_high"] - w["hi"]) < 0.004
    mu, tau, xi, ni = -2.0, 0.8, 3, 40
    direct = integrate.quad(lambda z: stats.binom.pmf(xi, ni, expit(mu + tau * z)) * stats.norm.pdf(z), -10, 10)[0]
    ok2 = abs(math.exp(loglik(mu, tau, [xi], [ni])) - direct) < 1e-8
    g = fit_binomial_normal([1, 2, 30, 40], [100, 100, 100, 100])
    ok3 = g["tau2"] > 0.5 and g["p_lrt_tau2_halved"] < 0.001 and g["loglik"] > g["loglik_tau0"]
    return dict(equal_proportions_give_tau2_zero=bool(ok1), quadrature_matches_direct_integration=bool(ok2),
                heterogeneous_centres_give_tau2_positive=bool(ok3), passed=bool(ok1 and ok2 and ok3))


def test_binomial_normal_known_solution():      # collected by pytest when pytest is available
    assert selftest()["passed"]


def main():
    if "--selftest" in sys.argv:
        s = selftest()
        print(json.dumps(s, indent=2))
        sys.exit(0 if s["passed"] else 1)
    fn = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "centres_long.csv")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "faseE_risultati.json")
    R = run(fn)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(R, f, indent=2, ensure_ascii=False)
    print("written", out)
    print("selftest passed:", R["selftest"]["passed"], "| copied functions identical to Phase D:", R["copied_functions_identical_to_phaseD"])
    for o, a in R["outcomes"].items():
        m = a.get("model")
        print(f"{o}: centres {a['n_centres']}, events {a['events']}/{a['patients']}",
              "| homogeneity p", a.get("homogeneity_exact_p"),
              "| model", None if not m else (round(m["proportion_typical_centre"], 4), round(m["ci_low"], 4), round(m["ci_high"], 4),
                                             "tau2", round(m["tau2"], 3), "p", round(m["p_lrt_tau2_halved"], 4)))


if __name__ == "__main__":
    main()
