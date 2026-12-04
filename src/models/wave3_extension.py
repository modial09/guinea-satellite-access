"""Wave 3 extension loops (Loops S), 5 December 2026.

Four attacks on the Wave 3 build, run after Wave 3 closed:

S1. Sensitivity attack on the unified funnel. Every funnel parameter
    is varied one at a time inside the range the programme itself
    already uses (the funnel's LOW and HIGH cases in funnel.py, the
    price response step of plus or minus 25 percent, and the flagged
    input ranges Wave 3 printed for Benin and Rwanda). Output: per
    country, the conversion at each end of each range, so the single
    assumption that moves each conversion most is a computed fact,
    not an impression.
S2. Ghana fibre filter, second version: a grid over the Accra share
    of the pool and the fibre overlap inside that slice, plus the
    same filter shape applied to Guinea's Conakry slice.
S3. Guinea entry simulation stress: the three Wave 3 scenarios
    rerun on the Loops R census band pools and on the mobile money
    only pool, and scored against the rental margin kill condition
    from the threshold table.
S4. Nigeria payment basis: conversion as a function of the effective
    payment access rate between the mobile money rate (32.8 percent)
    and the any account rate (63.3 percent), Findex 2024.

Run: .venv/bin/python src/models/wave3_extension.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "models"))
import funnel as F  # noqa: E402
import wave3 as W  # noqa: E402

OUT = ROOT / "results" / "wave3"
COUNTRIES = W.OBSERVED6
SUBS = {c: W.latest_subs(c) for c in COUNTRIES}


def pool(country, case=None, kit=None, monthly=None, cap=None, row=None):
    """Final pool with an explicit capacity share.

    The case passed is always a fresh dict, never funnel.LOW or
    funnel.HIGH themselves, because funnel.capacity_rate tests the
    case by identity for those two objects. With a copied case it
    returns the documented share exactly as given. Loops T
    correction, 5 December 2026: Wave 3 originally passed no
    documented entry for Rwanda and Benin, so the funnel used the
    undocumented capacity value of 0.85 while the central file
    printed 1.0. wave3.py is fixed to pass the pause exposure open
    share always, so the effective share here is CAP_OPEN itself
    (1.0 for Rwanda and Benin) and the base conversions reproduce
    the corrected central file (Rwanda 7.76, Benin 5.65). The
    0.70 to 1.00 range is still run below as a sensitivity.
    """
    case = dict(F.CENTRAL) if case is None else dict(case)
    kit0, mon0 = W.PRICES[country]
    kit = kit0 if kit is None else kit
    monthly = mon0 if monthly is None else monthly
    row = W.row_for(country) if row is None else row
    if cap is None:
        cap = W.CAP_OPEN[country]
    counts = F.run_funnel(country, row, case, {country: cap}, kit, monthly)
    return counts[F.STAGES[-1]]


def conv(country, **kw):
    return 100.0 * SUBS[country] / pool(country, **kw)


# ------------------------------------------------------------- S1 tornado
def sensitivity():
    base = {c: conv(c) for c in COUNTRIES}
    rows = []

    def add(country, parameter, low_label, high_label, low_kw, high_kw,
            basis):
        lo = conv(country, **low_kw)
        hi = conv(country, **high_kw)
        rows.append({
            "country": country, "parameter": parameter,
            "range_tested": f"{low_label} to {high_label}",
            "conversion_at_low_pct": round(lo, 2),
            "conversion_at_high_pct": round(hi, 2),
            "central_conversion_pct": round(base[country], 2),
            "swing_points": round(abs(hi - lo), 2),
            "swing_ratio_high_over_low": round(max(lo, hi) / min(lo, hi), 2),
            "basis": basis,
        })

    case_ranges = [
        ("kit_threshold", 0.10, 0.25,
         "funnel.py sensitivity range, kit cost spread over 12 months plus monthly plan as a share of monthly income"),
        ("monthly_threshold", 0.05, 0.15,
         "funnel.py sensitivity range, monthly plan as a share of monthly income"),
        ("income_adjustment", 0.6, 0.8,
         "funnel.py range, share of GDP per person treated as household income"),
        ("gini", 0.35, 0.45,
         "funnel.py assumed Gini range where no sourced Gini is held"),
        ("seller_access", 0.4, 0.8,
         "funnel.py labelled range, no public source"),
        ("installation_confidence", 0.5, 0.9,
         "funnel.py labelled range, no public source"),
    ]
    for c in COUNTRIES:
        for param, lo_v, hi_v, basis in case_ranges:
            add(c, param, lo_v, hi_v,
                {"case": {**F.CENTRAL, param: lo_v}},
                {"case": {**F.CENTRAL, param: hi_v}}, basis)
        # Payment basis: a discrete switch, not a range.
        add(c, "payment_basis", "mobile_money_only", "any_account",
            {"case": {**F.CENTRAL, "payment_basis": "mobile_money"}},
            {"case": {**F.CENTRAL, "payment_basis": "account"}},
            "Findex 2024 account ownership against mobile money ownership, panel.csv")
        # Capacity: paused markets move a tenth either way, the same
        # step funnel.capacity_rate applies between its cases. The
        # two reference cases are tested on the undocumented range
        # itself, 0.70 to 1.00, as a stress on their corrected
        # central share of 1.0 (Loops T correction).
        if W.CAP_OPEN[c] < 1.0:
            cap0 = W.CAP_OPEN[c]
            add(c, "capacity_open_share", round(max(0.0, cap0 - 0.10), 3),
                round(min(1.0, cap0 + 0.10), 3),
                {"cap": max(0.0, cap0 - 0.10)}, {"cap": min(1.0, cap0 + 0.10)},
                "pause_exposure.csv capacity share, plus or minus the funnel's own case step of a tenth")
        else:
            add(c, "capacity_open_share_effective", 0.70, 1.00,
                {"cap": 0.70}, {"cap": 1.00},
                "No documented pause: central share is the pause exposure open share 1.0 after the Loops T fix; the undocumented range 0.70 to 1.00 is run as a stress only")
        # Prices: the Wave 3 price response step.
        kit0, mon0 = W.PRICES[c]
        add(c, "kit_price_usd", "minus_25pct", "plus_25pct",
            {"kit": kit0 * 0.75}, {"kit": kit0 * 1.25},
            "Wave 3 price response step, panel snapshot prices of 16 June 2026")
        add(c, "monthly_price_usd", "minus_25pct", "plus_25pct",
            {"monthly": mon0 * 0.75}, {"monthly": mon0 * 1.25},
            "Wave 3 price response step, panel snapshot prices of 16 June 2026")

    # Flagged country inputs Wave 3 itself printed ranges for.
    ben = W.panel.loc["Benin"].copy()
    for hh in (4.5, 5.2):
        r = ben.copy()
        r["household_size_est"] = hh
        r["households_est"] = float(r["population_total_at_launch"]) / hh
        if hh == 4.5:
            ben_lo = conv("Benin", row=r)
        else:
            ben_hi = conv("Benin", row=r)
    rows.append({
        "country": "Benin", "parameter": "household_size_estimate",
        "range_tested": "4.5 to 5.2 (central 4.8, estimate flagged in wave3.py)",
        "conversion_at_low_pct": round(ben_lo, 2),
        "conversion_at_high_pct": round(ben_hi, 2),
        "central_conversion_pct": round(base["Benin"], 2),
        "swing_points": round(abs(ben_hi - ben_lo), 2),
        "swing_ratio_high_over_low": round(max(ben_lo, ben_hi) / min(ben_lo, ben_hi), 2),
        "basis": "Household size is an estimate in wave3.py; it moves both the household count and mean household income",
    })
    for c, lo_fx, hi_fx in [("Benin", 550.0, 650.0), ("Rwanda", 1300.0, 1600.0)]:
        if c == "Benin":
            k_lo, m_lo = 400000 / hi_fx, 30000 / hi_fx   # high rate, low USD price
            k_hi, m_hi = 400000 / lo_fx, 30000 / lo_fx
            note = "Ecofin November 2023 launch prices in CFA francs at the flagged exchange range Wave 3 printed"
        else:
            k_lo, m_lo = 549000 / hi_fx, 60000 / hi_fx
            k_hi, m_hi = 549000 / lo_fx, 60000 / lo_fx
            note = "Real June 2026 prices in Rwandan francs (Wave 1 Loop B) at the flagged exchange range Wave 3 printed"
        lo = conv(c, kit=k_lo, monthly=m_lo)
        hi = conv(c, kit=k_hi, monthly=m_hi)
        rows.append({
            "country": c, "parameter": "exchange_rate_on_local_prices",
            "range_tested": f"{lo_fx:.0f} to {hi_fx:.0f} per USD",
            "conversion_at_low_pct": round(hi, 2),
            "conversion_at_high_pct": round(lo, 2),
            "central_conversion_pct": round(base[c], 2),
            "swing_points": round(abs(hi - lo), 2),
            "swing_ratio_high_over_low": round(max(lo, hi) / min(lo, hi), 2),
            "basis": note + "; conversion_at_low is the high local price end and conversion_at_high the low local price end",
        })

    df = pd.DataFrame(rows)
    df.to_csv(OUT / "sensitivity_attack.csv", index=False)
    biggest = (df.sort_values("swing_points", ascending=False)
                 .groupby("country").head(1))
    biggest.to_csv(OUT / "sensitivity_biggest_mover.csv", index=False)
    return df, biggest, base


# ------------------------------------------------- S2 fibre filter, v2
def fibre_filter():
    rows = []
    ghana_pool = pool("Ghana")
    ghana_subs = SUBS["Ghana"]
    for share in (0.30, 0.40, 0.50):
        for overlap in (0.0, 0.50, 0.70, 0.85, 1.00):
            adj = ghana_pool * (1.0 - share * overlap)
            rows.append({
                "market": "Ghana", "slice": "Greater Accra share of pool",
                "slice_share_of_pool": share, "fibre_overlap_in_slice": overlap,
                "adjusted_pool": round(adj),
                "conversion_pct": round(100.0 * ghana_subs / adj, 2),
                "basis": "Prototype v2: slice share flagged (panel note puts Greater Accra at about 40 percent of subscribers, not of the pool); overlap bounds from Wave 1 Loop E1 (70 to 100 percent inside fibre reach)",
            })
    # Guinea: the same filter shape on the Conakry slice of the
    # Loops P area pool. Conakry holds 107,903 of 288,708 able
    # households; the seven licensed providers of Loop N sell fibre
    # or local radio loop in Conakry only, at 380,000 to 800,000 GNF
    # a month, so the filter can only bite inside that slice.
    guinea_pool_total = 288708.0
    conakry = 107903.0
    share = conakry / guinea_pool_total
    for overlap in (0.0, 0.50, 0.70, 0.85, 1.00):
        adj = guinea_pool_total - conakry * overlap
        rows.append({
            "market": "Guinea (pool, no subscribers yet)",
            "slice": "Conakry share of the Loops P area pool",
            "slice_share_of_pool": round(share, 3), "fibre_overlap_in_slice": overlap,
            "adjusted_pool": round(adj),
            "conversion_pct": "",
            "basis": "Pool effect only: at the Wave 3 rental led ramp of 6 percent of the pool by year 3, subscribers move in proportion to the adjusted pool; overlap in Conakry is unmeasured, the grid states what each value would do",
        })
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "fibre_filter_v2.csv", index=False)
    return df


# ------------------------------------------- S3 simulation stress test
def simulation_stress():
    # Rental recovery months by margin, from the Wave 3 threshold
    # table inputs: subsidy 2,860,000 GNF, monthly 530,831 GNF.
    subsidy, monthly = 2860000.0, 530831.0
    recovery = {m: subsidy / (monthly * m) for m in (0.20, 0.25, 0.30, 0.40, 0.50)}
    # Pool variants for the simulation. The Wave 3 simulation runs
    # on the Loops P area pool of 288,708. The Loops R census band
    # was built on the national build (240,716 central, band about
    # 224,000 to 300,000); the factors below carry that band onto
    # the area pool as a labelled scaling, not a rebuild.
    pools = {
        "area_pool_central_288708": 288708.0,
        "census_band_low_scaled": 288708.0 * 224067 / 240716,
        "census_band_high_scaled": 288708.0 * 300209 / 240716,
        "mobile_money_only_scaled": 288708.0 * 172513 / 240716,
        "census_low_and_mobile_money": 288708.0 * 160582 / 240716,
    }
    ramps = {
        "S1 rental led": 0.060, "S2 instalment led": 0.040,
        "S3 outright institutional first": 0.028,
    }
    rows = []
    for pname, p in pools.items():
        for sname, ramp in ramps.items():
            rows.append({
                "pool_variant": pname, "pool_households": round(p),
                "scenario": sname, "year3_ramp_share_of_pool": ramp,
                "subscribers_end_year3": round(p * ramp),
                "basis": "Wave 3 ramps held fixed; only the pool moves. Census variants are the Loops R factors applied to the area pool, labelled scaling",
            })
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "guinea_simulation_stress.csv", index=False)
    return df, recovery


# --------------------------------------------- S4 Nigeria payment basis
def nigeria_payment():
    row = W.panel.loc["Nigeria"]
    acct = float(row["account_ownership_pct_15plus"]) / 100.0
    mm = float(row["mobile_money_account_pct_15plus"]) / 100.0
    pool_acct = pool("Nigeria")
    rows = []
    for eff in (mm, 0.40, 0.45, 0.50, 0.55, acct):
        p = pool_acct * eff / acct
        rows.append({
            "effective_payment_access_rate": round(eff, 4),
            "pool": round(p),
            "conversion_pct": round(100.0 * SUBS["Nigeria"] / p, 2),
            "basis": "Pool scales in proportion to the payment rate because the payment filter is a single multiplication after affordability; rates are Findex 2024 (mobile money 32.8 percent, any account 63.3 percent)",
        })
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "nigeria_payment_basis.csv", index=False)
    return df


if __name__ == "__main__":
    df, biggest, base = sensitivity()
    print("central conversions:", {c: round(base[c], 2) for c in COUNTRIES})
    print(biggest[["country", "parameter", "conversion_at_low_pct",
                   "conversion_at_high_pct", "swing_points"]].to_string(index=False))
    print(fibre_filter().to_string(index=False))
    stress, recovery = simulation_stress()
    print(stress.to_string(index=False))
    print("rental recovery months by margin:",
          {m: round(v, 1) for m, v in recovery.items()})
    print(nigeria_payment().to_string(index=False))
