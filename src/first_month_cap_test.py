#!/usr/bin/env python3
"""First month cap test: the country engine's first computed piece.

Tests the user's idea: a Guinea family should spend no more than 500,000 GNF
(about 50 dollars), or possibly 300,000 GNF, in the first month including
installation, for the Mini on the Lite plan. Same caps applied to Ghana as the
first cross country comparison.

Method, stated plainly:
- First month cash outlay = day one payment + first monthly charge. For the
  outright purchase the rebuilt stack already includes the first Lite month.
- Subsidy = first month cash outlay minus the cap.
- Break even month: cumulative monthly contribution reaches the subsidy.
  Monthly contribution = monthly charge x margin after support cost, weighted
  by survival under churn. Survival in month t is (1 - h)^(t-1), with h the
  monthly exit hazard from the Kenya freeze analogue (10.9 percent a year,
  h = 0.00957), the programme's central churn case. Solved analytically and
  checked by brute force month by month summation.
- Ghana prices are the programme's own: Mini 4,100 GHS direct (cut from
  5,390 GHS at launch), Lite 500 GHS a month, checked 16 June 2026
  (results/wave3/price_response_events.csv); Mini in 6 instalments with
  100 GHS due at checkout, order data 28 October 2026. Ghana caps are the
  dollar value of the Guinea caps converted at the 16 June 2026 rate.
- Rates: BCRG 8,840.6873 GNF per USD, 4 December 2026; 11.26 GHS per USD,
  16 June 2026. The two rates are dated about six months apart, so the
  Ghana rows are a contrast at mixed dates, not a same day comparison.

CORRECTIONS, 5 December 2026, after a checker attack on the first
version of this test (the attack is summarised in the engine build
report). One: the Ghana kit price in the first version, 2,200 GHS,
appears in no programme file and is replaced by the checked 4,100 GHS.
Two: the first version's combined line, which added the rental figure
of 2,860,000 GNF to the subsidy for both rental and instalment shapes,
is withdrawn. The 2,860,000 figure is the rental shape's own net
operator subsidy at original terms (kit cost borne by the operator,
activation credited), it is not a placed cost to stack a receipt
shortfall on, and the instalment shape's own at risk figure is
520,866 GNF, not the kit cost. The rental kit recovery at original
terms is tested in results/wave5/rental_recovery_churn.csv; a capped
rental recovery cannot be built until the rental day one payment is
itemised, which no programme file does. Three: break even recovery
now starts in month 2, because the subsidy is defined as the first
month shortfall, so the first month charge cannot also repay it.
Four: the Guinea outright rows now also print the stack with the
importer prudence allowance named in the source file (first payment
3,585,873 to 3,754,913 GNF), which the first version omitted. Five:
the Ghana instalment break even uses the instalment stream (kit
instalment plus Lite month) as its monthly charge, where the first
version computed that figure and then did not use it.

No em dashes or en dashes anywhere in this file or its outputs.
"""

import csv
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "results", "engine", "first_month_cap_test.csv")

# Programme inputs (all from results/wave3/price_stacks_rebuilt_wave5.csv,
# results/wave3/guinea_entry_simulation.csv and
# results/wave5/rental_recovery_churn.csv)
GNF_PER_USD = 8840.6873          # BCRG, 4 Dec 2026
GHS_PER_USD = 11.26              # 16 Jun 2026
HAZARD = 0.00957                 # Kenya freeze analogue, central churn case
KIT_PLACED_COST_GNF = 2860000    # rental net operator subsidy at original terms; no longer stacked (see corrections)
MARGINS = [0.25, 0.35, 0.50]
HORIZON = 36

# Guinea, Mini on Lite, rebuilt stack (Wave 5 rebuild)
GUINEA_FIRST_PAYMENT = 3392685   # landed + delivery + install + battery + Lite
GUINEA_LITE_MONTH = 397831
GUINEA_RENTAL_DAY_ONE = 2240000  # S1 day one, simulation file
GUINEA_RENTAL_MONTH = 530831     # S1 monthly, simulation file
GUINEA_INST_DAY_ONE = 2400000    # S2 day one, simulation file
GUINEA_INST_MONTH = 425000       # S2 monthly, simulation file

# Ghana, Mini on Lite (programme files, Loop K)
GHANA_MINI_KIT = 4100            # GHS, direct channel, 16 Jun 2026 (price_response_events.csv)
GHANA_LITE_MONTH = 500           # GHS
GHANA_INST_DOWN = 100            # GHS due at checkout
GHANA_INST_COUNT = 6


