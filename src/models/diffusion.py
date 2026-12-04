"""Growth curve (diffusion) fits for Starlink adoption in five African markets.

Plain English summary
---------------------
A growth curve is a formula that starts slow, speeds up as neighbours copy
neighbours, then levels off at a ceiling. Two curves are fitted per country:

1. Logistic curve. Three numbers describe it: the ceiling (the level the
   count levels off at), the midpoint (the time, in years since launch, at
   which the count reaches half the ceiling) and the speed (how steeply the
   count climbs around the midpoint).

2. Bass model. A classic adoption formula, also with a ceiling (called the
   market size here). Two effects drive adoption. The company push effect
   (the p number) is adoption caused by the company itself, through
   advertising, availability and its own sales effort, acting on people who
   have not yet adopted. The copying effect (the q number) is adoption caused
   by people copying people who already use the service. Time is years since
   the launch date in data/inventory/launches.csv, so the Bass curve starts
   at zero subscribers at launch, as the formula requires.

Supply versus demand test
-------------------------
Some counts were taken while sign ups were paused or terminals were sold
out (data/inventory/pauses.csv). A pause can hold the count below the path
the curve would otherwise predict, and that gap is a supply shortfall, not
weak demand. Each observation is flagged pause affected or open (see
flag_pauses). Where at least 4 open points exist, the test fit uses open
points only and its predictions for pause windows are a genuine out of
sample check. Where fewer than 4 open points exist, the weaker version is
used: fit on all points and compare residuals in pause windows against
residuals in open windows. A residual is actual minus predicted.

Warnings that apply to every output
-----------------------------------
Ceilings fitted from 4 to 6 early points are unstable. A ceiling here is the
level the fitted formula happens to level off at, not a measured market
size, and it can move a lot when one more quarter of data arrives. Never
quote a ceiling without that warning.
Zimbabwe counts are the VSAT category: mostly Starlink but not Starlink
only. Never quote them as a pure Starlink count.
Rwanda's last point (2026-06-30) is labelled satellite subscriptions by the
source, not Starlink by name.
Guinea and Guinea-Bissau are different countries. Neither is in the
subscriber series fitted here; both are named only to keep that clear.

Sources: data/inventory/subscribers.csv (regulator counts via scope
section 5.1, recorded 2026-12-04), data/inventory/pauses.csv (scope
section 5.4, recorded 2026-12-04), data/inventory/launches.csv (scope
section 5, recorded 2026-12-04). Launch dates for Kenya, Ghana and
Zimbabwe are month precision only in the source.

Run from the repository root: .venv/bin/python src/models/diffusion.py
"""

from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

ROOT = Path(__file__).resolve().parents[2]
SUBS_PATH = ROOT / "data" / "inventory" / "subscribers.csv"
PAUSES_PATH = ROOT / "data" / "inventory" / "pauses.csv"
LAUNCH_PATH = ROOT / "data" / "inventory" / "launches.csv"
OUT_DIR = ROOT / "results" / "diffusion"

CEILING_WARNING = (
    "Ceiling fitted from 4 to 6 early points is unstable: it is where this "
    "formula levels off, not a measured market size, and it can move a lot "
    "when one more quarter arrives. Never quote it without this warning."
)
SERIES_WARNINGS = {
    "Zimbabwe": (
        "VSAT category: mostly Starlink but not Starlink only. "
        "Never quote as a pure Starlink count."
    ),
    "Rwanda": (
        "Last point (2026-06-30) is labelled satellite subscriptions by the "
        "source, not Starlink by name."
    ),
}

# Cities named in the 2024-10-25 multi city sell out snapshot in pauses.csv,
# mapped to the country each city belongs to.
SNAPSHOT_CITIES = {
    "Kenya": "Nairobi",
    "Nigeria": "Abuja, Lagos, Kano, Port Harcourt and Warri",
    "Zimbabwe": "Harare",
}
SNAPSHOT_DATE = pd.Timestamp("2024-10-25")


def logistic(t, ceiling, midpoint, speed):
    """Logistic curve: ceiling, midpoint (years since launch), speed."""
    return ceiling / (1.0 + np.exp(-speed * (t - midpoint)))


def bass_cumulative(t, market, p, q):
    """Bass cumulative adoption.

    market is the ceiling. p is the company push effect. q is the copying
    effect. t is years since launch, so the value at t = 0 is zero.
    """
    t = np.maximum(np.asarray(t, dtype=float), 0.0)
    e = np.exp(-(p + q) * t)
    return market * (1.0 - e) / (1.0 + (q / p) * e)


