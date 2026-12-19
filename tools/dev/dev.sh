#!/usr/bin/env sh
# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
set -eu

cd "$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)"
exec "${PYTHON:-python3}" tools/dev/manage.py start
