"""Starlink Africa Decision Engine.

Modules:
- build_country_inputs: builds data/engine/country_inputs.csv from the
  programme inventory (panel, pause exposure, prices) with source flags.
- country_engine: the parameterised filter funnel plus a do nothing
  baseline path for any country in the inputs file.
- validate_loocv: leave one out backtest of the funnel across the five
  measured markets.
- ml_check: gradient boosting check on country traits against the
  filter model.
- simulator: strategy simulator (levers, cash, break even) and the full
  first month cap tests for Guinea.
"""
