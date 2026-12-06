#!/usr/bin/env bash
# macOS / Linux. Run from the repo root:  bash scripts/setup.sh
set -e
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m ipykernel install --user --name swiftrise --display-name "SwiftRise (.venv)"
# Notebooks are committed WITH their outputs, so we do not install nbstripout.
echo "Done. In VS Code: Select Kernel -> Python Environments -> .venv"