CURVES = {
    "logistic": {
        "func": logistic,
        "params": ["ceiling", "midpoint_years_since_launch", "speed_per_year"],
        # bounds builder and starting points are functions of (t, y)
        "bounds": lambda t, y: (
            [1.05 * y.max(), -2.0, 0.01],
            [20.0 * y.max(), 15.0, 5.0],
        ),
        "starts": lambda t, y: [
            [2.0 * y.max(), max(float(np.median(t)), 0.5), 0.8],
            [5.0 * y.max(), max(t.max(), 1.0), 0.4],
            [1.5 * y.max(), 0.5, 1.5],
        ],
    },
    "bass": {
        "func": bass_cumulative,
        "params": ["ceiling_market_size", "p_company_push", "q_copying"],
        "bounds": lambda t, y: (
            [1.05 * y.max(), 0.0001, 0.0001],
            [20.0 * y.max(), 1.0, 3.0],
        ),
        "starts": lambda t, y: [
            [2.0 * y.max(), 0.03, 0.4],
            [5.0 * y.max(), 0.01, 0.2],
            [1.5 * y.max(), 0.1, 0.8],
            [3.0 * y.max(), 0.005, 0.1],
        ],
    },
}


def fit_curve(curve_name, t, y):
    """Fit one curve. Returns (params array, status string).

    Several starting values are tried and the lowest sum of squared errors
    wins. If every start fails to converge, the failure is recorded and
    params is None. Nothing is forced.
    """
    spec = CURVES[curve_name]
    lower, upper = spec["bounds"](t, y)
    best = None
    errors = []
    for start in spec["starts"](t, y):
        start = np.clip(start, lower, upper)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                popt, _ = curve_fit(
                    spec["func"], t, y, p0=start,
                    bounds=(lower, upper), maxfev=40000,
                )
            pred = spec["func"](t, *popt)
            sse = float(np.sum((y - pred) ** 2))
            if best is None or sse < best[1]:
                best = (popt, sse)
        except Exception as exc:  # convergence failure is a recorded result
            errors.append(f"{type(exc).__name__}: {exc}")
    if best is None:
        return None, "failed: " + " | ".join(errors[:2])
    return best[0], "converged"


def flag_pauses(subs, pauses):
    """Flag each observation pause affected or open.

    Rule, stated so it can be checked. An observation is pause affected if
    its date falls inside a dated pause window for its own country
    (inclusive of both ends; an open ended window covers every later date).
    The 2024-10-25 multi city sell out is a one day snapshot, not a window,
    so it flags only the first observation on or after that date in each
    country whose cities are named (Kenya, Nigeria, Zimbabwe). That single
    flagged point is labelled snapshot affected in the reason text.
    """
    flags, reasons = [], []
    for _, row in subs.iterrows():
        date, country = row["date"], row["country"]
        hit = []
        country_windows = pauses[
            (pauses["iso3"] == row["iso3"]) & pauses["start_date"].notna()
        ]
        for _, w in country_windows.iterrows():
            end = w["end_date"]
            if date >= w["start_date"] and (pd.isna(end) or date <= end):
                hit.append(f"inside pause window {w['start_date'].date()} to "
                           f"{'open ended' if pd.isna(end) else end.date()}: "
                           f"{w['scope_of_pause']}")
        if country in SNAPSHOT_CITIES:
            first_after = subs[
                (subs["country"] == country) & (subs["date"] >= SNAPSHOT_DATE)
            ]["date"].min()
            if date == first_after:
                hit.append(
                    f"first observation on or after the 2024-10-25 multi city "
                    f"sell out snapshot ({SNAPSHOT_CITIES[country]} named sold out)"
                )
        flags.append("pause" if hit else "open")
        reasons.append("; ".join(hit) if hit else "no documented pause covers this date")
    out = subs.copy()
    out["pause_flag"] = flags
    out["pause_reason"] = reasons
    return out


def error_stats(y, pred):
    resid = y - pred
    rmse = float(np.sqrt(np.mean(resid ** 2)))
    mape = float(np.mean(np.abs(resid) / y) * 100.0)
    return rmse, mape


