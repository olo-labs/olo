# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Every independent production Noble root must bootstrap fixed APT."""
from pathlib import Path
import re
import unittest
import yaml

ROOT=Path(__file__).resolve().parents[2]


class UbuntuImageSecurityTests(unittest.TestCase):
    def test_independent_device_base_patches_glibc_before_supervisor_install(self):
        device = (ROOT/'apps/device/Dockerfile').read_text()
        runtime = re.split(r'^FROM ', device, flags=re.MULTILINE)[-1]
        self.assertIn('--only-upgrade apt libapt-pkg6.0t64 login passwd libc-bin libc6', runtime)
        self.assertIn('for package in libc-bin libc6; do', runtime)
        self.assertIn('dpkg --compare-versions "$(dpkg-query -W -f=\'${Version}\' "$package")" '
                      'ge 2.39-0ubuntu8.13 || exit 1', runtime)
        self.assertLess(runtime.index('ge 2.39-0ubuntu8.13'), runtime.index('install -y --no-install-recommends python3'))
        secured = (ROOT/'apps/device/secured.Dockerfile').read_text()
        self.assertIn('FROM ${DEVICE_IMAGE}', secured)

    def test_control_runtime_patches_glibc_inherited_by_quickstart(self):
        recipe = (ROOT/'apps/control-plane/Dockerfile').read_text()
        runtime = re.split(r'^FROM ', recipe, flags=re.MULTILINE)[-1]
        self.assertIn('libbrotli1 libc-bin libc6 locales', runtime)
        self.assertIn('DEBIAN_FRONTEND=noninteractive', runtime)
        self.assertIn('for package in libc-bin libc6 locales; do', runtime)
        self.assertIn('dpkg --compare-versions "$(dpkg-query -W -f=\'${Version}\' "$package")" '
                      'ge 2.39-0ubuntu8.13 || exit 1', runtime)
        self.assertLess(runtime.index('ge 2.39-0ubuntu8.13'), runtime.index('USER 65532:65532'))
        quickstart = (ROOT/'apps/quickstart/Dockerfile').read_text()
        self.assertIn('FROM ${CONTROL_IMAGE}', quickstart)

    def test_all_independent_noble_stages_patch_apt_before_other_installs(self):
        found=[]
        for path in [*ROOT.glob('apps/**/*Dockerfile*'),*ROOT.glob('examples/**/*Dockerfile*')]:
            if not path.is_file():continue
            stages=re.split(r'^FROM ',path.read_text(),flags=re.MULTILINE)[1:]
            for stage in stages:
                base=stage.splitlines()[0].split()[0]
                if not (base.startswith('ubuntu:24.04') or 'temurin:21-jdk-noble' in base):continue
                with self.subTest(path=str(path.relative_to(ROOT)),base=base):
                    found.append(path)
                    self.assertIn('--only-upgrade apt libapt-pkg6.0t64',stage)
                    self.assertIn('Acquire::Retries=0 update',stage)
                    self.assertIn('Acquire::Retries=0 install',stage)
                    self.assertIn("sed -i -e 's@http://@https://@g'",stage)
                    self.assertIn("https://azure.archive.ubuntu.com",stage)
                    self.assertNotIn("trusted=yes",stage)
                    self.assertIn('APT::Update::Error-Mode=any',stage)
                    self.assertLess(stage.index('test -s /etc/ssl/certs/ca-certificates.crt'),stage.index('apt-get'))
                    for package in ('apt','libapt-pkg6.0t64'):
                        self.assertRegex(stage,r"dpkg --compare-versions .+ "+re.escape(package)+r'.+ ge 2\.8\.4ubuntu0\.1')
                    self.assertLess(stage.index('--only-upgrade apt'),stage.index('ge 2.8.4ubuntu0.1'))
        self.assertEqual(4,len(found),'inventory independent production Noble roots')

    def test_secured_base_is_rejected_before_network_install_if_unpatched(self):
        stage=(ROOT/'apps/device/secured.Dockerfile').read_text()
        self.assertLess(stage.index('ge 2.8.4ubuntu0.1'),stage.index('apt-get'))
        self.assertIn('libapt-pkg6.0t64',stage)
        self.assertIn('APT::Update::Error-Mode=any',stage)

    def test_bare_device_bootstraps_https_with_only_the_public_os_ca_bundle(self):
        stage=(ROOT/'apps/device/Dockerfile').read_text()
        copy='COPY --from=release /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt'
        self.assertIn(copy,stage)
        self.assertLess(stage.index(copy),stage.index('apt-get'))
        self.assertNotIn('Verify-Peer=false',stage)
        self.assertNotIn('--allow-unauthenticated',stage)

    def test_account_utilities_are_fixed_in_both_independent_runtime_bases(self):
        for name in ('apps/control-plane/Dockerfile', 'apps/device/Dockerfile'):
            with self.subTest(image=name):
                runtime=re.split(r'^FROM ',(ROOT/name).read_text(),flags=re.MULTILINE)[-1]
                self.assertIn('for package in login passwd; do',runtime)
                self.assertIn('ge 1:4.13+dfsg1-4ubuntu3.4 || exit 1',runtime)
                self.assertLess(runtime.index('login passwd'),runtime.index('ge 1:4.13+dfsg1-4ubuntu3.4'))
                self.assertLess(runtime.index('ge 1:4.13+dfsg1-4ubuntu3.4'),
                                runtime.index('rm -rf /var/lib/apt/lists/*'))

    def test_device_and_secured_image_scans_remain_blocking(self):
        jobs=yaml.safe_load((ROOT/'.github/workflows/images.yml').read_text())['jobs']
        for name in ('device','secured-device'):
            with self.subTest(job=name):
                scan=next(step for step in jobs[name]['steps']
                          if '--severity HIGH,CRITICAL' in step.get('run',''))
                self.assertIn('--exit-code 1',scan['run'])
                self.assertNotIn('continue-on-error',scan)
