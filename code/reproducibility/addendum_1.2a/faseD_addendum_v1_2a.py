#!/usr/bin/env python3
"""MANITOBA 1 - Phase D, addendum 1.2a (2026-11-22).

Small additions asked for by the internal review of the manuscript. Nothing in version 1.2 is changed:
this script reads the inputs and the functions of faseD_analisi.py (version 1.2) and its results file,
and writes faseD_addendum_v1_2a.json. The analysis by centre of Phase E is read for one cross-check.

  1. Negative control with one definition of the cause of death: expected cardiac and non-cardiac deaths of the
     TAVI group taken only from the trials that report cardiac death (PARTNER 3, PARTNER 2A, PARTNER 1A).
  2. How many of the 14 deaths not stated as cardiac would have to be cardiac to change the result.
  3. Power of the published experience over the whole range of unique patients (exact binomial and Poisson tests).
  4. Random-effects model of re-exploration for bleeding refitted with direct numerical integration:
     check of the estimate and of the profile-likelihood interval of Phase E (40-node quadrature).
  5. Homogeneity of the O/E ratio among the trial arms that are pooled.
  6. Indirect comparison of RAVR with conventional SAVR (Bucher) with its 95% confidence interval.
  7. Two-sided P value of the comparison between the two segments of the consortium series (composite).
  8. New inputs read on the sources on 22 November 2026 (to be confirmed on the page images in the project):
     sex of the 300 patients of the consortium; access, vascular complications and hospital stay in the comparison;
     paravalvular regurgitation in the consortium; date of presentation of the comparison.

Usage: python faseD_addendum_v1_2a.py V12_DIR PHASE_E_DIR OUT_JSON
"""
import json
import math
import os
import sys

import numpy as np
from scipy import integrate, optimize, stats

v12_dir, pe_dir, out_json = sys.argv[1:4]
sys.path.insert(0, v12_dir)
import faseD_analisi as M  # noqa: E402

R = json.load(open(os.path.join(v12_dir, "output", "faseD_risultati.json"), encoding="utf-8"))
PE = json.load(open(os.path.join(pe_dir, "faseE_risultati.json"), encoding="utf-8"))["outcomes"]
A, B, E, G, H = (R["A_operative_mortality"], R["B_composite"], R["E_direct_comparison_benchmark"], R["G_evidence_base"],
                 R["H_information_size"])
D = M.DIRECT
OUT = {"version": "1.2a", "date": "2026-11-22", "reads": "faseD_risultati.json of version 1.2 (unchanged)"}

# ------------------------------------------------------------------ new inputs (value, source, page, quotation)
NEW = [
    dict(key="consortium.male", value=202, of=300, source="Wei 2025 (Eur J Cardiothorac Surg, ezaf103)", page=5,
         quote="Gender (Male) 202 (67.33%)", checked="page image, 22 Nov 2026"),
    dict(key="consortium.leak_more_than_mild", value=0, of=300, source="Wei 2025 (Eur J Cardiothorac Surg, ezaf103)", page=5,
         quote="Paravalvular leak 0: 292 (97.3%); 1+: 8 (2.7%); 2+: 0 (0%); 3+: 0 (0%); 4+: 0 (0%)", checked="page image, 22 Nov 2026"),
    dict(key="direct.tavi_alternative_access", value=11, of=144, source="Jagadeesan 2025 (Ann Thorac Surg)", page=2,
         quote="except for 11 patients (7.6%) undergoing alternative access that required surgical cutdown for carotid or subclavian approaches",
         checked="text layer, 22 Nov 2026; 11 of 144 is 7.6%, 11 of 431 is 2.6%: the denominator is the matched group"),
    dict(key="direct.presented", value="2024-01-27", of=None, source="Jagadeesan 2025 (Ann Thorac Surg)", page=1,
         quote="Presented at the Sixtieth Annual Meeting of The Society of Thoracic Surgeons, San Antonio, TX, Jan 27-29, 2024",
         checked="text layer, 22 Nov 2026"),
    dict(key="direct.vascular_complications_tavi", value=13, of=144, source="Jagadeesan 2025 (Ann Thorac Surg)", page=7,
         quote="Vascular complication 0 (0.0) 13 (9.0) <.0001", checked="text layer, 22 Nov 2026"),
    dict(key="direct.length_of_stay_days", value=[5, 2], of=None, source="Jagadeesan 2025 (Ann Thorac Surg)", page=7,
         quote="Length of stay, d 5 (4-7) 2 (1-3) <.0001", checked="text layer, 22 Nov 2026; RAVR first, TAVI second"),
    dict(key="direct.abstract_sts_below_8", value="all matched patients", of=None, source="Jagadeesan 2025 (Ann Thorac Surg)", page=1,
         quote="(STS predicted risk of mortality <8%) patients matched in 2 well-balanced groups (144 RAVR vs 144 TAVR)",
         checked="text layer, 22 Nov 2026; Table 1 has five patients per group in the high-risk stratum"),
]
OUT["new_inputs_to_confirm"] = NEW
male = NEW[0]
OUT["sex"] = dict(women=M.wilson(male["of"] - male["value"], male["of"]), men=M.wilson(male["value"], male["of"]))
OUT["tavi_group_alternative_access"] = M.wilson(NEW[2]["value"], NEW[2]["of"])

