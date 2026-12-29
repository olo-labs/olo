# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Keep development charts out of the public release catalog."""
import re
from tools.contracts.version import SEMVER


def registry(owner, version):
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', owner):
        raise ValueError('Invalid chart registry owner')
    if not SEMVER.fullmatch(version):
        raise ValueError('Invalid public chart version')
    prerelease = version.partition('-')[2].split('.')[0]
    path = 'charts-dev' if prerelease == 'dev' or prerelease.startswith('dev-') else 'charts'
    return f'oci://ghcr.io/{owner}/{path}'
