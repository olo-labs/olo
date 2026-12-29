# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Verify the .NET authoring preview and a fresh local NuGet consumer, without publishing."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import uuid
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SDK = ROOT/'tool-sdk/dotnet-sdk'


def main():
    executable = os.environ.get('TOOLGATE_DOTNET') or shutil.which('dotnet')
    if not executable:
        raise SystemExit('Required tool missing: .NET 10 SDK; see tool-sdk/dotnet-sdk/README.md')
    output = ROOT/'build/dotnet-authoring'/uuid.uuid4().hex
    output.mkdir(parents=True)
    environment = dict(os.environ, DOTNET_CLI_TELEMETRY_OPTOUT='1', DOTNET_NOLOGO='1')
    counter = 0

    def run(*args, cwd=ROOT, expect=None):
        nonlocal counter
        counter += 1
        print('+ dotnet '+' '.join(map(str, args)), flush=True)
        result = subprocess.run([executable, *map(str, args)], cwd=cwd, env=environment,
                                text=True, encoding='utf-8', errors='replace', capture_output=True)
        log = result.stdout+result.stderr
        (output/f'{counter:02}.log').write_text(log, encoding='utf-8')
        if expect:
            if result.returncode == 0 or expect not in log:
                raise SystemExit(f'Expected rejection {expect} was not observed; see {output}')
        elif result.returncode:
            print(log)
            raise SystemExit(f'.NET authoring check failed; see {output}')
        return result.stdout

    version = run('--version').strip()
    if not version.startswith('10.'):
        raise SystemExit('This preview requires .NET SDK 10.x; selected '+version)
    solution = SDK/'OloLabs.ToolGate.Sdk.sln'
    run('restore', solution, '--locked-mode')
    run('test', solution, '--no-restore', '-c', 'Release', '--logger', 'trx;LogFileName=authoring.trx',
        '--results-directory', output/'test-results')
    audit = json.loads(run('list', solution, 'package', '--vulnerable', '--include-transitive', '--format', 'json'))
    (output/'nuget-audit.json').write_text(json.dumps(audit, indent=2)+'\n', encoding='utf-8')
    if not audit.get('projects') or audit.get('errors'):
        raise SystemExit('Incomplete NuGet vulnerability audit; see '+str(output/'nuget-audit.json'))
    for project in audit.get('projects', []):
        if project.get('errors'):
            raise SystemExit('NuGet project audit failed; see '+str(output/'nuget-audit.json'))
        for framework in project.get('frameworks', []):
            for kind in ('topLevelPackages', 'transitivePackages'):
                if any(package.get('vulnerabilities') for package in framework.get(kind, [])):
                    raise SystemExit('Vulnerable NuGet dependency; see '+str(output/'nuget-audit.json'))
    feed = output/'feed'
    run('pack', SDK/'src/OloLabs.ToolGate.Sdk/OloLabs.ToolGate.Sdk.csproj', '--no-restore', '-c', 'Release', '-o', feed)
    product = (ROOT/'VERSION').read_text(encoding='utf-8').strip()
    package = feed/f'OloLabs.ToolGate.Sdk.{product}.nupkg'
    with zipfile.ZipFile(package) as archive:
        required = {'lib/net10.0/OloLabs.ToolGate.Sdk.dll',
                    'analyzers/dotnet/cs/OloLabs.ToolGate.Sdk.Analyzers.dll',
                    'build/OloLabs.ToolGate.Sdk.props', 'buildTransitive/OloLabs.ToolGate.Sdk.props',
                    'LICENSE', 'NOTICE.md', 'README.md'}
        if required-set(archive.namelist()):
            raise SystemExit('Incomplete authoring NuGet package: '+str(required-set(archive.namelist())))
        metadata = ET.fromstring(archive.read('OloLabs.ToolGate.Sdk.nuspec'))
        if metadata.findtext('.//{*}version') != product:
            raise SystemExit('NuGet package does not carry the current product version')
    consumer = output/'consumer'
    consumer.mkdir()
    # An isolated cache proves the package, rather than a project reference or an older SDK install, is consumed.
    (consumer/'NuGet.Config').write_text(f'''<configuration><packageSources><clear/>
<add key="preview" value="{escape(str(feed))}"/>
<add key="nuget" value="https://api.nuget.org/v3/index.json"/>
</packageSources><packageSourceMapping>
<packageSource key="preview"><package pattern="OloLabs.ToolGate.Sdk"/></packageSource>
<packageSource key="nuget"><package pattern="*"/></packageSource>
</packageSourceMapping></configuration>''', encoding='utf-8')
    project_file = consumer/'Consumer.csproj'
    project = f'''<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup>
<TargetFramework>net10.0</TargetFramework><Nullable>enable</Nullable>
<ToolGateDescriptorGeneration>1</ToolGateDescriptorGeneration>
<EmitCompilerGeneratedFiles>true</EmitCompilerGeneratedFiles>
</PropertyGroup><ItemGroup>
<PackageReference Include="OloLabs.ToolGate.Sdk" Version="{product}"/>
</ItemGroup></Project>'''
    project_file.write_text(project, encoding='utf-8')
    source_file = consumer/'Tools.cs'
    source = '''[assembly: ToolPackage("acme.preview", Name = "Preview", Publisher = "Acme")]
public sealed class Tools {
  [ServerTool("items.get", Title = "Get", Description = "Get an item", Effect = EffectSafety.ReadOnly)]
  [Global("Limit", ValueType.Int)]
  public Out Get([Param(Description = "Id")] string id, ToolContext context) => new(id, ToolsVars.Global(context).Limit);
}
public record Out(string Id, int Limit);
'''
    source_file.write_text(source, encoding='utf-8')
    run('restore', project_file, '--packages', consumer/'packages', '--configfile', consumer/'NuGet.Config')
    run('build', project_file, '--no-restore', '-c', 'Release')
    generated = list((consumer/'obj').rglob('ToolGatePackage.g.cs'))
    if len(generated) != 1 or '\\"toolId\\":\\"acme.preview/items.get\\"' not in generated[0].read_text(encoding='utf-8'):
        raise SystemExit('Installed SDK did not emit the expected semantic descriptor')
    project_file.write_text(project.replace('<ToolGateDescriptorGeneration>1</ToolGateDescriptorGeneration>', ''), encoding='utf-8')
    run('build', project_file, '--no-restore', '-c', 'Release', expect='TG0001')
    project_file.write_text(project, encoding='utf-8')
    source_file.write_text(source.replace('ToolsVars.Global(context).Limit', 'context.Global.GetStringValue("Limit").Length'), encoding='utf-8')
    run('build', project_file, '--no-restore', '-c', 'Release', expect='TG0011')
    source_file.write_text(source, encoding='utf-8')
    project_file.write_text(project.replace('<Nullable>enable</Nullable>', '<Nullable>enable</Nullable><ToolGatePackage>true</ToolGatePackage>'), encoding='utf-8')
    run('build', project_file, '--no-restore', '-c', 'Release', expect='runtime packaging is unavailable')
    print('.NET authoring tests, NuGet audit and installed-consumer rejection checks passed; evidence: '+str(output))


if __name__ == '__main__':
    main()
