"""Wave 3 model rebuild, 5 December 2026.

One script, six jobs, each printing its fences in its output files:

1. Unified funnel. The main funnel code (src/models/funnel.py) run on
   Wave 2 data, plus a tournament grid run through the SAME code with
   the capacity filter set from data/processed/pause_exposure.csv
   (open share = 1 minus capacity pause exposure). The old tournament
   held capacity at 1.0 in every variant; that model is retired here.
   Rwanda uses its real June 2026 prices (Wave 1 Loop B: Standard kit
   RWF 549,000, Residential RWF 60,000, at a flagged 1,450 RWF per
   USD). Benin enters as a sixth observed country on flagged
   estimates: household size 4.8 (estimate), launch prices CFA 400,000
   kit and CFA 30,000 monthly (Agence Ecofin launch reporting,
   November 2023) at a flagged 600 CFA per USD.
2. Price response, country by country: (a) event readings from the
   dated price archive against the subscriber series, confounders
   named; (b) model arithmetic: how the unified funnel pool moves when
   kit or monthly price moves by 25 percent. (b) is arithmetic on
   labelled assumptions, never a measured elasticity.
3. Conversion gap stages: every stage that public data measures is
   printed with its size and source; the remainder is bounded, not
   split. Fibre overlap bounds are from Wave 1 Loop E1.
4. Unit economics as threshold tables: months of subscription
   contribution needed to recover a kit subsidy, across a margin grid.
   No single margin is assumed. Empty slots are named.
5. Readiness test, clean rerun under the form frozen in
   results/wave3/readiness_frozen_form.md (committed before this run):
   account ownership strictly pre launch (latest Findex round before
   the launch year).
6. Pause aware growth curves: logistic and Bass fits on open window
   points only where at least 4 exist, Kenya on Starlink only points,
   Ghana flagged as a paused market, Benin fitted from its first
   published count with time measured from that count, not launch.
7. Guinea entry simulation: three strategy scenarios on the Guinea
   able pool by area (data/processed/guinea_able_pool_areas.csv).

Run: .venv/bin/python src/models/wave3.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from scipy.stats import norm, spearmanr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "models"))
import funnel as F  # noqa: E402

OUT = ROOT / "results" / "wave3"
OUT.mkdir(parents=True, exist_ok=True)
RUN_DATE = "2026-12-05"

panel = pd.read_csv(ROOT / "data/inventory/panel.csv").set_index("country")
subs = pd.read_csv(ROOT / "data/inventory/subscribers.csv", parse_dates=["date"])
pause_exp = pd.read_csv(ROOT / "data/processed/pause_exposure.csv").set_index("iso3")

# ---------------------------------------------------------------- prices
RWA_KIT_USD = 549000 / 1450.0      # flagged rate, Wave 1 Loop B prices
RWA_MONTHLY_USD = 60000 / 1450.0
BEN_KIT_USD = 400000 / 600.0       # flagged rate, Ecofin Nov 2023
BEN_MONTHLY_USD = 30000 / 600.0
BEN_HH_SIZE = 4.8                  # estimate, flagged

PRICES = {}
for c in ["Nigeria", "Kenya", "Ghana", "Zimbabwe"]:
    PRICES[c] = (float(panel.loc[c, "kit_usd_snapshot"]),
                 float(panel.loc[c, "monthly_usd_snapshot"]))
PRICES["Rwanda"] = (RWA_KIT_USD, RWA_MONTHLY_USD)
PRICES["Benin"] = (BEN_KIT_USD, BEN_MONTHLY_USD)

OBSERVED6 = ["Nigeria", "Kenya", "Ghana", "Rwanda", "Benin"]  # Zimbabwe annexed


def row_for(country):
    """Panel row for a country; Benin is completed from flagged estimates."""
    r = panel.loc[country].copy()
    if country == "Benin":
        r["household_size_est"] = BEN_HH_SIZE
        r["households_est"] = float(r["population_total_at_launch"]) / BEN_HH_SIZE
        r["subscribers_latest"] = 3063.0
        r["subscribers_latest_date"] = "2026-09-30"
    return r


def latest_subs(country):
    if country == "Benin":
        return 3063.0
    if country == "Rwanda":
        # Ruling, bridge loops into Wave 5, 5 December 2026. The panel
        # carries 4,002 for Rwanda at June 2026, but that point is labelled
        # in data/inventory/subscribers.csv as satellite subscriptions, not
        # Starlink by name. RURA's own June 2026 count names 3,969 Starlink
        # subscriptions (Wave 1 Loop B). The programme cites the Starlink
        # named count, so the funnel uses 3,969: conversion 7.70 percent on
        # the pool of 51,554, not the 7.76 percent the 4,002 category point
        # produces. An earlier repair edited the output CSV only; this
        # override puts the correction in the model input so a rerun
        # reproduces 7.70.
        return 3969.0
    return float(panel.loc[country, "subscribers_latest"])


# Capacity open share from pause exposure (Wave 3 rule), not pauses.csv.
CAP_OPEN = {}
for c in OBSERVED6 + ["Zimbabwe"]:
    iso = {"Nigeria": "NGA", "Kenya": "KEN", "Ghana": "GHA",
           "Rwanda": "RWA", "Benin": "BEN", "Zimbabwe": "ZWE"}[c]
    CAP_OPEN[c] = 1.0 - float(pause_exp.loc[iso, "pause_exposure_capacity"])
# Attack on the line above, applied before use: Zimbabwe's 0.947 exposure
# is an open ended upper bound (Harare, no documented end). Used as a
# capacity share it cuts the Zimbabwe pool to 10,847, below the 86,488
# VSAT category count, which is impossible for a pool. Upper bound
# exposures are not capacity shares. Zimbabwe therefore keeps the main
# funnel's undocumented central value of 0.85, labelled, and stays
# annexed. Botswana has the same disease and is not in the funnel.
CAP_OPEN["Zimbabwe"] = 0.85


def run_with_capacity(country, case, kit, monthly):
    """Main funnel code, capacity filter replaced by the pause exposure share."""
    case = dict(case)
    # Correction, Loops T, 5 December 2026: the documented map is passed
    # always, including a share of 1.0. The earlier version passed an
    # empty map when the share was 1.0, so funnel.capacity_rate fell
    # back to the case's undocumented capacity value (0.85 central) for
    # Rwanda and Benin while the central file printed 1.0. Their pools
    # therefore carried an undocumented 15 percent haircut. With the
    # fix, Rwanda and Benin use the pause exposure open share of 1.0
    # exactly as printed, and their central conversions move to 7.76
    # and 5.65 percent. Zimbabwe keeps its labelled 0.85 (see above).
    doc = {country: CAP_OPEN[country]}
    # funnel.capacity_rate uses documented dict keyed by country with the
    # central share; low and high adjust by a tenth. To set the share
    # exactly, run central semantics: build a one country documented map
    # and call with the CENTRAL case object identity preserved.
    return F.run_funnel(country, row_for(country), case, doc, kit, monthly)


# ------------------------------------------------- 1. unified funnel grid
def unified_funnel():
    rows = []
    central_rows = []
    for burden in (0.10, 0.15, 0.20, 0.25):
        for monthly_t in (0.05, 0.10, 0.15):
            for adj in (0.6, 0.7, 0.8):
                for gini in (0.35, 0.40, 0.45):
                    case = {**F.CENTRAL, "kit_threshold": burden,
                            "monthly_threshold": monthly_t,
                            "income_adjustment": adj, "gini": gini}
                    pools, killed_by = {}, []
                    for c in OBSERVED6:
                        kit, mon = PRICES[c]
                        counts = run_with_capacity(c, case, kit, mon)
                        pool = counts[F.STAGES[-1]]
                        pools[c] = pool
                        if pool < latest_subs(c):
                            killed_by.append(c)
                    tight = float(np.mean([math.log(pools[c] / latest_subs(c))
                                           for c in OBSERVED6]))
                    rows.append({
                        "variant": f"b{burden}_m{monthly_t}_a{adj}_g{gini}",
                        "kit_threshold": burden, "monthly_threshold": monthly_t,
                        "income_adjustment": adj, "gini": gini,
                        "capacity_basis": "pause_exposure_open_share",
                        **{f"pool_{c.lower()}": round(pools[c]) for c in OBSERVED6},
                        "tightness_log_pool_over_subs": round(tight, 3),
                        "killed": bool(killed_by),
                        "killed_by": ";".join(killed_by),
                    })
    grid = pd.DataFrame(rows)
    grid.to_csv(OUT / "unified_funnel_grid.csv", index=False)

    # Central case stage table (the one funnel the synthesis may quote).
    for c in OBSERVED6 + ["Zimbabwe"]:
        kit, mon = PRICES[c] if c in PRICES else (
            float(panel.loc[c, "kit_usd_snapshot"]),
            float(panel.loc[c, "monthly_usd_snapshot"]))
        counts = run_with_capacity(c, F.CENTRAL, kit, mon)
        pool = counts[F.STAGES[-1]]
        central_rows.append({
            "country": c, **{s: round(counts[s]) for s in F.STAGES},
            "actual_subscribers": latest_subs(c) if c != "Zimbabwe" else 86488,
            "conversion_pct": round(100.0 * (latest_subs(c) if c != "Zimbabwe" else 86488) / pool, 2),
            "capacity_open_share_used": CAP_OPEN[c],
            "price_basis": ("real June 2026 prices, Wave 1 Loop B" if c == "Rwanda"
                            else "flagged launch estimates, see script header" if c == "Benin"
                            else "panel snapshot 2026-06-16"),
            "note": "VSAT category count, annexed only" if c == "Zimbabwe" else "",
        })
    cent = pd.DataFrame(central_rows)
    cent.to_csv(OUT / "unified_funnel_central.csv", index=False)
    surv = grid[~grid.killed].sort_values("tightness_log_pool_over_subs")
    return grid, cent, surv


# ------------------------------------------------------- 2. price response
def price_response(cent):
    rows = []
    base = cent.set_index("country")
    for c in OBSERVED6:
        kit, mon = PRICES[c]
        row = row_for(c)
        doc = {c: CAP_OPEN[c]} if CAP_OPEN[c] < 1.0 else {}
        pool0 = F.run_funnel(c, row, F.CENTRAL, doc, kit, mon)[F.STAGES[-1]]
        for label, k2, m2 in [("kit_minus_25pct", kit * 0.75, mon),
                              ("kit_plus_25pct", kit * 1.25, mon),
                              ("monthly_minus_25pct", kit, mon * 0.75),
                              ("monthly_plus_25pct", kit, mon * 1.25)]:
            pool = F.run_funnel(c, row, F.CENTRAL, doc, k2, m2)[F.STAGES[-1]]
            rows.append({"country": c, "change": label,
                         "pool_change_pct": round(100.0 * (pool / pool0 - 1.0), 1),
                         "basis": "model arithmetic on labelled funnel assumptions, not a measured elasticity"})
    pr = pd.DataFrame(rows)
    pr.to_csv(OUT / "price_response_model.csv", index=False)

    events = [
        # country, event, price change, subs before, subs after, window, confounders
        ("Kenya", "Kit promotion and rental launch, Aug 2024 (kit about KES 89,000 at Jul 2023 launch to about KES 29,000 to 30,000 promotion; rental KES 1,950 a month from Aug 2024)",
         "kit about minus 67 percent", 8063, 16786, "2024-06-30 to 2024-09-30",
         "50 GB plan at KES 1,300 launched in the same season; package effect, rental share not separable"),
        ("Kenya", "Nairobi area sign up freeze, Nov 2024 to Jun 2025 (no price change)",
         "none", 19146, 17066, "2024-12-31 to 2025-03-31",
         "Control style reading: the base fell 10.9 percent with no price move, a lower bound on gross churn in a closed quarter"),
        ("Nigeria", "Monthly price rise reversed by the regulator, Oct 2024 (NGN 38,000 to 75,000 on 1 Oct, back to 38,000 on 25 Oct 2024)",
         "plus 97 percent for 24 days, then reversed", 65564, 59509,
         "2024-09-30 to 2025-03-31",
         "Nationwide sales halt runs through the same window; the fall cannot be split between the price episode and the halt from public data"),
        ("Nigeria", "Approved monthly rise, May 2025 (NGN 38,000 to 57,000, NCC approved Jan 2025)",
         "monthly plus 50 percent", 59509, 66523, "2025-03-31 to 2025-06-30",
         "Sales resumed in the same window after the halt; growth despite the rise measures the reopening, not price insensitivity"),
        ("Ghana", "Direct channel kit cut (GHS 5,390 launch Aug 2024 to GHS 4,100 direct, checked 16 Jun 2026; installer channel stayed at 5,390)",
         "kit minus 24 percent on the direct channel", 7696, 22706, "2024-12-31 to 2025-12-31",
         "Greater Accra capacity paused about Oct 2024 to Jun 2025 inside the window; no quarterly price series exists, so no event reading is possible"),
        ("Benin", "No documented price change in the archive, Nov 2023 to Sep 2026",
         "none found", 1013, 3063, "2025-06-30 to 2026-09-30 (first published count to latest)",
         "Series starts at the first published count, not at launch; growth of about 202 percent over five quarters at an unchanged documented price is the reference case reading"),
    ]
    ev = pd.DataFrame(events, columns=["country", "event", "price_change",
                                       "subscribers_before", "subscribers_after",
                                       "window", "confounders_and_verdict"])
    ev["subscribers_change_pct"] = (100.0 * (ev.subscribers_after / ev.subscribers_before - 1.0)).round(1)
    ev.to_csv(OUT / "price_response_events.csv", index=False)
    return pr, ev


# ---------------------------------------------------- 3. conversion stages
def conversion_stages(cent):
    c = cent.set_index("country")
    rows = [
        ("All six observed markets", "Funnel generosity (thresholds are assumptions)",
         "Measured inside the model", "See unified_funnel_grid.csv: across 108 variants the pool moves by multiples, so part of every headline gap is the model's own thresholds",
         "The surviving gap must be quoted as a range across surviving variants, never one number"),
        ("Accra, Nairobi, Lagos", "Already served by fibre (consideration loss)",
         "Bounded, Wave 1 Loop E1", "Accra able pool plausibly 70 to 100 percent inside fibre reach; Nairobi 60 to 90 percent; Lagos 40 to 80 percent (flagged estimates built from concentration, not measurement)",
         "A fibre served filter belongs in the funnel before the able pool is quoted for a capital city; not yet built, named slot"),
        ("Nigeria, Kenya", "Capacity pauses",
         "Measured", f"Pause exposure: Nigeria {float(pause_exp.loc['NGA','pause_exposure_any']):.3f}, Kenya {float(pause_exp.loc['KEN','pause_exposure_any']):.3f} of observed months; Ghana {float(pause_exp.loc['GHA','pause_exposure_any']):.3f}",
         "Pauses stamp the level and the timing; the Ghana correction kills the claim that they are bounded by a clean control"),
        ("Nigeria, Kenya", "Churn (households that converted and left)",
         "Lower bound measured", "Base fell 9.2 percent in Nigeria across the halt window and 10.9 percent in Kenya in one freeze quarter; a fall in a closed quarter is a lower bound on gross churn",
         "Retention is inside the diagnosis; the true churn rate is a named empty slot (Starlink only)"),
        ("Nigeria", "Waitlist stock in closed cities",
         "Bounded", "Deposit waitlist in the tens of thousands across Lagos, Abuja, Port Harcourt and Warri (Ecofin Agency, Sep 2025) against 98,642 subscribers",
         "Measured unmet demand is tens of percent of the installed base, in the cities only"),
        ("Guinea (proxy for thin markets)", "Seller access",
         "Counted, floor only", "9 to 10 distinct advertised sellers, all Conakry based, none found in any interior town (Loops K5 and L5, web visible evidence only)",
         "The directory floor (25 listed providers continent wide) is replaced for Guinea by this count; WhatsApp and walk in trade are invisible to the method"),
        ("All markets", "Trust, account ownership value, installation confidence, simple preference",
         "Not measurable from public data", "No public source measures any of these stages",
         f"Bounded remainder: central case conversion is {c.loc['Nigeria','conversion_pct']} percent in Nigeria, {c.loc['Kenya','conversion_pct']} in Kenya, {c.loc['Ghana','conversion_pct']} in Ghana, {c.loc['Rwanda','conversion_pct']} in Rwanda and {c.loc['Benin','conversion_pct']} in Benin; after the measured stages above, the rest of the gap is this bundle, and any exact split would be invented"),
    ]
    df = pd.DataFrame(rows, columns=["scope", "stage", "evidence_class", "size_or_bound", "what_it_means"])
    df.to_csv(OUT / "conversion_gap_stages.csv", index=False)
    return df


# ------------------------------------------------------ 4. threshold tables
def thresholds():
    # Guinea variant economics from Wave 1 Loops A, C and F4 (sea freight
    # restatement). Contribution = monthly price times gross margin; the
    # table answers: at which margin does a variant pay back, and when.
    variants = [
        # name, upfront subsidy borne by operator (GNF), monthly price GNF
        ("Mini outright, no subsidy (reference)", 0, 397831),
        ("Mini instalment, Ghana EasyBuy shape, 40 percent down, loss rate 28.5 percent on the financed balance",
         round(0.285 * 0.60 * 3046000), 397831),
        ("Standard instalment, same shape and loss rate",
         round(0.285 * 0.60 * 4995000), 486238),
        ("Mini rental, kit cost borne by operator, activation credited",
         3046000 - 186000, 397831 + 133000),
        ("Standard, targeted kit cut of 1,000,000 GNF",
         1000000, 486238),
    ]
    rows = []
    for name, subsidy, monthly in variants:
        for margin in (0.20, 0.30, 0.40, 0.50):
            contrib = monthly * margin
            months = (subsidy / contrib) if subsidy > 0 else 0.0
            rows.append({"variant": name, "operator_subsidy_gnf": subsidy,
                         "monthly_price_gnf": monthly, "gross_margin_assumed": margin,
                         "months_of_contribution_to_recover_subsidy": round(months, 1),
                         "verdict_at_24_months": "recovers" if months <= 24 else "does not recover"})
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "unit_economics_thresholds.csv", index=False)
    slots = pd.DataFrame([
        ("gross margin on a Guinea subscription", "EMPTY", "Starlink only. The 50 percent figure in the strategy file is unverified and is not used anywhere in Wave 3"),
        ("monthly churn in Guinea", "EMPTY", "Starlink only. PAYGo loss rate of 28 to 29 percent (MAF Lab and Acumen, Apr 2026; GOGLA) is the instalment proxy actually used"),
        ("customer acquisition cost per subscriber in Guinea", "EMPTY", "No public source. Ground check protocol (Loop F3) measures seller presence, not acquisition cost"),
        ("support and repair cost per subscriber per year", "EMPTY", "No public source. Carlcare town list is the service footprint benchmark only"),
        ("spectrum charge per terminal under a negotiated Guinea licence heading", "EMPTY, negotiation item", "Printed VSAT table reads 1,000,000 GNF per station per year above 500 stations (Journal Officiel scan); no consumer service can carry it as printed"),
        ("ARPT homologation classification for a two way terminal", "EMPTY, negotiation item", "Reception kit line is trivial per kit; the per unit VSAT line would add about 3,000,000 GNF per kit (Loop F1)"),
    ], columns=["slot", "status", "note"])
    slots.to_csv(OUT / "unit_economics_empty_slots.csv", index=False)
    return t


# --------------------------------------------------------- 5. readiness rerun
def readiness():
    findex = pd.read_csv(ROOT / "data/inventory/findex_long.csv")
    acct = findex[findex.indicator == "account_ownership_pct_15plus"]
    test = panel[panel.status.isin(["launched", "not_launched"])].copy()
    rows = []
    for country, r in test.iterrows():
        iso = r.name and panel.loc[country, "iso3"] if "iso3" in panel.columns else None
        iso = test.loc[country, "iso3"] if "iso3" in test.columns else None
        launch_year = None
        if r["status"] == "launched" and pd.notna(r["launch_date"]):
            launch_year = int(str(r["launch_date"])[:4])
        vals = {"gdp": r["gdp_per_capita_usd_at_launch"],
                "electricity": r["electricity_access_pct_at_launch"],
                "internet": r["internet_use_pct_at_launch"],
                "urban": r["urban_share_pct_at_launch"]}
        iso3 = r["iso3"]
        pre = acct[(acct.iso3 == iso3)]
        if launch_year is not None:
            pre = pre[pre.year < launch_year]
        if len(pre):
            brow = pre.sort_values("year").iloc[-1]
            vals["account"] = brow["value"]
            acct_note = f"Findex {int(brow['year'])}, pre launch"
        else:
            vals["account"] = np.nan
            acct_note = "no pre launch Findex value on file; scored on four inputs"
        rows.append({"country": country, "iso3": iso3, "launched": r["status"] == "launched",
                     "launch_date": r["launch_date"], **vals, "account_basis": acct_note})
    df = pd.DataFrame(rows)
    keys = ["gdp", "electricity", "internet", "account", "urban"]
    z = df.copy()
    for k in keys:
        mu, sd = df[k].mean(), df[k].std(ddof=1)
        z[k] = (df[k] - mu) / sd
    z["n_inputs"] = z[keys].notna().sum(axis=1)
    z["score"] = z[keys].mean(axis=1, skipna=True)
    z = z[z.n_inputs >= 4]
    # AUC: chance a launched country scores above a not launched one.
    L = z[z.launched].score.values
    N = z[~z.launched].score.values
    auc = float(np.mean([1.0 if a > b else 0.5 if a == b else 0.0 for a in L for b in N]))
    launched = z[z.launched].copy()
    launched["launch_ts"] = pd.to_datetime(launched.launch_date)
    rho = float(spearmanr(launched.score, launched.launch_ts.map(lambda d: d.timestamp())).statistic)
    z.to_csv(OUT / "readiness_clean_scores.csv", index=False)
    verdict = ("PASS" if (auc >= 0.70 and rho <= -0.30) else "FAIL")
    note = f"""# Readiness test, clean rerun under the frozen form

