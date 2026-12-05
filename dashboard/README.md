# Decision Engine dashboard

Local only, no build step, no external calls.

Run from the repo root:

    .venv/bin/python dashboard/server.py

Open http://127.0.0.1:8765 in a browser. Ctrl C stops the server.

The page displays results computed by src/engine/simulator.py and
served live from results/engine/dashboard_data.json, so the dashboard
cannot drift from the simulator. To refresh the numbers, rerun the
simulator. Method, definitions and labelled assumptions are in the
simulator header and in results/engine/SIMULATOR.md.

An earlier prototype built by a checker lane (in /tmp during the
build) explored a wider lever set with placeholder data; it was not
adopted, because this dashboard reads only engine computed rows and
carries no placeholder figures.