def fit_row(country, iso3, curve_name, fit_type, t, y, dates, extra=None):
    params, status = fit_curve(curve_name, t, y)
    row = {
        "country": country,
        "iso3": iso3,
        "curve": curve_name,
        "fit_type": fit_type,
        "n_points_fitted": len(y),
        "first_date_fitted": dates.min().date() if len(dates) else "",
        "last_date_fitted": dates.max().date() if len(dates) else "",
        "fit_status": status,
        "ceiling_estimate": np.nan,
        "ceiling_warning": CEILING_WARNING,
        "series_warning": SERIES_WARNINGS.get(country, ""),
        "param_2_name": CURVES[curve_name]["params"][1],
        "param_2_value": np.nan,
        "param_3_name": CURVES[curve_name]["params"][2],
        "param_3_value": np.nan,
        "rmse_subscribers": np.nan,
        "mape_percent": np.nan,
    }
    if extra:
        row.update(extra)
    if params is not None:
        lower, upper = CURVES[curve_name]["bounds"](t, y)
        at_bound = [
            CURVES[curve_name]["params"][i]
            for i, v in enumerate(params)
            if abs(v - lower[i]) < 1e-6 * max(1.0, abs(lower[i]))
            or abs(v - upper[i]) < 1e-6 * max(1.0, abs(upper[i]))
        ]
        row["params_at_bound"] = (
            "yes: " + ", ".join(at_bound) + " (a parameter on its bound means "
            "the data did not pin that number down)"
            if at_bound else "no"
        )
        row["ceiling_estimate"] = round(float(params[0]), 1)
        row["param_2_value"] = round(float(params[1]), 6)
        row["param_3_value"] = round(float(params[2]), 6)
        rmse, mape = error_stats(y, CURVES[curve_name]["func"](t, *params))
        row["rmse_subscribers"] = round(rmse, 1)
        row["mape_percent"] = round(mape, 2)
    return row, params, status


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    subs = pd.read_csv(SUBS_PATH, parse_dates=["date"])
    pauses = pd.read_csv(PAUSES_PATH, parse_dates=["start_date", "end_date"])
    launches = pd.read_csv(LAUNCH_PATH, parse_dates=["launch_date"])
    launch_map = dict(zip(launches["country"], launches["launch_date"]))
    subs = flag_pauses(subs, pauses)
    subs["t_years_since_launch"] = subs.apply(
        lambda r: (r["date"] - launch_map[r["country"]]).days / 365.25, axis=1
    )
    subs = subs.sort_values(["country", "date"]).reset_index(drop=True)

    fit_rows = []
    residual_rows = []
    backtest_summary = {}  # (country, curve) -> dict for the notes
    test_summary = {}      # country -> dict of evidence for the verdict

    for country, g in subs.groupby("country"):
        iso3 = g["iso3"].iloc[0]
        t_all = g["t_years_since_launch"].to_numpy(float)
        y_all = g["subscribers"].to_numpy(float)
        open_mask = (g["pause_flag"] == "open").to_numpy()
        n_open = int(open_mask.sum())
        # Strong test needs at least 4 open points for a 3 parameter curve.
        strong = n_open >= 4
        test_fit_type = "open_only" if strong else "all_points_weaker_test"

        per_curve_test = {}
        for curve_name in CURVES:
            # Full sample fit (the headline fit row).
            row, params_full, _ = fit_row(
                country, iso3, curve_name, "full_sample", t_all, y_all, g["date"])
            fit_rows.append(row)

            # Supply versus demand test fit.
            if strong:
                t_fit, y_fit, d_fit = t_all[open_mask], y_all[open_mask], g["date"][open_mask]
            else:
                t_fit, y_fit, d_fit = t_all, y_all, g["date"]
            trow, params_test, tstatus = fit_row(
                country, iso3, curve_name, test_fit_type, t_fit, y_fit, d_fit)
            fit_rows.append(trow)
            per_curve_test[curve_name] = (params_test, tstatus)

            # Backtest: Nigeria and Kenya fit on first 4, predict last 2.
            # Ghana fit on first 3, predict last 2, labelled thin.
            bt = None
            if country in ("Nigeria", "Kenya") and len(g) >= 6:
                bt = (4, "standard")
            elif country == "Ghana" and len(g) >= 5:
                bt = (3, "thin")
            if bt is not None:
                n_train, label = bt
                brow, bparams, bstatus = fit_row(
                    country, iso3, curve_name, f"backtest_train_first_{n_train}_{label}",
                    t_all[:n_train], y_all[:n_train], g["date"].iloc[:n_train])
                detail = ""
                mae = mape = np.nan
                if bparams is not None:
                    pred_bt = CURVES[curve_name]["func"](t_all[n_train:], *bparams)
                    err = y_all[n_train:] - pred_bt
                    mae = float(np.mean(np.abs(err)))
                    mape = float(np.mean(np.abs(err) / y_all[n_train:]) * 100.0)
                    detail = "; ".join(
                        f"{d.date()}: error {e:+.0f} subscribers ({e / a * 100:+.1f} percent)"
                        for d, e, a in zip(g["date"].iloc[n_train:], err, y_all[n_train:])
                    )
                    backtest_summary[(country, curve_name)] = {
                        "mae": mae, "mape": mape, "detail": detail, "label": label,
                        "status": bstatus,
                    }
                else:
                    backtest_summary[(country, curve_name)] = {
                        "mae": np.nan, "mape": np.nan, "detail": "",
                        "label": label, "status": bstatus,
                    }
                brow.update({
                    "backtest_n_train": n_train,
                    "backtest_n_test": len(g) - n_train,
                    "backtest_label": label,
                    "backtest_mae_subscribers": round(mae, 1) if mae == mae else np.nan,
                    "backtest_mape_percent": round(mape, 2) if mape == mape else np.nan,
                    "backtest_errors_detail": detail,
                })
                fit_rows.append(brow)

        # Residuals use the test fit (open only where the strong test runs,
        # all points for the weaker test), with the full fit shown alongside.
        for curve_name in CURVES:
            params_test, _ = per_curve_test[curve_name]
            _, params_full, _ = fit_row(
                country, iso3, curve_name, "full_sample", t_all, y_all, g["date"])
            for i, (_, obs) in enumerate(g.iterrows()):
                pred_test = (
                    float(CURVES[curve_name]["func"](t_all[i], *params_test))
                    if params_test is not None else np.nan
                )
                pred_full = (
                    float(CURVES[curve_name]["func"](t_all[i], *params_full))
                    if params_full is not None else np.nan
                )
                resid = obs["subscribers"] - pred_test
                residual_rows.append({
                    "country": country,
                    "iso3": iso3,
                    "date": obs["date"].date(),
                    "t_years_since_launch": round(float(t_all[i]), 3),
                    "actual_subscribers": int(obs["subscribers"]),
                    "curve": curve_name,
                    "fit_used_for_prediction": test_fit_type,
                    "test_version": "strong (fitted on open points only)"
                    if strong else "weaker (fitted on all points, residuals split by flag)",
                    "predicted_subscribers": round(pred_test, 1),
                    "residual_subscribers": round(float(resid), 1),
                    "residual_percent_of_actual": round(float(resid / obs["subscribers"] * 100), 2),
                    "predicted_full_sample_fit": round(pred_full, 1),
                    "pause_flag": obs["pause_flag"],
                    "pause_reason": obs["pause_reason"],
                    "series_warning": SERIES_WARNINGS.get(country, ""),
                    "source": obs["source"],
                })

        # Evidence for the verdict, from the logistic test fit (the Bass
        # numbers are reported in the notes as a cross check).
        lr = [r for r in residual_rows
              if r["country"] == country and r["curve"] == "logistic"]
        pause_pct = [r["residual_percent_of_actual"] for r in lr if r["pause_flag"] == "pause"]
        open_pct = [r["residual_percent_of_actual"] for r in lr if r["pause_flag"] == "open"]
        test_summary[country] = {
            "n": len(g), "n_open": n_open, "n_pause": len(g) - n_open,
            "strong": strong,
            "mean_pause_pct": float(np.mean(pause_pct)) if pause_pct else None,
            "mean_open_pct": float(np.mean(open_pct)) if open_pct else None,
            "pause_pct": pause_pct, "open_pct": open_pct,
            "first": g["date"].min().date(), "last": g["date"].max().date(),
        }

    fits = pd.DataFrame(fit_rows)
    residuals = pd.DataFrame(residual_rows)
    fits.to_csv(OUT_DIR / "diffusion_fits.csv", index=False)
    residuals.to_csv(OUT_DIR / "diffusion_residuals.csv", index=False)

    # Print the evidence the notes are built from, so the run is checkable.
    print(fits.to_string(index=False))
    print()
    for country, s in test_summary.items():
        print(country, s)
    print()
    for key, v in backtest_summary.items():
        print(key, v)
    return test_summary, backtest_summary, fits, residuals


if __name__ == "__main__":
    main()