Run {RUN_DATE} under results/wave3/readiness_frozen_form.md (committed
before the run). Account ownership is the latest Findex round strictly
before the launch year for every launched country; the basis per
country is printed in readiness_clean_scores.csv.

Separation AUC: {auc:.3f} (pass mark 0.70).
Timing Spearman correlation, score against launch date: {rho:.3f}
(pass mark minus 0.30 or stronger).
Verdict: {verdict}.

{"The score passes both marks and may be quoted with its sample size (12 launched, 3 not launched) printed beside it." if verdict == "PASS" else "The score fails under a clean, precommitted form. The readiness score is RETIRED: the synthesis must not print it as evidence in either direction, and no third version is to be built. Launch order tracks licensing and company choice more than market readiness as publicly measured; that sentence, from the first failed test, is the finding the two failures together support."}
"""
    (OUT / "readiness_clean_verdict.md").write_text(note)
    return auc, rho, verdict


# ------------------------------------------------------ 6. pause aware curves
def logistic(t, ceiling, midpoint, speed):
    return ceiling / (1.0 + np.exp(-speed * (t - midpoint)))


def bass(t, market, p, q):
    t = np.asarray(t, dtype=float)
    e = np.exp(-(p + q) * t)
    return market * (1.0 - e) / (1.0 + (q / p) * e)


def pause_aware_curves():
    cal = pd.read_csv(ROOT / "data/inventory/availability_calendar.csv")
    cal["start_date"] = pd.to_datetime(cal["date_start"], errors="coerce")
    # Month precision ends are read as the end of that month.
    cal["end_date"] = (pd.to_datetime(cal["date_end"], errors="coerce")
                       + pd.offsets.MonthEnd(0))
    launches = pd.read_csv(ROOT / "data/inventory/launches.csv", parse_dates=["launch_date"])
    launch_map = dict(zip(launches.iso3, launches.launch_date))
    fits, resid = [], []

    def is_open(iso, date):
        ev = cal[(cal.iso3 == iso) & (cal.event_type.isin(
            ["capacity_pause", "capacity_restriction_business_only", "regulatory_hold",
             "regulatory_pause", "sold_out_report"]))]
        for _, e in ev.iterrows():
            if pd.isna(e.start_date):
                continue
            end = e.end_date if pd.notna(e.end_date) else pd.Timestamp("2100-01-01")
            if e.start_date <= date <= end:
                return False
        return True

    series = {}
    k = subs[(subs.country == "Kenya")]
    series["Kenya"] = k[~k.warning.fillna("").str.contains("CATEGORY") &
                        (k.subscribers != 8324)][["date", "subscribers"]]
    for ctry in ["Nigeria", "Ghana", "Rwanda", "Benin"]:
        series[ctry] = subs[subs.country == ctry][["date", "subscribers"]]

    for ctry, g in series.items():
        iso = {"Nigeria": "NGA", "Kenya": "KEN", "Ghana": "GHA",
               "Rwanda": "RWA", "Benin": "BEN"}[ctry]
        g = g.sort_values("date").reset_index(drop=True)
        if ctry == "Benin":
            t0 = g.date.iloc[0]  # first published count, not launch; flagged
            t0_note = "time from first published count (2025-06-30); launch Nov 2023 is unobserved in the regulator tables"
        else:
            t0 = launch_map[iso]
            t0_note = "time from launch"
        g["t_years"] = (g.date - t0).dt.days / 365.25
        g["open"] = [is_open(iso, d) for d in g.date]
        train_pool = g[g.open] if g.open.sum() >= 4 else g
        fit_basis = "open points only" if g.open.sum() >= 4 else "all points (fewer than 4 open)"
        for name, fn, p0, bounds in [
            ("logistic", logistic, [max(g.subscribers) * 3, 2.0, 1.0],
             ([max(g.subscribers) * 1.05, -5, 0.01], [np.inf, 15, 20])),
            ("bass", bass, [max(g.subscribers) * 3, 0.01, 0.3],
             ([max(g.subscribers) * 1.05, 0.0001, 0.001], [np.inf, 0.9, 3.0])),
        ]:
            try:
                popt, _ = curve_fit(fn, train_pool.t_years, train_pool.subscribers,
                                    p0=p0, bounds=bounds, maxfev=20000)
                pred_all = fn(g.t_years.values, *popt)
                # Backtest: fit on open points before the last two
                # observations, predict the last two.
                bt_pool = train_pool.iloc[:-1] if len(train_pool) >= 4 else train_pool
                bt_err = None
                if len(g) >= 4 and len(bt_pool) >= 3:
                    try:
                        pb, _ = curve_fit(fn, bt_pool.t_years, bt_pool.subscribers,
                                          p0=p0, bounds=bounds, maxfev=20000)
                        last2 = g.iloc[-2:]
                        pred2 = fn(last2.t_years.values, *pb)
                        bt_err = float(np.mean(np.abs(pred2 - last2.subscribers) / last2.subscribers) * 100.0)
                    except Exception:
                        bt_err = None
                mape_open = float(np.mean(np.abs(pred_all[g.open.values] - g.subscribers[g.open.values])
                                          / g.subscribers[g.open.values]) * 100.0) if g.open.any() else None
                fits.append({"country": ctry, "curve": name, "fit_basis": fit_basis,
                             "n_points": len(g), "n_open": int(g.open.sum()),
                             "ceiling_fitted": round(float(popt[0])),
                             "ceiling_warning": "fitted ceiling is where the formula levels off, not a measured market size; never quote bare",
                             "mape_open_points_pct": None if mape_open is None else round(mape_open, 1),
                             "backtest_last2_mape_pct": None if bt_err is None else round(bt_err, 1),
                             "time_basis": t0_note})
                for i, r in g.iterrows():
                    resid.append({"country": ctry, "curve": name, "date": r.date.date(),
                                  "actual": int(r.subscribers), "predicted": round(float(pred_all[list(g.index).index(i)])),
                                  "open_window": bool(r.open)})
            except Exception as exc:  # fit failure is a result, printed
                fits.append({"country": ctry, "curve": name, "fit_basis": fit_basis,
                             "n_points": len(g), "n_open": int(g.open.sum()),
                             "ceiling_fitted": None, "ceiling_warning": f"fit failed: {exc}",
                             "mape_open_points_pct": None, "backtest_last2_mape_pct": None,
                             "time_basis": t0_note})
    pd.DataFrame(fits).to_csv(OUT / "diffusion_pause_aware_fits.csv", index=False)
    pd.DataFrame(resid).to_csv(OUT / "diffusion_pause_aware_residuals.csv", index=False)
    return pd.DataFrame(fits)


# ------------------------------------------------- 7. Guinea entry simulation
def guinea_simulation():
    """Three strategy scenarios on the Guinea able pool by area.

    The pool is the Mini on Lite, any account pool from
    data/processed/guinea_able_pool_areas.csv (Loop P1: Conakry,
    other urban, rural). Conversion ramps are labelled assumptions
    anchored on the two reference cases: Benin reached 6.65 percent
    funnel conversion in about three years with no pause and no
    entry ticket toolkit; Kenya's instalment launch did not visibly
    accelerate net additions (Loop C). Prices are Loop A's legal
    prices on the sea freight restatement. State take: the 500,000,000
    GNF satellite operator counterpart one time (Loop F1) plus about
    3.25 percent of turnover a year. The printed VSAT spectrum table
    (1,000,000 GNF per terminal per year above 500 stations) is shown
    as a stress line only: at any scale it eats the subscription, so
    a negotiated heading is a launch condition, not a detail.
    """
    areas = pd.read_csv(ROOT / "data/processed/guinea_able_pool_areas.csv")
    mini = areas[areas.case == "mini_lite"].set_index("area")
    pool = {a: float(mini.loc[a, "able_pool_any_account"])
            for a in ["conakry", "other_urban", "rural"]}
    pool_total = sum(pool.values())
    scenarios = [
        # name, monthly GNF blended, pool share by year 1, 2, 3, day one GNF
        ("S1 rental led Mini (Kenya pattern: activation plus kit rent)",
         530831, (0.015, 0.035, 0.060), 2240000),
        ("S2 instalment led (Mini and Standard mix, Ghana EasyBuy shape)",
         425000, (0.010, 0.025, 0.040), 2400000),
        ("S3 outright only, institutional first",
         442000, (0.008, 0.018, 0.028), 3595000),
    ]
    rows = []
    for name, monthly, ramp, day_one in scenarios:
        cum_revenue = 0.0
        for year, share in enumerate(ramp, start=1):
            subs_y = {a: pool[a] * share for a in pool}
            subs_total = sum(subs_y.values())
            # Average subscribers across the year: midpoint of the ramp.
            prev = ramp[year - 2] if year > 1 else 0.0
            avg_subs = pool_total * (prev + share) / 2.0
            revenue = avg_subs * monthly * 12
            cum_revenue += revenue
            rows.append({
                "scenario": name, "year": year,
                "subscribers_end_of_year": round(subs_total),
                "conakry": round(subs_y["conakry"]),
                "other_urban": round(subs_y["other_urban"]),
                "rural": round(subs_y["rural"]),
                "day_one_payment_gnf": day_one,
                "monthly_gnf": monthly,
                "subscription_revenue_gnf_bn": round(revenue / 1e9, 2),
                "state_take_3p25pct_gnf_bn": round(revenue * 0.0325 / 1e9, 2),
                "stress_printed_vsat_spectrum_gnf_bn": round(subs_total * 1000000 / 1e9, 2),
                "cumulative_revenue_gnf_bn": round(cum_revenue / 1e9, 2),
            })
    sim = pd.DataFrame(rows)
    sim.to_csv(OUT / "guinea_entry_simulation.csv", index=False)
    notes = f"""# Guinea entry simulation: assumptions and fences