# ------------------------------------------------------------------ 1. negative control, one definition of the cause of death
strata_t = D["strata_tavi"]
o_all, o_car = D["death1y_tavi"], D["cardiac_death1y_tavi"]
o_non = o_all - o_car
like = {t["risk"]: t for t in M.T if t["arm"] == "TAVI" and t["cause_definition"] == "cardiac"}
assert sorted(like) == ["high", "intermediate", "low"], like.keys()
e_car = sum(n * like[r]["c1y"] / like[r]["n"] for r, n in strata_t.items())
e_non = sum(n * (like[r]["d1y"] - like[r]["c1y"]) / like[r]["n"] for r, n in strata_t.items())
e_all = sum(n * like[r]["d1y"] / like[r]["n"] for r, n in strata_t.items())
OUT["negative_control_trials_reporting_cardiac_death"] = dict(
    trials={r: like[r]["trial"] for r in like},
    all_cause=M.oe(o_all, e_all), cardiac=M.oe(o_car, e_car), noncardiac=M.oe(o_non, e_non),
    note="expected deaths of the TAVI group (strata as printed) from the TAVI arms of PARTNER 3 (low), PARTNER 2A (intermediate) "
         "and PARTNER 1A (high), the three trials that report cardiac and non-cardiac death")
# non-cardiac mortality at 1 year of the randomized arms, by stratum and treatment (already in version 1.2; copied for the text)
OUT["randomised_noncardiac_rate_by_stratum"] = {f"{p['arm']}_{p['risk']}": p["noncardiac_rate"] for p in E["pooled_randomised_1y"]}

# ------------------------------------------------------------------ 2. tipping: deaths not stated as cardiac that would have to be cardiac
def tipping(e_c, e_n):
    """k = number of the deaths not stated as cardiac that are moved to cardiac."""
    lose_noncardiac = gain_cardiac = None
    for k in range(0, o_non + 1):
        non = M.oe(o_non - k, e_n)
        car = M.oe(o_car + k, e_c)
        if lose_noncardiac is None and non["lo"] <= 1:
            lose_noncardiac = k
        if gain_cardiac is None and car["lo"] > 1:
            gain_cardiac = k
    return dict(deaths_not_stated_as_cardiac=o_non,
                moved_to_cardiac_for_noncardiac_lower_limit_to_reach_1=lose_noncardiac,
                moved_to_cardiac_for_cardiac_lower_limit_to_exceed_1=gain_cardiac)


OUT["tipping_all_trials"] = tipping(E["tavi_arm_cardiac"]["expected"], E["tavi_arm_noncardiac"]["expected"])
OUT["tipping_trials_reporting_cardiac_death"] = tipping(e_car, e_non)

# ------------------------------------------------------------------ 3. power of the published experience over its whole range
rate0 = H["mortality_rate_expected_with_conventional_savr"]


def power_binom(n, r0, r1, alpha=0.025):
    c = -1
    while stats.binom.cdf(c + 1, n, r0) <= alpha:
        c += 1
    return 0.0 if c < 0 else float(stats.binom.cdf(c, n, r1))


def power_pois(n, r0, r1, alpha=0.025):
    c = -1
    while stats.poisson.cdf(c + 1, n * r0) <= alpha:
        c += 1
    return 0.0 if c < 0 else float(stats.poisson.cdf(c, n * r1))


lo_n, hi_n, world = G["unique_patients_low"], G["unique_patients_high"], G["world_total_claimed"]
pb = {n: power_binom(n, rate0, 0.5 * rate0) for n in range(lo_n, world + 1)}
pp = {n: power_pois(n, rate0, 0.5 * rate0) for n in range(lo_n, world + 1)}
assert abs(pp[lo_n] - H["power_for_halving_of_mortality"]["published_low"]) < 1e-12
assert abs(pp[hi_n] - H["power_for_halving_of_mortality"]["published_high"]) < 1e-12
assert abs(pp[world] - H["power_for_halving_of_mortality"]["world_total_claimed"]) < 1e-12
OUT["power_for_halving_of_mortality_whole_range"] = dict(
    exact_binomial=dict(at_low=pb[lo_n], at_high=pb[hi_n], at_world=pb[world],
                        max_published=max(pb[n] for n in range(lo_n, hi_n + 1)),
                        min_published=min(pb[n] for n in range(lo_n, hi_n + 1)),
                        max_up_to_world=max(pb.values())),
    exact_poisson=dict(at_low=pp[lo_n], at_high=pp[hi_n], at_world=pp[world],
                       max_published=max(pp[n] for n in range(lo_n, hi_n + 1)),
                       n_at_max=max(range(lo_n, hi_n + 1), key=lambda n: pp[n]),
                       max_up_to_world=max(pp.values())),
    note="with the Poisson test no number of deaths is significant at 366 or 367 patients (probability of no death 0.0254 and 0.0251); "
         "with the exact binomial test a series without deaths is significant from 366 patients")

