# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Opt-in pinned-Gradle proof that cached downloads survive seed imports and failures."""
import functools
import http.server
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import threading
import unittest
import zipfile

from tools.ci import gradle_cache_seed as cache

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(os.environ.get('TOOLGATE_GRADLE_CACHE_TEST') == '1', 'requires explicit pinned Gradle qualification')
class GradleCacheSeedIntegrationTests(unittest.TestCase):
    def test_warm_cache_and_new_downloads_survive_later_failure_and_seed_import(self):
        gradle = os.environ.get('GRADLE')
        self.assertTrue(gradle, 'Set GRADLE to the installed pinned Gradle executable')
        output = ROOT/'build/gradle-seed-integration'
        output.mkdir(parents=True, exist_ok=True)
        requests = []
        limited = False

        class Handler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_GET(self):
                requests.append(('GET', self.path))
                if limited or self.path.startswith('/example/blocked/'):
                    self.send_error(429)
                else:
                    super().do_GET()
            def do_HEAD(self):
                requests.append(('HEAD', self.path))
                if limited or self.path.startswith('/example/blocked/'):
                    self.send_error(429)
                else:
                    super().do_HEAD()

        with tempfile.TemporaryDirectory(prefix='gradle-seed-') as temporary:
            root = Path(temporary)
            repository = root/'repository'
            for artifact in ('full', 'seed', 'extra'):
                directory = repository/'example'/artifact/'1.0'
                directory.mkdir(parents=True)
                (directory/f'{artifact}-1.0.pom').write_text(f'<project><modelVersion>4.0.0</modelVersion><groupId>example</groupId><artifactId>{artifact}</artifactId><version>1.0</version></project>')
                with zipfile.ZipFile(directory/f'{artifact}-1.0.jar', 'w') as jar:
                    jar.writestr('fixture.txt', artifact)
            server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(repository)))
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                def build(name, home, artifacts, label, task='resolveFixture'):
                    project = root/(name+'-project')
                    project.mkdir(exist_ok=True)
                    (project/'settings.gradle').write_text(f"rootProject.name = '{name}'\n")
                    dependencies = '\n'.join(f"fixture 'example:{artifact}:1.0'" for artifact in artifacts)
                    (project/'build.gradle').write_text(f'''
repositories {{ maven {{ url = uri('http://127.0.0.1:{server.server_port}/'); allowInsecureProtocol = true; metadataSources {{ mavenPom() }} }} }}
configurations {{ fixture; blocked }}
dependencies {{ {dependencies}
blocked 'example:blocked:1.0'
}}
tasks.register('resolveFixture') {{ doLast {{ println(configurations.fixture.files) }} }}
tasks.register('downloadThenFail') {{ dependsOn('resolveFixture'); doLast {{ configurations.blocked.resolve() }} }}
''')
                    environment = dict(os.environ, GRADLE_USER_HOME=str(home))
                    result = subprocess.run([gradle, '--no-daemon', '--no-configuration-cache', '--console=plain', '--max-workers=1', task],
                                            cwd=project, env=environment, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                    (output/(label+'.log')).write_bytes(result.stdout)
                    return result

                full, seed, restored = root/'full-home', root/'seed-home', root/'restored-home'
                version = subprocess.run([gradle, '--version'], env=dict(os.environ, GRADLE_USER_HOME=str(full)),
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
                properties = (ROOT/'gradle/wrapper/gradle-wrapper.properties').read_text()
                pinned = re.search(r'gradle-([\d.]+)-bin\.zip', properties)[1]
                self.assertRegex(version.stdout, rf'(?m)^Gradle {re.escape(pinned)}\s*$')
                self.assertEqual(0, build('full', full, ['full'], 'full-warmup').returncode)
                self.assertEqual(0, build('seed', seed, ['seed'], 'seed-warmup').returncode)
                cache.seed(seed, full)
                limited = True
                requests.clear()
                self.assertEqual(0, build('full', full, ['full'], 'warm-cache-after-seed').returncode)
                self.assertEqual([], requests, 'Seed import must not force remote revalidation of cached modules')
                limited = False
                requests.clear()
                failure = build('full', full, ['full', 'extra'], 'new-download-then-failure', task='downloadThenFail')
                self.assertNotEqual(0, failure.returncode)
                self.assertTrue(any('/example/extra/' in path for _, path in requests))
                self.assertTrue(any('/example/blocked/' in path for _, path in requests))
                self.assertTrue(list((full/'caches/modules-2/files-2.1/example/extra/1.0').glob('*/extra-1.0.jar')))
                # Copy the failed job's completed downloads into a fresh home,
                # just as the next runner restores its saved job cache.
                cache.seed(full, restored)
                cache.seed(seed, restored)
                limited = True
                requests.clear()
                self.assertEqual(0, build('full', restored, ['full', 'extra'], 'restored-after-failure').returncode)
                self.assertEqual([], requests, 'The failed job must retain its successfully downloaded modules')
                (output/'report.json').write_text(json.dumps(dict(
                    gradle=pinned, warm_cache_after_seed=True, warm_cache_requests=0,
                    new_download_retained_after_failure=True, restored_job_requests=0), indent=2))
            finally:
                server.shutdown()
                server.server_close()
                worker.join()


if __name__ == '__main__':
    unittest.main()
