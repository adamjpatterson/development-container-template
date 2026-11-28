#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

node --version
npm --version
chromium-browser --version
bash -ic 'nvm --version && nvm current && test -w "$NVM_DIR"'
conda run --no-capture-output -n python3.14 python -m pip check
conda run --no-capture-output -n python3.14 python .devcontainer/verify.py