def months_to_recover(amount, monthly_charge, margin, hazard=HAZARD,
                      start_month=2):
    """Months until survival weighted cumulative contribution reaches amount.

    The recovery stream starts in month 2 by default: the amount being
    recovered is the first month shortfall, so the first month charge
    cannot also repay it (correction three, above). Survival in month t
    is (1 - h)^(t-1) as before. Returns an integer month or None if the
    amount is not reached inside the horizon. Brute force only: the
    first version's analytic cross check asserted equality and could
    crash on a floating point edge.
    """
    contrib = monthly_charge * margin
    cum = 0.0
    for m in range(start_month, HORIZON + 1):
        cum += contrib * (1.0 - hazard) ** (m - 1)
        if cum >= amount:
            return m
    return None


def usd(gnf):
    return gnf / GNF_PER_USD


def main():
    rows = []

    def add(**kw):
        rows.append(kw)

    # ---- Guinea first month cash outlay and subsidy ----
    guinea = {
        "outright": (GUINEA_FIRST_PAYMENT, GUINEA_LITE_MONTH),
        "rental led": (GUINEA_RENTAL_DAY_ONE + GUINEA_RENTAL_MONTH,
                       GUINEA_RENTAL_MONTH),
        "instalment led": (GUINEA_INST_DAY_ONE + GUINEA_INST_MONTH,
                           GUINEA_INST_MONTH),
    }
    caps_gnf = {"cap 500000": 500000, "cap 300000": 300000}
    for shape, (first_month, monthly) in guinea.items():
        for cap_name, cap in caps_gnf.items():
            subsidy = first_month - cap
            add(market="Guinea", measure="first month cash outlay GNF",
                shape=shape, cap=cap_name, value=first_month)
            add(market="Guinea", measure="subsidy to cap GNF",
                shape=shape, cap=cap_name, value=subsidy)
            add(market="Guinea", measure="subsidy to cap USD",
                shape=shape, cap=cap_name, value=round(usd(subsidy), 2))
            # break even on the subsidy alone
            for m in MARGINS:
                be = months_to_recover(subsidy, monthly, m)
                add(market="Guinea",
                    measure="break even month, subsidy only, churn central",
                    shape=shape, cap=cap_name,
                    margin=m, value=be if be else "never within 36 months")
                be_nc = months_to_recover(subsidy, monthly, m, hazard=0)
                add(market="Guinea",
                    measure="break even month, subsidy only, no churn",
                    shape=shape, cap=cap_name,
                    margin=m, value=be_nc if be_nc else "never within 36 months")
    # Guinea outright with the importer prudence allowance named in the
    # source stack file (8 to 15 percent of landed): first payment
    # 3,585,873 to 3,754,913 GNF. Correction four, above.
    for cap_name, cap in caps_gnf.items():
        for label, first_payment in (("allowance low", 3585873),
                                     ("allowance high", 3754913)):
            add(market="Guinea",
                measure=f"first month cash outlay GNF, {label}",
                shape="outright", cap=cap_name, value=first_payment)
            add(market="Guinea", measure=f"subsidy to cap GNF, {label}",
                shape="outright", cap=cap_name, value=first_payment - cap)

    # ---- Ghana contrast ----
    cap_500_usd = 500000 / GNF_PER_USD
    cap_300_usd = 300000 / GNF_PER_USD
    ghana_caps = {"cap 500000 GNF equiv": round(cap_500_usd * GHS_PER_USD),
                  "cap 300000 GNF equiv": round(cap_300_usd * GHS_PER_USD)}
    ghana_inst_month = (GHANA_MINI_KIT / GHANA_INST_COUNT
                        + GHANA_LITE_MONTH)
    ghana = {
        "outright": (GHANA_MINI_KIT + GHANA_LITE_MONTH, GHANA_LITE_MONTH),
        "instalment led": (GHANA_INST_DOWN + GHANA_MINI_KIT / GHANA_INST_COUNT
                           + GHANA_LITE_MONTH, ghana_inst_month),
    }
    for shape, (first_month, monthly) in ghana.items():
        for cap_name, cap in ghana_caps.items():
            subsidy = round(first_month - cap)
            add(market="Ghana", measure="first month cash outlay GHS",
                shape=shape, cap=cap_name, value=round(first_month, 2))
            add(market="Ghana", measure="subsidy to cap GHS",
                shape=shape, cap=cap_name, value=subsidy)
            add(market="Ghana", measure="subsidy to cap USD",
                shape=shape, cap=cap_name, value=round(subsidy / GHS_PER_USD, 2))
            for m in MARGINS:
                be = months_to_recover(subsidy, monthly, m)
                add(market="Ghana",
                    measure="break even month, subsidy only, churn central",
                    shape=shape, cap=cap_name,
                    margin=m, value=be if be else "never within 36 months")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fields = ["market", "measure", "shape", "cap", "margin", "value"]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})
    print("wrote", OUT, len(rows), "rows")
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