# ------------------------------------------------------------------ 4. random-effects model refitted with direct integration
def expit(x):
    return 1.0 / (1.0 + math.exp(-x))


ZG = np.linspace(-12.0, 12.0, 4801)


def loglik(mu, tau, xs, ns):
    """Binomial-normal log likelihood (constant binomial coefficients omitted). Each centre is integrated numerically:
    the integrand is scaled by its maximum, so that the integral cannot underflow far from the estimate."""
    ll = 0.0
    for x, n in zip(xs, ns):
        if tau < 1e-8:
            p = expit(mu)
            ll += x * math.log(p) + (n - x) * math.log(1 - p)
            continue

        def g(z):
            eta = mu + tau * z
            lp = -np.logaddexp(0.0, -eta)      # log p
            lq = -np.logaddexp(0.0, eta)       # log (1 - p)
            return x * lp + (n - x) * lq - 0.5 * z * z
        gz = g(ZG)
        zmax = float(ZG[int(np.argmax(gz))])
        gmax = float(gz.max())
        val, _ = integrate.quad(lambda z: math.exp(float(g(z)) - gmax), -12, 12, points=[zmax - 1, zmax, zmax + 1],
                                epsabs=0, epsrel=1e-11, limit=600)
        ll += gmax + math.log(val) - 0.5 * math.log(2 * math.pi)
    return ll


def fit(xs, ns):
    def neg(par):
        return -loglik(par[0], math.exp(par[1]), xs, ns)
    best = None
    for s0 in (-1.0, 0.0, 0.5):
        r = optimize.minimize(neg, [math.log(sum(xs) / (sum(ns) - sum(xs))), s0], method="Nelder-Mead",
                              options=dict(xatol=1e-9, fatol=1e-11, maxiter=6000))
        if best is None or r.fun < best.fun:
            best = r
    mu, tau = best.x[0], math.exp(best.x[1])
    ll1 = -best.fun
    p0 = sum(xs) / sum(ns)
    ll0 = loglik(math.log(p0 / (1 - p0)), 0.0, xs, ns)
    if ll0 >= ll1:
        mu, tau, ll1 = math.log(p0 / (1 - p0)), 0.0, ll0

    def profile(m):
        r = optimize.minimize_scalar(lambda lt: -loglik(m, math.exp(lt), xs, ns), bounds=(-8, 3), method="bounded",
                                     options=dict(xatol=1e-10))
        return max(-r.fun, loglik(m, 0.0, xs, ns))
    crit = ll1 - stats.chi2.ppf(0.95, 1) / 2
    lo = optimize.brentq(lambda m: profile(m) - crit, mu - 8, mu, xtol=1e-8)
    hi = optimize.brentq(lambda m: profile(m) - crit, mu, mu + 8, xtol=1e-8)
    lrt = 2 * (ll1 - ll0)
    return dict(k=len(xs), events=sum(xs), n=sum(ns), mu_logit=mu, tau2=tau * tau, proportion_typical_centre=expit(mu),
                ci_low=expit(lo), ci_high=expit(hi), lrt_tau2=lrt, p_lrt_tau2_halved=0.5 * float(stats.chi2.sf(lrt, 1)),
                method="maximum likelihood; each centre integrated with adaptive quadrature (scipy.integrate.quad); "
                       "profile-likelihood interval")


RE = PE["reexploration_for_bleeding"]
xs = [c["x"] for c in RE["centres"]]
ns = [c["n"] for c in RE["centres"]]
m3 = fit(xs, ns)
sm = RE["sensitivity"]["with_small_centres"]
xs6 = xs + [c["x"] for c in sm["small_centres"]]
ns6 = ns + [c["n"] for c in sm["small_centres"]]
m6 = fit(xs6, ns6)


def cmp(mine, theirs):
    return dict(refitted=mine,
                phase_e=dict(proportion_typical_centre=theirs["proportion_typical_centre"], ci_low=theirs["ci_low"],
                             ci_high=theirs["ci_high"], tau2=theirs["tau2"], p_lrt_tau2_halved=theirs["p_lrt_tau2_halved"]),
                estimate_agrees=abs(mine["proportion_typical_centre"] - theirs["proportion_typical_centre"]) < 5e-4
                and abs(mine["tau2"] - theirs["tau2"]) < 5e-3,
                interval_agrees=abs(mine["ci_low"] - theirs["ci_low"]) < 5e-3 and abs(mine["ci_high"] - theirs["ci_high"]) < 5e-3)


