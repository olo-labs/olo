#!/usr/bin/env bash
# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

# Windows bind mounts can report a different owner. Trust only this checkout.
if ! git config --global --get-all safe.directory | grep -Fxq "$PWD"; then
    git config --global --add safe.directory "$PWD"
fi
git rev-parse --show-toplevel >/dev/null

# Keep the Linux environment outside a possibly Windows-mounted checkout.
python3 -m venv /home/vscode/.venvs/toolgate
source /home/vscode/.venvs/toolgate/bin/activate
python -m pip install -r tools/requirements.txt
python tools/ci/install_rust.py
npm ci
npm run contracts:build
npm --workspace @olo-labs/toolgate-admin-ui exec -- playwright install --with-deps chromium

printf '\nToolGate dependencies installed. See docs/development/README.md for run and verification commands.\n'
