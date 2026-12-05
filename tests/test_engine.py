"""Reproduction tests for the Decision Engine.

Run: .venv/bin/python tests/test_engine.py
Each test reads the committed output files and checks the numbers the
build report prints. A failure here means an output file and the
report have drifted apart.
"""

import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "results" / "engine"


def test_engine_reproduces_wave3_centrals():
    out = pd.read_csv(E / "country_engine_outputs.csv").set_index("country")
    expected = {"Nigeria": 3.50, "Kenya": 3.44, "Ghana": 7.49,
                "Rwanda": 7.70, "Benin": 5.65}
    for country, conv in expected.items():
        got = float(out.loc[country, "conversion_pct"])
        assert abs(got - conv) < 0.011, (country, got, conv)


def test_loocv_adopted_design_passes():
    df = pd.read_csv(E / "loocv_validation.csv")
    assert df.inside_factor_2.all(), df           # formal test: 5 of 5 inside factor 2
    assert df.floor_pass.all(), df
    assert df.abs_log_error.mean() <= 0.693
    # the variant selection diagnostic stays worse than the main test
    assert df.diagnostic_log_error.abs().mean() > df.abs_log_error.mean()


def test_cap_tests():
    caps = pd.read_csv(E / "cap_tests_full.csv").set_index(["shape", "cap_gnf"])
    row = caps.loc[("instalment", 500000)]
    assert int(row.subsidy_per_family_gnf) == 2325000
    assert int(row["break_even_month_margin_0.35"]) == 19
    assert int(row.separate_risk_line_gnf) == 520866
    row = caps.loc[("rental", 300000)]
    assert int(row.subsidy_per_family_gnf) == 2470831
    assert int(row["break_even_month_margin_0.25"]) == 22
    assert int(row.separate_risk_line_gnf) == 2860000


def test_dashboard_data_matches_simulator():
    dash = json.loads((E / "dashboard_data.json").read_text())
    scen = pd.read_csv(E / "simulator_scenarios.csv")
    assert len(dash["scenarios"]) == len(scen)
    base = [r for r in dash["scenarios"] if r["shape"] == "rental"
            and r["margin"] == 0.35 and not r["power_bundle"]
            and r["distribution_bn_per_year"] == 0.0
            and r["monthly_price_gnf"] == 530831]
    assert base and base[0]["subscribers_year_3"] == 17322


def test_no_dashes_in_user_facing_outputs():
    for name in ("VALIDATION.md", "ML_CHECK.md", "SIMULATOR.md"):
        text = (E / name).read_text()
        assert "—" not in text and "–" not in text, name


if __name__ == "__main__":
    for name, fn in sorted(list(globals().items())):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
