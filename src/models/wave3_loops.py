"""Wave 3 continuation loops, 5 December 2026.

Loop W3-A: country comparison rerun on Wave 2 data. The original
comparison family had five countries. Wave 2 added Benin, Botswana
and Cabo Verde counts, so the comparison is rerun on eight countries
(Zimbabwe flagged and reported both ways), with pause exposure added
as a predictor beside the access pair. With seven to eight countries
this is pattern description, not proof, and the file says so.

Loop W3-B: fibre served filter prototype for Ghana. Wave 1 Loop E1
bounded Greater Accra's fibre overlap at 70 to 100 percent of its
able pool, and the panel notes Greater Accra holds about 40 percent
of Ghana's subscribers. The prototype removes 70, 85 and 100 percent
of an Accra sized slice (40 percent, flagged share) of Ghana's
unified funnel pool and recomputes conversion. It is a prototype of
the filter the synthesis needs, not the filter itself: the true
Accra share of the pool is not published.

Run: .venv/bin/python src/models/wave3_loops.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "models"))
OUT = ROOT / "results" / "wave3"

panel = pd.read_csv(ROOT / "data/inventory/panel.csv").set_index("country")
pause_exp = pd.read_csv(ROOT / "data/processed/pause_exposure.csv").set_index("iso3")

# Latest counts for the added countries, from subscribers.csv via the
# Wave 2 extension (Benin ARCEP primary; Botswana secondary flagged;
# Cabo Verde derived from a published share, flagged).
ADDED = {
    "Benin": (3063.0, "2026-09-30", 14462724.0, "ARCEP primary"),
    "Botswana": (8075.0, "2025-03-31", 2521139.0, "secondary, BOCRA via Space in Africa"),
    "Cabo Verde": (4352.0, "2026-06-30", 524877.0, "derived from ARME published share"),
}


def loop_a():
    rows = []
    for c in ["Nigeria", "Kenya", "Ghana", "Rwanda", "Zimbabwe"]:
        r = panel.loc[c]
        rows.append({"country": c, "iso3": r["iso3"],
                     "adoption_per_million": float(r["adoption_per_million"]),
                     "electricity": float(r["electricity_access_pct_at_launch"]),
                     "internet": float(r["internet_use_pct_at_launch"]),
                     "pause_exposure_any": float(pause_exp.loc[r["iso3"], "pause_exposure_any"]),
                     "count_basis": "regulator, original panel"})
    for c, (subs_n, date, pop, basis) in ADDED.items():
        r = panel.loc[c]
        rows.append({"country": c, "iso3": r["iso3"],
                     "adoption_per_million": subs_n / pop * 1e6,
                     "electricity": float(r["electricity_access_pct_at_launch"]),
                     "internet": float(r["internet_use_pct_at_launch"]),
                     "pause_exposure_any": float(pause_exp.loc[r["iso3"], "pause_exposure_any"]),
                     "count_basis": basis})
    df = pd.DataFrame(rows)
    df["log_adoption"] = np.log(df.adoption_per_million)

    def ridge_loocv(frame, cols, alpha):
        X = frame[cols].values.astype(float)
        mu, sd = X.mean(axis=0), X.std(axis=0, ddof=1)
        Xs = (X - mu) / sd
        y = frame.log_adoption.values
        errs = []
        for i in range(len(frame)):
            m = np.ones(len(frame), bool); m[i] = False
            A = Xs[m].T @ Xs[m] + alpha * np.eye(len(cols))
            b = np.linalg.solve(A, Xs[m].T @ (y[m] - y[m].mean()))
            pred = y[m].mean() + Xs[i] @ b
            errs.append(y[i] - pred)
        return float(np.mean(np.abs(errs)))

    out = []
    for label, frame in [("with_zimbabwe", df), ("without_zimbabwe", df[df.country != "Zimbabwe"])]:
        for cols, name in [(["electricity", "internet"], "access_pair"),
                           (["electricity", "internet", "pause_exposure_any"], "access_pair_plus_pause"),
                           (["pause_exposure_any"], "pause_only")]:
            for alpha in (1.0, 10.0):
                out.append({"sample": label, "n": len(frame), "predictors": name,
                            "ridge_alpha": alpha,
                            "loocv_mae_log_points": round(ridge_loocv(frame, cols, alpha), 3),
                            "basis": "pattern description on 7 to 8 countries, not proof"})
    res = pd.DataFrame(out)
    df.to_csv(OUT / "comparison_wave3_countries.csv", index=False)
    res.to_csv(OUT / "comparison_wave3_loocv.csv", index=False)
    return df, res


def loop_b():
    cent = pd.read_csv(OUT / "unified_funnel_central.csv").set_index("country")
    pool = float(cent.loc["Ghana", "after_installation_confidence_final_pool"])
    subs_n = 22706.0
    rows = []
    for fibre_share in (0.0, 0.70, 0.85, 1.00):
        accra_slice = pool * 0.40
        adj_pool = pool - accra_slice * fibre_share
        rows.append({"fibre_overlap_in_accra_slice": fibre_share,
                     "accra_share_of_pool_assumed": 0.40,
                     "adjusted_pool": round(adj_pool),
                     "conversion_pct": round(100.0 * subs_n / adj_pool, 2),
                     "basis": "prototype: Accra slice share flagged from the panel subscriber note (Greater Accra about 40 percent of subscribers); overlap bounds from Wave 1 Loop E1"})
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "ghana_fibre_filter_prototype.csv", index=False)
    return res


if __name__ == "__main__":
    df, res = loop_a()
    print(df[["country", "adoption_per_million", "pause_exposure_any"]].round(1).to_string(index=False))
    print(res.to_string(index=False))
    print(loop_b().to_string(index=False))
