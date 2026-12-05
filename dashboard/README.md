# Decision Engine dashboard

A reader with no help should be able to open this page and answer
three questions: which markets are open, which offer makes entry
pay, and what a capped first month costs the operator in Guinea.

## How to open it

Two routes, both from the repo root.

Live (recommended):

    .venv/bin/python dashboard/server.py

Then open http://127.0.0.1:8765 in a browser. Ctrl C stops the
server. The server reads the engine output files fresh on every
request, so the page can never drift from the engine.

Snapshot (no server needed):

    .venv/bin/python dashboard/export.py

This writes dashboard/dist/index.html, one self contained file with
the current engine payload inlined. Open that file in any browser.
A snapshot is frozen at the moment it was built; the header line on
the page prints the data date it carries. A snapshot is already
committed at dashboard/dist/index.html so a reader can open the
dashboard before running anything at all.

To refresh the numbers themselves, rerun the engine first
(run_engine.sh rebuilds every engine output and runs the tests),
then reload the live page or rerun the export.

## What each view shows

The page opens on view 1. A nav bar at the top moves between views.

1. Market map. Every market in data/engine/country_inputs.csv, one
card per row, grouped by stage of entry (already selling, the Guinea
entry case, not launched). Each card shows the headline reading from
the country engine: the able pool (households left after the engine
filters), real subscribers and conversion where a count exists. The
page reads whatever rows the inputs file contains; add a market row
and rerun the engine and it appears here with no page edit.

2. Compare markets and levers. The core of the product. A sortable
table of every market on the same lines: stage, able pool,
subscribers now, conversion, kit price, monthly price, the do
nothing year 3 path, and the fastest computed break even month where
a cap test exists. Click a column heading to sort, click again to
reverse. Below it, a second sortable table holds the Guinea lever
grid at a 35 percent margin: shape, monthly price, power bundle,
distribution spend, year 3 subscribers, gain over the outright
baseline, and break even month, so a reader can see which lever
moves the answer.

3. Worked cases. Three cases, given equal weight, chosen by what
the data carries. Guinea is the entry case, with the full
interactive lever explorer (shape, monthly price, power bundle,
margin, distribution spend) and gains printed over the outright
baseline, because Guinea's do nothing baseline is zero legal
subscribers. Ghana is a live market with its own computed cap rows,
so its first payment, monthly price, subsidy per family and break
even months are Ghana's own. Kenya is the pattern market: the
simulator's rental shape follows the Kenya pattern and the engine's
churn figure comes from the Kenya freeze analogue, and Kenya has a
complete measured row (prices, count, pool, baseline). Nigeria has a
larger pool and sits in the map and the comparison, but no cap test
and no pattern role, so it is not a worked case. Where a figure has
not been computed for a case, the slot says not computed; nothing is
borrowed from another market.

4. First month cap tests. The two named scenarios, each in its own
card: first month total cost capped at 500,000 GNF, and first month
total cost capped at 300,000 GNF, for Guinea. Each shows, per shape,
the full first month, the subsidy per family in GNF and USD, year 3
subscribers, the gain over the outright baseline, and the break even
month at margins of 25, 35 and 50 percent. Below them, the same caps
applied to Ghana are printed as contrast rows in GHS; they are not
Guinea results.

## Where the numbers come from

No number is stored in the page or the server. The server assembles
one payload per request from the engine's own files:

- results/engine/dashboard_data.json: simulator scenarios, Guinea
  cap tests and Guinea prices (src/engine/simulator.py);
- results/engine/country_engine_outputs.csv: the funnel pool,
  subscribers and conversion per market (src/engine/country_engine.py);
- results/engine/baseline_paths.csv: the do nothing path per market;
- results/engine/first_month_cap_test.csv: first month cap rows for
  Guinea and Ghana (src/first_month_cap_test.py);
- data/engine/country_inputs.csv: one row per market with stage of
  entry, launch date, prices and the latest count.

Method, definitions and labelled assumptions are in the simulator
header and in results/engine/SIMULATOR.md.

## Honest limits

- Every figure is a model output on stated assumptions, not a
  measurement. The page says so at the top and means it.
- The lever grid (shape, price, power bundle, distribution spend)
  exists only for Guinea. Ghana has cap test rows only. Kenya and
  every other market have pool, count and baseline figures only,
  and the page marks the rest not computed rather than filling it.
- Markets whose inputs are incomplete in the file (Botswana and
  Cabo Verde among them, each missing different fields) show the
  gap in words. The engine never invents the
  missing inputs and neither does this page.
- Guinea's pool is printed from the cross country funnel (GDP income
  method). The Guinea survey build gives a different pool; the two
  builds are never mixed inside one figure, and the Guinea case
  prints the note that travels with the engine output.
- Ghana's cap rows use an exchange rate dated about six months
  apart from Guinea's, so the Ghana rows are a contrast at mixed
  dates, not a same day comparison. The source file states this.
- Guinea and Guinea Bissau are two different countries. Guinea
  Bissau has its own card and its own comparison row, and nothing
  about Guinea is concluded from it.
- The snapshot route is only as fresh as its last export. The live
  server is the route that always shows the current engine outputs.

An earlier prototype built by a checker lane (in /tmp during the
build) explored a wider lever set with placeholder data; it was not
adopted, because this dashboard reads only engine computed rows and
carries no placeholder figures.
