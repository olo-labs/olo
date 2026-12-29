# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Record the measured ingress validation microbenchmark and its execution context."""
import json
import os
import platform
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from check import DOCKER, run


def main():
    binary = os.environ.get('TOOLGATE_GATEWAY_BENCHMARK')
    if not binary and os.environ.get('TOOLGATE_ARTIFACT_ONLY') == '1':
        raise RuntimeError('Verification requires the retained benchmark executable')
    result=run([str(Path(binary).resolve(strict=True))] if binary else ['cargo','bench','-p','olo-toolgate-gateway','--bench','authorization','--locked'],capture=True)
    folder=ROOT/'build/gateway'; folder.mkdir(parents=True,exist_ok=True)
    for line in result.stdout.strip().splitlines():
        if not line.startswith('{'):continue
        sample=json.loads(line)
        sample.update(host=platform.platform(),hostCpu=platform.processor(),toolchain='Rust 1.94.1',execution='Docker rust:1.94-bookworm' if DOCKER else 'native',networkIncluded=False,collectorIoIncluded=False)
        if sample['benchmark']!='ingress-validation':raise ValueError('Unexpected benchmark; this gate measures parsing only')
        sample['microsPerRequest']=sample['elapsedMicros']/sample['iterations'];name='benchmark.json'
        (folder/name).write_text(json.dumps(sample,indent=2)+'\n',encoding='utf-8',newline='\n')
        print(json.dumps(sample,indent=2))


if __name__=='__main__': main()
