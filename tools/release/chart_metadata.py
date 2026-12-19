# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Derive catalog image inventory from the chart's actual packaged defaults."""
from pathlib import Path
import re
import yaml


class CatalogDumper(yaml.SafeDumper):
    pass


def scalar(dumper, value):
    return dumper.represent_scalar('tag:yaml.org,2002:str', value, style='|' if '\n' in value else None)


CatalogDumper.add_representer(str, scalar)


def write(folder, chart):
    path = Path(folder)/'Chart.yaml'
    header = []
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line.startswith('#'):
            break
        header.append(line)
    text = yaml.dump(chart, Dumper=CatalogDumper, sort_keys=False)
    text = re.sub(r'(?m)^appVersion: .*$', 'appVersion: "'+str(chart['appVersion'])+'"', text)
    if 'artifacthub.io/prerelease' in chart.get('annotations', {}):
        text = re.sub(r'(?m)^  artifacthub\.io/prerelease: .*$',
                      '  artifacthub.io/prerelease: "'+chart['annotations']['artifacthub.io/prerelease']+'"', text)
    path.write_text(('\n'.join(header)+'\n' if header else '')+text, encoding='utf-8', newline='\n')


def images(name, values, version, core=None):
    registry = values['global']['imageRegistry']
    result = []
    def image(label, settings):
        definition = settings['image']
        suffix = '@'+definition['digest'] if definition.get('digest') else ':'+(definition.get('tag') or version)
        result.append(dict(name=label, image=registry+'/'+definition['repository']+suffix))
    if name == 'olo-toolgate':
        for component in ('control', 'gateway'):
            image(component, values[component])
    elif name == 'olo':
        if core is None:
            raise ValueError('OLO catalog metadata requires its vendored core defaults')
        for component in ('control', 'gateway'):
            settings = dict(core[component])
            settings['image'] = {**core[component]['image'], **values['core'].get(component, {}).get('image', {})}
            image(component, settings)
        image('langgraph', values['runtime'])
        if values['devices']['enabled']:
            image('linux-device', values['devices'])
            result.append(dict(name='device-engine', image=values['devices']['engine']['image']))
    elif name == 'olo-device':
        image('linux-device', values)
        result.append(dict(name='device-engine', image=values['engine']['image']))
    else:
        raise ValueError('Unknown chart for catalog metadata')
    return result


def stamp(folder, version, *, registry=None, core=None):
    folder = Path(folder)
    chart = yaml.safe_load((folder/'Chart.yaml').read_text(encoding='utf-8'))
    values = yaml.safe_load((folder/'values.yaml').read_text(encoding='utf-8'))
    if registry is not None:
        values['global']['imageRegistry'] = registry
    annotations = chart.setdefault('annotations', {})
    annotations['artifacthub.io/prerelease'] = str('-' in version).lower()
    annotations['artifacthub.io/images'] = yaml.safe_dump(images(chart['name'], values, version, core), sort_keys=False)
    write(folder, chart)