OUT["random_effects_reexploration_three_centres"] = cmp(m3, RE["model"])
OUT["random_effects_reexploration_six_centres"] = cmp(m6, sm["model"])

# ------------------------------------------------------------------ 5. homogeneity of the O/E ratio among the pooled trial arms
def homogeneity(arms):
    o = np.array([a["observed"] for a in arms], float)
    e = np.array([a["expected"] for a in arms], float)
    r = o.sum() / e.sum()
    chi2 = float((((o - r * e) ** 2) / (r * e)).sum())
    return dict(k=len(arms), chi2=chi2, df=len(arms) - 1, p=float(stats.chi2.sf(chi2, len(arms) - 1)))


OUT["homogeneity_of_oe_ratio"] = dict(savr_arms=homogeneity(A["reference_savr_arms"]), tavi_arms=homogeneity(A["reference_tavi_arms"]),
                                      method="Pearson chi-square of observed against expected deaths under a common O/E ratio")

# ------------------------------------------------------------------ 6. indirect comparison (Bucher) with its confidence interval
obs, rnd = E["observed_rr_ravr_vs_tavi_1y"], E["randomised_rr_tavi_vs_savr_1y_low_risk"]
se1 = (math.log(obs["hi"]) - math.log(obs["lo"])) / (2 * 1.959964)
se2 = (math.log(rnd["hi"]) - math.log(rnd["lo"])) / (2 * 1.959964)
rr = obs["rr"] * rnd["rr"]
se = math.sqrt(se1 ** 2 + se2 ** 2)
OUT["indirect_rr_ravr_vs_conventional_savr"] = dict(rr=rr, lo=rr * math.exp(-1.959964 * se), hi=rr * math.exp(1.959964 * se),
                                                    method="Bucher: product of the two risk ratios, variances added on the logarithmic scale")
assert abs(rr - E["implied_rr_ravr_vs_conventional_savr"]["with_low_risk_trials_only"]) < 1e-12

# ------------------------------------------------------------------ 7. two segments of the consortium series, two-sided P
pB = B["first50_vs_next162_one_sided_p"]
OUT["first50_vs_next162_two_sided_p"] = dict(with_lower_bound_of_events=min(1.0, 2 * pB["with_lower_bound_of_events"]),
                                             with_upper_bound_of_events=min(1.0, 2 * pB["with_upper_bound_of_events"]),
                                             method="twice the one-sided exact conditional P value")

# ------------------------------------------------------------------ 8. range of the robotic O/E ratio in the sensitivity analyses
AR = A["robotic"]
sens = [AR[k] for k in ("cut212_plus_chicago", "cut212", "patients_51_to_212", "cut212_if_printed_value_is_a_median_lognormal",
                        "cut212_plus_chicago_plus_mayo_median_in_place_of_mean", "cut300_if_mean_equals_cut212_mean",
                        "cut300_if_mean_equals_quartile_average")]
OUT["robotic_oe_in_sensitivity_analyses"] = dict(min=min(s["oe"] for s in sens), max=max(s["oe"] for s in sens),
                                                 every_interval_includes_1=all(s["lo"] < 1 < s["hi"] for s in sens), n=len(sens))

json.dump(OUT, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
nc = OUT["negative_control_trials_reporting_cardiac_death"]
print("negative control, PARTNER trials: cardiac", {k: round(v, 3) for k, v in nc["cardiac"].items()},
      "| non-cardiac", {k: round(v, 3) for k, v in nc["noncardiac"].items()})
print("tipping:", OUT["tipping_all_trials"], OUT["tipping_trials_reporting_cardiac_death"])
print("power:", {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in OUT["power_for_halving_of_mortality_whole_range"].items() if k != "note"})
for k in ("random_effects_reexploration_three_centres", "random_effects_reexploration_six_centres"):
    r_ = OUT[k]
    print(k, {kk: round(vv, 4) for kk, vv in r_["refitted"].items() if isinstance(vv, float)}, "| phase E:", {kk: round(vv, 4) for kk, vv in r_["phase_e"].items()},
          "| estimate agrees:", r_["estimate_agrees"], "| interval agrees:", r_["interval_agrees"])
print("homogeneity:", OUT["homogeneity_of_oe_ratio"])
print("indirect:", OUT["indirect_rr_ravr_vs_conventional_savr"])
print("two-sided:", OUT["first50_vs_next162_two_sided_p"])
print("sex:", OUT["sex"]["women"], "| access:", OUT["tavi_group_alternative_access"])
print("sensitivity range:", OUT["robotic_oe_in_sensitivity_analyses"])
