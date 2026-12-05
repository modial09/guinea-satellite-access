"""The parameterised country engine.

One country enters as one row of data/engine/country_inputs.csv. The
engine runs that row through the programme filter funnel (the code in
src/models/funnel.py, unchanged) and returns:

- the able pool: households left after the electricity, kit
  affordability, monthly affordability, payment access, seller access,
  capacity and installation confidence filters, in that order;
- conversion, where a real subscriber count exists: actual
  subscribers divided by the able pool;
- a do nothing baseline path: the latest subscriber count carried
  forward three years at the country's own observed subscriber growth
  rate, capped at 25 percent a year and floored at zero, because the
  early growth rates in the panel (above 100 percent a year in
  Nigeria) are launch effects and cannot be extrapolated whole. The
  cap is a labelled assumption. Guinea has no legal subscribers, so
  its baseline is zero in every year.

The capacity filter uses the documented open share from the pause
exposure file where one exists (the Wave 3 rule, with the Loops T fix:
the documented share is passed always, including 1.0). Countries with
no pause record use the funnel central case labelled undocumented
share of 0.85.

Run: .venv/bin/python src/engine/country_engine.py
Outputs: results/engine/country_engine_outputs.csv and
results/engine/baseline_paths.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "models"))
import funnel as F  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import capacity as CAP  # noqa: E402

INPUTS = ROOT / "data" / "engine" / "country_inputs.csv"
CAPACITY_INPUTS = ROOT / "data" / "engine" / "capacity_inputs.csv"
OUT = ROOT / "results" / "engine"
BASELINE_CAP = 0.25  # labelled assumption, see module docstring
BASELINE_YEARS = (1, 2, 3)


def load_inputs() -> pd.DataFrame:
    return pd.read_csv(INPUTS).set_index("country")


def _row_for(country: str, inputs: pd.DataFrame) -> pd.Series:
    r = inputs.loc[country]
    return pd.Series({
        "households_est": float(r["households"]),
        "electricity_access_pct_at_launch": float(r["electricity_access_pct"]),
        "gdp_per_capita_usd_at_launch": float(r["gdp_per_capita_usd"]),
        "household_size_est": float(r["household_size"]),
        "account_ownership_pct_15plus": float(r["account_pct"]),
        "mobile_money_account_pct_15plus": float(r["mobile_money_pct"]),
    })


def run_country(country: str, inputs: pd.DataFrame, case: dict | None = None,
                kit_usd: float | None = None, monthly_usd: float | None = None) -> dict:
    """Run one country through the funnel. Returns stage counts and pool."""
    r = inputs.loc[country]
    case = case or dict(F.CENTRAL)
    case["gini"] = float(r["gini"])
    documented = {}
    if pd.notna(r["capacity_open_share"]):
        documented = {country: float(r["capacity_open_share"])}
    kit = float(r["kit_usd"]) if kit_usd is None else kit_usd
    monthly = float(r["monthly_usd"]) if monthly_usd is None else monthly_usd
    counts = F.run_funnel(country, _row_for(country, inputs), case,
                          documented, kit, monthly)
    return counts


def baseline_path(country: str, inputs: pd.DataFrame) -> dict:
    """Do nothing path: latest count grown at capped observed growth."""
    r = inputs.loc[country]
    if pd.isna(r["subscribers_latest"]):
        return {y: None for y in BASELINE_YEARS}
    base = float(r["subscribers_latest"])
    growth = 0.0
    if pd.notna(r["cagr_subscribers"]):
        growth = min(max(float(r["cagr_subscribers"]), 0.0), BASELINE_CAP)
    return {y: round(base * (1.0 + growth) ** y) for y in BASELINE_YEARS}


def load_capacity() -> pd.DataFrame:
    if CAPACITY_INPUTS.exists():
        return pd.read_csv(CAPACITY_INPUTS).set_index("country")
    return pd.DataFrame()


def main() -> None:
    inputs = load_inputs()
    capacity_inputs = load_capacity()
    rows, base_rows = [], []
    for country in inputs.index:
        r = inputs.loc[country]
        entry = {"country": country, "role": r["role"]}
        if pd.notna(r["households"]) and pd.notna(r["kit_usd"]) and pd.notna(r["account_pct"]):
            counts = run_country(country, inputs)
            pool = counts[F.STAGES[-1]]
            entry.update({s: round(counts[s]) for s in F.STAGES})
            entry["able_pool"] = round(pool)
            # Capacity stage (src/engine/capacity.py): an estimate
            # only, added after the funnel pool. It never changes
            # able_pool or conversion_pct; it reports the pool after
            # the capacity ceiling and, where a count exists, the
            # conversion against that smaller pool.
            if country in capacity_inputs.index and pd.notna(
                    capacity_inputs.loc[country, "land_area_km2"]):
                stage = CAP.apply_capacity_stage(
                    pool, float(capacity_inputs.loc[country, "land_area_km2"]))
                entry.update(stage)
                if pd.notna(r["subscribers_latest"]):
                    entry["conversion_pct_after_capacity_stage"] = round(
                        100.0 * float(r["subscribers_latest"])
                        / stage["pool_after_capacity_stage_central"], 2)
            if pd.notna(r["subscribers_latest"]):
                entry["actual_subscribers"] = int(r["subscribers_latest"])
                entry["subscribers_date"] = r["subscribers_date"]
                entry["conversion_pct"] = round(100.0 * float(r["subscribers_latest"]) / pool, 2)
            entry["status_note"] = "computed"
            if country == "Guinea":
                entry["pool_note"] = ("GDP funnel pool, for cross country comparison on one method. "
                                      "The Guinea survey build (EHCVM) pool is 240,716 households national "
                                      "and 288,708 by area; the simulator uses the survey build, and the two "
                                      "builds are never mixed inside one figure.")
        else:
            entry["status_note"] = "inputs incomplete; named in the build report, never filled by invention"
        rows.append(entry)
        path = baseline_path(country, inputs)
        base_rows.append({"country": country, "role": r["role"],
                          "baseline_year_1": path[1], "baseline_year_2": path[2],
                          "baseline_year_3": path[3],
                          "growth_used": ("capped observed CAGR" if pd.notna(r["subscribers_latest"]) else "")})
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "country_engine_outputs.csv", index=False)
    pd.DataFrame(base_rows).to_csv(OUT / "baseline_paths.csv", index=False)
    df = pd.DataFrame(rows)
    print(df[["country", "role", "able_pool", "actual_subscribers",
              "conversion_pct", "status_note"]].to_string(index=False))


if __name__ == "__main__":
    main()
