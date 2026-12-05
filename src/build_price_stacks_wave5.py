"""Rebuild the Guinea Mini and Standard price stacks from corrected inputs.

Wave 5 repair (Loops X1 and X4): every figure in section 3 of the strategy
working paper must sum from printed parts, so the stacks are rebuilt here
in code from the programme's own corrected inputs, not carried as stacked
corrections on the Loop A stack.

Inputs, all from programme loops:
- Rate: 1 USD = 8,840.6873 GNF, BCRG reference, 4 December 2026 (Loop A).
- Kit prices: Liberia official, checked 16 June 2026 (Loop A):
  Standard 390 USD, Mini 200 USD.
- Sea freight at container scale (Loop F4): Standard 4 to 8 USD per kit,
  Mini 2 to 5 USD per kit. Headline build uses 6 USD and 2.50 USD.
- Duty 10 percent of CIF (Loop J6: ECOWAS HS 2022 schedule, HS 8517 at
  10 percent; the Loop A 20 percent band is retired).
- ECOWAS levy 0.5 percent of CIF; RTL fee 2 percent of CIF (Loop A).
- Pre shipment inspection fee 2.5 percent of CIF (Loop E5, secondary,
  flagged).
- TVA 18 percent on CIF plus duty plus levy (Loop A's own base).
- Delivery 150,000 GNF, installation 250,000 GNF, power protection
  battery 180,000 GNF (Loop A estimates and the Orange Maxi Power Bank
  price).
- First month: Residential 55 USD = 486,238 GNF; Lite 45 USD =
  397,831 GNF (Loop A).
- Importer prudence allowance 8 to 15 percent on the landed kit
  (Loop A attack section), printed as a named line, never folded in
  silently.
- Homologation per kit on the batch reading: 500,000 GNF per batch of
  100 kits = 5,000 GNF per kit (fee order Tableau 15, Loop X1). The per
  unit VSAT reading is 3,000,000 GNF per kit; the swing is 2,995,000.
"""

import csv
import os

RATE = 8840.6873
OUT = os.path.join(os.path.dirname(__file__), "..", "results", "wave3",
                   "price_stacks_rebuilt_wave5.csv")


def landed(kit_usd, freight_usd):
    kit = round(kit_usd * RATE)
    freight = round(freight_usd * RATE)
    cif = kit + freight
    duty = round(0.10 * cif)
    levy = round(0.005 * cif)
    rtl = round(0.02 * cif)
    inspection = round(0.025 * cif)
    tva = round(0.18 * (cif + duty + levy))
    total = cif + duty + levy + rtl + inspection + tva
    return {
        "kit_gnf": kit, "freight_gnf": freight, "cif_gnf": cif,
        "duty_10pct_gnf": duty, "ecowas_levy_gnf": levy, "rtl_gnf": rtl,
        "inspection_fee_gnf": inspection, "tva_18pct_gnf": tva,
        "landed_gnf": total,
    }


def first_payment(stack, month_gnf, power_gnf=180000, delivery=150000,
                  installation=250000):
    return (stack["landed_gnf"] + delivery + installation + power_gnf
            + month_gnf)


RESIDENTIAL = round(55 * RATE)   # 486,238
LITE = round(45 * RATE)          # 397,831
CONAKRY_BUNDLE = 1500000         # 6 hour design beside a Mini, Loop M2

rows = []

# Mini headline build: sea freight 2.50 USD, Lite month, power battery.
mini = landed(200, 2.50)
mini_fp = first_payment(mini, LITE)
rows.append({"item": "Mini landed kit, sea freight 2.50 USD",
             "gnf": mini["landed_gnf"], "detail": str(mini)})
rows.append({"item": "Mini first payment, Lite, power protection battery",
             "gnf": mini_fp,
             "detail": "landed + delivery 150,000 + installation 250,000 "
                       "+ battery 180,000 + Lite month 397,831"})
allow_lo = round(0.08 * mini["landed_gnf"])
allow_hi = round(0.15 * mini["landed_gnf"])
rows.append({"item": "Mini importer prudence allowance, 8 to 15 pct of landed",
             "gnf": f"{allow_lo} to {allow_hi}",
             "detail": "named line, Loop A attack section"})
rows.append({"item": "Mini first payment with importer allowance named",
             "gnf": f"{mini_fp + allow_lo} to {mini_fp + allow_hi}",
             "detail": "stack pure first payment plus the allowance line"})
rows.append({"item": "Mini first payment, Conakry power bundle instead of battery",
             "gnf": mini_fp - 180000 + CONAKRY_BUNDLE,
             "detail": "6 hour design bundle about 1,500,000, Loop M2"})
rows.append({"item": "Mini first payment, per unit VSAT homologation reading",
             "gnf": mini_fp + 2995000,
             "detail": "batch reading 5,000 per kit replaced by 3,000,000 "
                       "per kit, swing 2,995,000, Loop X1"})

# Mini freight range check.
for f in (2.0, 5.0):
    s = landed(200, f)
    rows.append({"item": f"Mini landed kit, sea freight {f} USD",
                 "gnf": s["landed_gnf"], "detail": str(s)})

# Standard headline build: sea freight 6 USD (mid of 4 to 8), Residential.
std = landed(390, 6.0)
std_fp = first_payment(std, RESIDENTIAL)
rows.append({"item": "Standard landed kit, sea freight 6 USD",
             "gnf": std["landed_gnf"], "detail": str(std)})
rows.append({"item": "Standard first payment, Residential, power protection battery",
             "gnf": std_fp,
             "detail": "landed + delivery 150,000 + installation 250,000 "
                       "+ battery 180,000 + Residential month 486,238"})
for f in (4.0, 8.0):
    s = landed(390, f)
    rows.append({"item": f"Standard first payment, sea freight {f} USD",
                 "gnf": first_payment(s, RESIDENTIAL), "detail": str(s)})

# Refurbished Standard: 33 percent off the kit element only (Loop A),
# taxes recomputed on the lower CIF, sea freight 6 USD.
ref = landed(390 * 0.67, 6.0)
rows.append({"item": "Refurbished Standard first payment, rebuilt",
             "gnf": first_payment(ref, RESIDENTIAL),
             "detail": "kit element at 67 percent, all other lines as the "
                       "new Standard build"})

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["item", "gnf", "detail"])
    w.writeheader()
    w.writerows(rows)

for r in rows:
    print(r["item"], ":", r["gnf"])
print("Mini stack:", mini)
print("Standard stack:", std)
print("Refurbished stack:", ref)
