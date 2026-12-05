# Simulator and cap tests: method and headline results

Run 5 December 2026, src/engine/simulator.py. Method and definitions
are in the script header, including every labelled assumption (power
attach rate 30 percent, distribution lift 5 percent per billion GNF a
year capped at 50 percent, exposure per subscriber by shape).

## The cap tests in full

- instalment, cap 500,000 GNF: subsidy 2,325,000 GNF (262.99 USD) per family; year 3 subscribers 11,548 (gain +3,464 over the outright baseline); break even at margin 0.25: 26, 0.35: 19, 0.50: 13; at margin 0.35 with the 71.5 percent collection stress: 26.
- instalment, cap 300,000 GNF: subsidy 2,525,000 GNF (285.61 USD) per family; year 3 subscribers 11,548 (gain +3,464 over the outright baseline); break even at margin 0.25: 29, 0.35: 20, 0.50: 14; at margin 0.35 with the 71.5 percent collection stress: 29.
- rental, cap 500,000 GNF: subsidy 2,270,831 GNF (256.86 USD) per family; year 3 subscribers 17,322 (gain +9,238 over the outright baseline); break even at margin 0.25: 20, 0.35: 15, 0.50: 10; at margin 0.35 with the 71.5 percent collection stress: 20.
- rental, cap 300,000 GNF: subsidy 2,470,831 GNF (279.48 USD) per family; year 3 subscribers 17,322 (gain +9,238 over the outright baseline); break even at margin 0.25: 22, 0.35: 16, 0.50: 11; at margin 0.35 with the 71.5 percent collection stress: 22.

Reading rule: the cap does not create the subscribers. The financing
shape creates them; the cap sets how much subsidy each family needs
and how long the operator waits to be repaid. The pool ratio comes
from the engine funnel run on Guinea at the capped kit burden, so the
subscriber gain is model arithmetic on stated assumptions, not a
measurement.

One disagreement between the programme's two Guinea builds is printed
here rather than smoothed. On the cross country funnel (GDP income
method), Guinea's monthly affordability line binds before the kit
line at the Lite price, so cutting the kit burden to either cap
leaves the funnel pool unchanged (ratio 1.000 at both caps) and the
cap's whole subscriber effect runs through the financing shape. On
the Guinea survey build (EHCVM consumption), the combined first
payment line is the binding line, which is why the strategy treats
the entry ticket as the wall. The builds agree on the pool's order of
magnitude once their methods are stated; they disagree on which test
binds, and the ground check's willingness to pay ladder is the
instrument that settles it.

Full tables: results/engine/simulator_scenarios.csv and
results/engine/cap_tests_full.csv. Dashboard data:
results/engine/dashboard_data.json.
