# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Runner capacity is not permission to ignore a build/test failure."""
import copy
import unittest

from tools.ci.macos_capacity import ACQUISITION_ERROR, classify


class MacosCapacityTests(unittest.TestCase):
    def setUp(self):
        self.job = dict(status='completed', conclusion='cancelled', runner_id=0,
                        runner_name='', steps=[], labels=['macos-latest'])
        self.annotations = [dict(annotation_level='failure', message=ACQUISITION_ERROR)]

    def test_both_architectures_and_sdk_runner_use_one_policy(self):
        for runner in ('macos-latest', 'macos-15', 'macos-15-intel'):
            with self.subTest(runner=runner):
                self.job['labels'] = [runner]
                self.assertEqual(classify(self.job, self.annotations), 'unavailable')

    def test_execution_or_ambiguous_identity_never_passes_as_capacity(self):
        cases = [dict(runner_id=123), dict(runner_name='hosted-mac'),
                 dict(steps=[dict(name='Set up job', conclusion='success')]),
                 dict(steps=[dict(name='Build', conclusion='failure')]),
                 dict(conclusion='failure'), dict(conclusion='timed_out'),
                 dict(status='queued'), dict(labels=['ubuntu-24.04']),
                 dict(labels=['self-hosted', 'macos-15']), dict(labels=None)]
        for change in cases:
            with self.subTest(change=change):
                self.assertEqual(classify(dict(self.job, **change), self.annotations), 'failure')
        for field in ('runner_id', 'runner_name', 'steps', 'labels'):
            with self.subTest(missing=field):
                job = copy.deepcopy(self.job)
                del job[field]
                self.assertEqual(classify(job, self.annotations), 'failure')

    def test_manual_cancellation_and_generic_errors_are_not_capacity(self):
        for annotations in ([], None,
                [dict(annotation_level='notice', message=ACQUISITION_ERROR)],
                [dict(annotation_level='failure', message='Internal server error.')],
                [dict(annotation_level='failure', message='Build failed')]):
            with self.subTest(annotations=annotations):
                self.assertEqual(classify(self.job, annotations), 'failure')

    def test_normal_success_and_skip_retain_their_actual_results(self):
        for conclusion in ('success', 'skipped'):
            with self.subTest(conclusion=conclusion):
                self.assertEqual(classify(dict(self.job, conclusion=conclusion), []), conclusion)


if __name__ == '__main__':
    unittest.main()
