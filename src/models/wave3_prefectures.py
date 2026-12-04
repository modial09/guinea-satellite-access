"""Wave 3 loop W3-C: the Guinea entry simulation at prefecture level.

The area level simulation (wave3.py) is rebuilt per prefecture from
data/processed/guinea_prefecture_pool_power.csv (Loops Q file: each
prefecture's share of its region's Mini on Lite able pool, its HREA
electricity reliability and its power bundle band and cost). The
rental led scenario's year 3 ramp (6 percent of the pool) is applied
uniformly; a uniform ramp is a modelling choice, printed here,
because no prefecture level conversion evidence exists. Power bundle
attach shares are labelled assumptions by band: full power bundle
prefectures 100 percent (the kit does not work through the evening
without it), hybrid 50 percent, grid first 25 percent. Bundle prices
are Loop M2's Mini designs. Output: subscribers, subscription
revenue and bundle revenue per prefecture, the Wave 4 sequencing
input.

Run: .venv/bin/python src/models/wave3_prefectures.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "wave3"
ATTACH = {"full_power_bundle": 1.00, "hybrid_power": 0.50, "grid_first": 0.25}
RAMP_Y3 = 0.06
MONTHLY = 530831  # rental led blended monthly, wave3.py


def main():
    p = pd.read_csv(ROOT / "data/processed/guinea_prefecture_pool_power.csv")
    p = p.drop_duplicates("prefecture")
    pool = (p.region_pool_mini_lite_total_any_account
            * p.share_of_region_settlement_pop_pct / 100.0)
    out = pd.DataFrame({
        "prefecture": p.prefecture, "region": p.region,
        "able_pool_mini_lite": pool.round(0),
        "prplit_2025": p.prplit_2025_pop_weighted,
        "power_bundle_band": p.power_bundle_band,
        "bundle_cost_mini_gnf": p.bundle_cost_mini_gnf,
    })
    out["subscribers_y3_rental_led"] = (out.able_pool_mini_lite * RAMP_Y3).round(0)
    out["attach_share_assumed"] = out.power_bundle_band.map(ATTACH)
    out["bundle_buyers_y3"] = (out.subscribers_y3_rental_led
                               * out.attach_share_assumed).round(0)
    out["bundle_revenue_y3_gnf_bn"] = (
        out.bundle_buyers_y3 * out.bundle_cost_mini_gnf / 1e9).round(2)
    out["subscription_revenue_y3_gnf_bn"] = (
        out.subscribers_y3_rental_led * MONTHLY * 12 / 1e9).round(2)
    out = out.sort_values("subscribers_y3_rental_led", ascending=False)
    out.to_csv(OUT / "guinea_simulation_prefectures.csv", index=False)
    print(out.head(12).to_string(index=False))
    print("totals: pool", round(out.able_pool_mini_lite.sum()),
          "subs y3", round(out.subscribers_y3_rental_led.sum()),
          "bundle rev bn", round(out.bundle_revenue_y3_gnf_bn.sum(), 1),
          "subs rev bn (year run rate)", round(out.subscription_revenue_y3_gnf_bn.sum(), 1))


if __name__ == "__main__":
    main()
