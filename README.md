# A launch ready design for legal shared satellite internet access in Guinea

Start with the front page: [index.html](index.html) is the single entry page for the Starlink Africa Decision Engine. It leads to the dashboard, the strategy brief and the maps, and states the honest headline, the measured conversions, the validation result and the limits in one place.

I am Mohamed Diallo. This repository holds my second research project: a design for shared satellite internet access in Guinea, built from measured evidence in the West African countries that have already launched, and tested out of sample against one of them before any Guinean recommendation is drawn.

The design document that this project implements sits in my application files as Second_Flagship_Design_2026-11-25.md. Three disciplines govern everything here, and they are not decoration.

## The adoption study (December 2026 pivot)

On 4 December 2026 the centre of this project moved, by my decision recorded in the pivot scope document, from designing shared access points to a harder question: why is Starlink adoption in Africa so far below the size of the market, and which fixes would buy the most subscribers, with Guinea as the worked market. Ookla data is demoted to a performance check in that study; it cannot say who buys or why. The overnight model build that followed is summarised in RESULTS.md at the root of this repository, with the data inventory in data/inventory/, the model code in src/models/, the outputs in results/, the skeptic review in docs/SKEPTIC_REVIEW.md, the reproducibility and leakage audit in docs/AUDIT.md, and the changes the tests forced in docs/SCOPE_CHANGES.md. The precommitment below and in docs/PRECOMMITMENT.md stands unedited: its Guinea-Bissau test was found underpowered under its own rule, and that verdict is part of the record, not an embarrassment to be removed.

First, every number traces to a named source, recorded in data/raw/SOURCES.md on the day the data arrived. Second, the out of sample test of my demand model was specified before the model was fitted: docs/PRECOMMITMENT.md was the first file committed to this repository, and it states the data freeze, the test statistics, and the pass and fail lines in advance. Third, the result of that test will be published either way.

## The Decision Engine (5 December 2026)

The adoption study is now a parameterised engine. Any African market enters as data in data/engine/country_inputs.csv (households, income, electricity, payment rates, prices, licence and pause facts, each with its source class printed) and src/engine/country_engine.py returns its able pool on the unified filter funnel, its conversion against a real count where one exists, and a do nothing baseline path. Around the engine sit four checked parts: a leave one out validation (results/engine/VALIDATION.md and the design in docs/FUNNEL_LOOCV_DESIGN.md: one geometric mean take up rate learned per fold passed all four pre committed conditions, 5 of 5 held out countries inside a factor of 2, while the variant selection diagnostic did worse and was not adopted), a gradient boosting cross check (results/engine/ML_CHECK.md: no clean win on five countries, and the annex shows mixed count classes breaking trait learning), mirror country borrowing for Guinea computed from trait distances (results/engine/mirror_borrowing.csv: Benin and Rwanda are the nearest measured markets), and a strategy simulator with a local dashboard (dashboard/, run .venv/bin/python dashboard/server.py) whose headline use is the first month cap tests (results/engine/SIMULATOR.md). Entry files for unlaunched markets live in docs/lawmaker/. Rebuild everything with ./run_engine.sh; tests/test_engine.py checks the printed numbers against the outputs.

## Layout

- docs/PRECOMMITMENT.md: the test specified in advance, committed before any model output existed.
- docs/VERIFICATION_LOG.md: every load bearing fact in the design, rechecked against primary or near primary sources before building began, with corrections recorded.
- docs/DATA_INVENTORY.md: what data is actually in the repository, how much of it there is, and where the gaps are.
- data/raw/: the pulled data, by source, with SOURCES.md as its ledger.
- data/processed/: tables built from the raw data by the scripts in src/.
- src/: the reproducible pipeline. extract_ookla.py pulls Guinea and Guinea-Bissau tiles out of the global Ookla quarterly files. build_guinea_demand_surface.py joins measured activity to population and summarises it by prefecture.
- checks/: verification routines, added as the model work begins.

## Run order

1. Pull the global Ookla quarterly files listed in data/raw/SOURCES.md and run src/extract_ookla.py on each one to produce the country extracts in data/raw/ookla/.
2. Unzip the population grids in data/raw/population/ beside their archives.
3. Run src/build_guinea_demand_surface.py to rebuild the Guinea demand surface in data/processed/.

## Licences

Ookla open data is published under CC BY-NC-SA 4.0: academic use with attribution, no commercial use. The population grids from Meta and CIESIN are published under CC BY 4.0. World Bank Findex data is published under CC BY 4.0. Boundary files from geoBoundaries carry the licences recorded per file in data/raw/SOURCES.md (CC BY-SA 2.0 for Guinea, ODbL 1.0 for Guinea-Bissau). This project is academic and openly published under the same terms.
