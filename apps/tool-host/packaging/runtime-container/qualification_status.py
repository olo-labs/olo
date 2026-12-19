# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Read public startup witnesses from the live dedicated service, never grant authority."""
import hashlib
import json
from pathlib import Path
import subprocess


def start_ticks(raw):
    return raw.rsplit(')', 1)[1].split()[19]


def qualification(config, *, proc=Path('/proc'), query=subprocess.check_output):
    raw = query(['/usr/bin/systemctl', 'show', 'olo-toolgate-tool-host.service',
                 '--property=MainPID,ActiveState,ControlGroup,Delegate,KillMode,KillSignal,SendSIGKILL'], text=True, timeout=5)
    properties = {}
    for line in raw.splitlines():
        key, value = line.split('=', 1)
        if key in properties:
            raise ValueError('ambiguous service properties')
        properties[key] = value
    sandbox = config['sandbox']
    if (properties.get('ActiveState') != 'active' or properties.get('Delegate') != 'yes'
            or properties.get('ControlGroup') != sandbox['cgroupParent']
            or properties.get('KillMode') != 'control-group' or properties.get('KillSignal') != '9'
            or properties.get('SendSIGKILL') != 'yes'):
        raise ValueError('the dedicated managed service is not active with the required delegation and kill boundary')
    pid = int(properties['MainPID'])
    if pid <= 0:
        raise ValueError('the Tool Host supervisor is unavailable')
    process = proc/str(pid)
    ticks = start_ticks((process/'stat').read_text())
    binary = 'sha256:'+hashlib.sha256((process/'exe').read_bytes()).hexdigest()
    binding = config['control']['tenantId']+':'+config['hostId']
    candidates = []
    directory = Path(config['workDir'])/'qualifications'
    if directory.is_symlink():
        raise ValueError('unsafe qualification evidence directory')
    for path in directory.glob('qualification-*.json'):
        if path.is_symlink() or not path.is_file() or path.stat().st_mode & 0o077:
            raise ValueError('qualification evidence is not private')
        report = json.loads(path.read_text())
        if (report.get('schemaVersion') != 1 or report.get('tier') != 'OCI_SANDBOX'
                or report.get('qualified') is not True):
            raise ValueError('unsupported qualification evidence; preserved unchanged')
        if report['supervisor']['pid'] != pid or report['supervisorStartTicks'] != ticks:
            continue
        if (report['binarySha256'] != binary or report['hostBinding'] != binding
                or report['configuration'] != sandbox
                or report['maxConcurrent'] != config['limits']['maxConcurrent']):
            raise ValueError('live qualification differs from the current binary, identity or configuration')
        runtimes = report['runtimes']
        if (len(runtimes) != 2 or {row['runtimeId'] for row in runtimes} != {'python', 'jvm'}
                or any(row['workerImage'] != sandbox[row['runtimeId']+'Image']
                       or row['brokerImage'] != sandbox['brokerImage']
                       or row['pairedCleanupConfirmed'] is not True for row in runtimes)):
            raise ValueError('both configured runtimes and confirmed paired cleanup are required')
        candidates.append((path, report))
    if len(candidates) != 1:
        raise ValueError('one exact live startup qualification is required; inspect the managed service probe diagnostics')
    path, report = candidates[0]
    return dict(tier='OCI_SANDBOX', supervisorPid=pid, binarySha256=binary,
                evidenceFile=str(path), evidenceSha256='sha256:'+hashlib.sha256(path.read_bytes()).hexdigest(),
                jvmImageDigest=sandbox['jvmImage'].split('@')[1], qualifiedAtUnixMs=report['completedAtUnixMs'])
