#!/bin/sh
# Rebuild every Decision Engine output and run the tests.
set -e
.venv/bin/python src/engine/build_country_inputs.py > /dev/null
.venv/bin/python src/engine/country_engine.py > /dev/null
.venv/bin/python src/engine/validate_loocv.py > /dev/null
.venv/bin/python src/engine/ml_check.py > /dev/null
.venv/bin/python src/engine/mirrors.py > /dev/null
.venv/bin/python src/engine/simulator.py > /dev/null
.venv/bin/python tests/test_engine.py
echo "Engine rebuild complete."
