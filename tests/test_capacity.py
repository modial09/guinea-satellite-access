"""Tests for the capacity layer (src/engine/capacity.py).

Run: .venv/bin/python tests/test_capacity.py
The capacity layer is an estimate stage added after the funnel pool.
These tests check that it behaves as documented in
results/engine/CAPACITY.md, that its arithmetic matches the stated
method, and that it never moves the five measured conversions.
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "engine"))
import capacity as CAP  # noqa: E402

E = ROOT / "results" / "engine"


def test_capacity_arithmetic_matches_stated_method():
    # Kenya land area 580,880 square kilometres, the World Bank WDI
    # value held in data/engine/capacity_inputs.csv.
    cap = CAP.capacity_max_subscribers(580880.0, "central")
    expected = 8000 * 45.0 * 580880.0 / CAP.EARTH_SURFACE_KM2 * 1000.0 / 2.0
    assert abs(cap - expected) < 1.0, (cap, expected)
    # The range must be ordered: low below central below high.
    low = CAP.capacity_max_subscribers(580880.0, "low")
    high = CAP.capacity_max_subscribers(580880.0, "high")
    assert low < cap < high, (low, cap, high)


def test_capacity_stage_never_raises_a_pool():
    stage = CAP.apply_capacity_stage(100000.0, 580880.0)
    for case in ("low", "central", "high"):
        assert stage[f"pool_after_capacity_stage_{case}"] <= 100000.0
    assert stage["capacity_binds_central"] is False  # cap above this pool
    stage = CAP.apply_capacity_stage(500000.0, 580880.0)
    assert stage["capacity_binds_central"] is True
    assert stage["pool_after_capacity_stage_central"] == \
        stage["capacity_max_subscribers_central_estimate"]


def test_capacity_stage_in_engine_outputs():
    out = pd.read_csv(E / "country_engine_outputs.csv").set_index("country")
    # The five measured conversions must not move.
    expected = {"Nigeria": 3.50, "Kenya": 3.44, "Ghana": 7.49,
                "Rwanda": 7.70, "Benin": 5.65}
    for country, conv in expected.items():
        assert abs(float(out.loc[country, "conversion_pct"]) - conv) < 0.011
    # Central case: the capacity ceiling sits above every measured
    # country actual count, so it does not explain current counts.
    for country in expected:
        cap = float(out.loc[country, "capacity_max_subscribers_central_estimate"])
        assert cap > float(out.loc[country, "actual_subscribers"]), country
    # Documented central readings: it binds every computed market
    # except Guinea, whose pool sits just below its ceiling estimate.
    for country in ("Nigeria", "Kenya", "Ghana", "Rwanda", "Benin", "Senegal"):
        assert bool(out.loc[country, "capacity_binds_central"]) is True, country
    assert bool(out.loc["Guinea", "capacity_binds_central"]) is False
    # Low case honesty check: for Ghana and Rwanda the low ceiling
    # falls below the real count, so the low case cannot be a true
    # ceiling. CAPACITY.md prints this rather than hiding it.
    for country in ("Ghana", "Rwanda"):
        low_pool = float(out.loc[country, "pool_after_capacity_stage_low"])
        assert low_pool < float(out.loc[country, "actual_subscribers"]), country


def test_capacity_inputs_cover_every_engine_country():
    inputs = pd.read_csv(ROOT / "data" / "engine" / "country_inputs.csv")
    caps = pd.read_csv(ROOT / "data" / "engine" / "capacity_inputs.csv")
    assert set(inputs.country) == set(caps.country)
    assert caps.land_area_km2.notna().all()


def test_no_dashes_in_capacity_doc():
    text = (E / "CAPACITY.md").read_text()
    assert "—" not in text and "–" not in text


if __name__ == "__main__":
    for name, fn in sorted(list(globals().items())):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
