# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Validate real catalog inputs without claiming provider registration or execution."""
import json
from pathlib import Path
import unittest
import yaml
from tools.release import catalog, chart_metadata

ROOT=Path(__file__).resolve().parents[2]


class ChartCatalogTests(unittest.TestCase):
    def test_schemas_and_forms_are_current_and_reference_real_typed_inputs(self):
        for path, expected in catalog.outputs().items():
            self.assertEqual(path.read_text(encoding='utf-8'),expected,str(path))
        for name in ('olo-toolgate','olo','olo-device'):
            folder=ROOT/'deploy/helm'/name
            schema=json.loads((folder/'values.schema.json').read_text())
            for field in yaml.safe_load((folder/'questions.yaml').read_text())['questions']:
                node=schema
                for part in field['variable'].split('.'):
                    node=node['properties'][part]
                self.assertIn(node['type'],('string','boolean','integer'))
                self.assertTrue(field['label'])
                self.assertNotEqual(field['type'],'password')

    def test_catalog_inventory_matches_each_charts_defaults(self):
        core=yaml.safe_load((ROOT/'deploy/helm/olo-toolgate/values.yaml').read_text())
        for name in ('olo-toolgate','olo','olo-device'):
            folder=ROOT/'deploy/helm'/name
            chart=yaml.safe_load((folder/'Chart.yaml').read_text())
            values=yaml.safe_load((folder/'values.yaml').read_text())
            self.assertEqual(yaml.safe_load(chart['annotations']['artifacthub.io/images']),
                             chart_metadata.images(name,values,chart['appVersion'],core))
            self.assertEqual(chart['annotations']['artifacthub.io/license'],'Apache-2.0')
            self.assertEqual(chart['annotations']['catalog.cattle.io/os'],'linux')
            self.assertTrue(chart['icon'].startswith('https://'))
            self.assertTrue(chart['keywords'])
            self.assertFalse('artifacthub.io/signKey' in chart['annotations'])
            for filename in ('README.md','app-readme.md','LICENSE','NOTICE.md','values.schema.json','questions.yaml'):
                self.assertTrue((folder/filename).is_file())


if __name__=='__main__':unittest.main()
