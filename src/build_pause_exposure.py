#!/usr/bin/env python3
"""Build the Wave 3 pause exposure dataset.

Implements Loop I5 Rule 1 of the programme work log (4 Dec 2026): every
launched market in the comparison set carries a pause exposure variable,
documented pause or sales halt months divided by months since launch.

Inputs (data/inventory/):
  availability_calendar.csv  launches plus all dated pause, halt, hold,
                             waitlist and licence events, one row per event
  subscribers.csv            the regulator subscriber series per market

Output (data/processed/):
  pause_exposure.csv         one row per market

Method, stated so Wave 3 can defend or change it:
  * The exposure window runs from the launch month to the month of the
    market's last subscriber observation, inclusive, in whole calendar
    months. Events after the last observation are listed in the notes
    and contribute no months.
  * A month counts once per type even if several cities paused in it
    (union of months, not a sum over cities). City scope is preserved
    in the source files and summarised in the notes.
  * Types: capacity (capacity_pause, sold_out_report), regulatory
    (regulatory_hold, regulatory_pause), restriction (waitlist,
    capacity_restriction_business_only). licence_event rows are not
    sales pauses and contribute no months. no_event_found rows are the
    documented negative.
  * An event with no end date is counted to the end of the window and
    flagged: its month count is an upper bound, because no reopening
    was documented, not because the pause is known to have run that
    long.
  * Markets with events but no Starlink subscriber series (Malawi,
    Senegal) are carried with has_subscriber_series = no and no
    exposure ratio, so the file is the complete event picture and
    Wave 3 filters on the flag.
  * Tanzania is excluded entirely: its only series row is a satellite
    category total and Starlink held no TCRA licence at that date
    (see the warning column in subscribers.csv).
"""

import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INV = ROOT / "data" / "inventory"
OUT = ROOT / "data" / "processed" / "pause_exposure.csv"

CAPACITY = {"capacity_pause", "sold_out_report"}
REGULATORY = {"regulatory_hold", "regulatory_pause"}
RESTRICTION = {"waitlist", "capacity_restriction_business_only"}


def month_index(y, m):
    return y * 12 + (m - 1)


def parse_month(s, is_start):
    """Parse a YYYY-MM or YYYY-MM-DD string to a month index."""
    if not s:
        return None
    parts = s.split("-")
    return month_index(int(parts[0]), int(parts[1]))


def months_between(a, b):
    return b - a + 1


def main():
    cal = list(csv.DictReader(open(INV / "availability_calendar.csv")))
    subs = list(csv.DictReader(open(INV / "subscribers.csv")))

    # Series windows per market from subscribers.csv
    series = {}
    for r in subs:
        if r["iso3"] == "TZA":
            continue  # category total, Starlink not licensed; see docstring
        s = series.setdefault(r["iso3"], {"country": r["country"], "dates": []})
        s["dates"].append(r["date"])
    for s in series.values():
        s["first"] = min(s["dates"])
        s["last"] = max(s["dates"])
        s["n"] = len(s["dates"])

    launches = {}
    events = {}
    for r in cal:
        if r["event_type"] == "launch":
            launches[r["iso3"]] = r["date_start"]
        else:
            events.setdefault(r["iso3"], []).append(r)
    for r in csv.DictReader(open(INV / "launches.csv")):
        if r["launch_date"] and r["iso3"] not in launches:
            launches[r["iso3"]] = r["launch_date"]
    # Launch months evidenced in the programme work log but not yet in
    # launches.csv (which marks both unverified). Month precision.
    overrides = {
        "BEN": ("2023-11", "Launch November 2023, Ecofin Agency launch reporting (work log Loops I1, I5, K1)."),
        "BWA": ("2024-08", "Launch August 2024 (work log Loop I1, Mmegi reporting of the February 2025 distributor announcement)."),
    }
    override_notes = {}
    for iso, (d, note) in overrides.items():
        if iso not in launches:
            launches[iso] = d
            override_notes[iso] = note

    rows = []
    isos = sorted(set(list(series) + list(events)))
    for iso in isos:
        launch = launches.get(iso, "")
        launch_mi = parse_month(launch, True)
        has_series = iso in series
        if has_series:
            last_mi = parse_month(series[iso]["last"], False)
            window = months_between(launch_mi, last_mi)
        else:
            last_mi = None
            window = ""

        cap, reg, res = set(), set(), set()
        open_ended = []
        after_obs = []
        notes = []
        if iso in override_notes:
            notes.append("Launch month from work log evidence: " + override_notes[iso])
        for e in events.get(iso, []):
            et = e["event_type"]
            if et in ("no_event_found", "licence_event"):
                if et == "licence_event":
                    notes.append(
                        f"Licence event {e['date_start']} ({e['area']}): not a sales pause, no months counted."
                    )
                continue
            start = parse_month(e["date_start"], True)
            end = parse_month(e["date_end"], False)
            label = f"{e['area']} {et} from {e['date_start']}"
            if last_mi is not None and start > last_mi:
                after_obs.append(label + " (after last subscriber observation; no months counted)")
                continue
            if end is None and et == "sold_out_report":
                # A dated sold out report with no documented reopening is
                # a point observation, not a pause of unknown length.
                end = start
                notes.append(
                    f"{label}: point report with no documented end, counted as its start month only."
                )
            elif end is None:
                end = last_mi if last_mi is not None else start
                open_ended.append(label)
            if last_mi is not None:
                end = min(end, last_mi)
            target = cap if et in CAPACITY else reg if et in REGULATORY else res
            for mi in range(start, end + 1):
                target.add(mi)
        any_m = cap | reg | res
        if has_series:
            exp_any = round(len(any_m) / window, 3) if window else ""
            exp_cap = round(len(cap) / window, 3) if window else ""
        else:
            exp_any = exp_cap = ""
        if open_ended:
            notes.append(
                "Open ended events counted to the window end, so their months are an upper bound: "
                + "; ".join(open_ended)
                + "."
            )
        if after_obs:
            notes.append("Events after the last observation: " + "; ".join(after_obs) + ".")
        rows.append(
            {
                "country": (series.get(iso) or {}).get("country")
                or next(e["country"] for e in cal if e["iso3"] == iso),
                "iso3": iso,
                "has_subscriber_series": "yes" if has_series else "no",
                "series_points": series[iso]["n"] if has_series else 0,
                "launch_date": launch,
                "series_first_obs": series[iso]["first"] if has_series else "",
                "series_last_obs": series[iso]["last"] if has_series else "",
                "months_in_window": window,
                "pause_months_capacity": len(cap) if has_series else "",
                "pause_months_regulatory": len(reg) if has_series else "",
                "pause_months_restriction": len(res) if has_series else "",
                "pause_months_any": len(any_m) if has_series else "",
                "pause_exposure_any": exp_any,
                "pause_exposure_capacity": exp_cap,
                "open_ended_upper_bound": "yes" if open_ended else "no",
                "notes": " ".join(notes),
            }
        )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(
            r["iso3"], "series" if r["has_subscriber_series"] == "yes" else "no-series",
            "window", r["months_in_window"], "cap", r["pause_months_capacity"],
            "reg", r["pause_months_regulatory"], "restr", r["pause_months_restriction"],
            "exposure", r["pause_exposure_any"],
        )


if __name__ == "__main__":
    main()