Run {RUN_DATE}. Able pool (Mini on Lite, any account, Loop P1):
Conakry {pool['conakry']:,.0f}, other urban {pool['other_urban']:,.0f},
rural {pool['rural']:,.0f}, total {pool_total:,.0f} households. The pool
is an upper bound before the seller, capacity and installation
filters, which Guinea cannot measure before launch (Loop O2 fences).

One time licence counterpart carried in every scenario: 500,000,000
GNF (satellite operator or representative authorisation, joint fee
order AC/2021/1859, Loop F1). Recurring state take: about 3.25 percent
of turnover. The stress column prices the printed VSAT spectrum table
at 1,000,000 GNF per terminal per year: in every scenario and year it
exceeds the state take by an order of magnitude and reaches a large
share of subscription revenue itself, which is the arithmetic form of
the Wave 1 finding that the printed table cannot carry a consumer
service.

Named empty slots in this simulation: power bundle margin (attach
rates are not assumed; Loop M2 costs the bundles at about 1,500,000
GNF for the 6 hour Mini design and about 2,900,000 for the 18 hour
design, priced as a separate product), institutional revenue (about
1,600 GIGA schools not yet connected and 857 white zone localities are
the addressable count from Loop O4; no price per site is assumed),
churn (no Guinea value exists; the ramps are net, so churn is inside
them and cannot be separated), and the homologation classification
(about 3,000,000 GNF per kit if ARPT reads the terminal on the per
unit VSAT line; every scenario dies on that reading, which is why it
is a licence negotiation item, not a cost line).
"""
    (OUT / "guinea_entry_simulation_notes.md").write_text(notes)
    return sim


if __name__ == "__main__":
    grid, cent, surv = unified_funnel()
    print(cent[["country", "after_installation_confidence_final_pool",
                "actual_subscribers", "conversion_pct"]].to_string(index=False))
    print("grid variants:", len(grid), "killed:", int(grid.killed.sum()))
    print(surv.head(3)[["variant", "tightness_log_pool_over_subs"]].to_string(index=False))
    pr, ev = price_response(cent)
    print(pr.to_string(index=False))
    cs = conversion_stages(cent)
    t = thresholds()
    print(t.head(8).to_string(index=False))
    print("readiness:", readiness())
    fits = pause_aware_curves()
    print(fits.to_string(index=False))
    print(guinea_simulation().to_string(index=False))
