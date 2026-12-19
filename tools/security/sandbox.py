# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Execute mandatory rootless OCI attack tests in a delegated systemd service.

The image must already be prepared for the service user. This runner neither
pulls images nor changes controller delegation. A missing prerequisite fails.
"""
import argparse
import hashlib
import json
import os
import platform
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid

from block_device import container_storage_path, io_device_for_storage

ROOT = Path(__file__).resolve().parents[2]
GIT = ['git', '-c', 'safe.directory=' + str(ROOT)]


def source_digest():
    names = subprocess.check_output(GIT + ['ls-files', '--cached', '--others', '--exclude-standard', '-z'], cwd=ROOT)
    digest = hashlib.sha256()
    for name in sorted(set(names.split(b'\0')) - {b''}):
        path = ROOT / os.fsdecode(name)
        if path.is_file():
            digest.update(name + b'\0' + hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', required=True, help='already prepared name@sha256:digest')
    parser.add_argument('--broker-image', required=True, help='already prepared trusted broker name@sha256:digest')
    parser.add_argument('--jvm-image', help='also qualify the prepared Java 21 name@sha256:digest')
    parser.add_argument('--jvm-samples', type=Path, help='optional producing-gate SDK sample inventory with artifact digests')
    parser.add_argument('--broker-image-evidence', required=True, type=Path, help='owned current-source broker_image.py report')
    parser.add_argument('--broker-binary', type=Path, default=ROOT / 'target/x86_64-unknown-linux-musl/release/olo-toolgate-tool-host')
    parser.add_argument('--service-user', help='root launches this unprivileged service user; otherwise use the user manager')
    parser.add_argument('--cargo', default=shutil.which('cargo'))
    parser.add_argument('--io-device', help='whole-block major:minor; defaults to the actual rootless container storage device')
    args = parser.parse_args()
    if sys.platform != 'linux':
        parser.error('Linux with systemd, rootless Podman/crun and cgroup v2 is required')
    import pwd
    account = pwd.getpwnam(args.service_user) if args.service_user else pwd.getpwuid(os.getuid())
    if account.pw_uid == 0 or (args.service_user and os.geteuid() != 0):
        parser.error('the worker service must be unprivileged; --service-user requires an administrator')
    if not re.fullmatch(r'[A-Za-z0-9./_:-]+@sha256:[a-f0-9]{64}', args.image):
        parser.error('a fully qualified immutable image reference is required')
    if not re.fullmatch(r'[A-Za-z0-9./_:-]+@sha256:[a-f0-9]{64}', args.broker_image):
        parser.error('a fully qualified immutable broker image reference is required')
    if args.jvm_image and not re.fullmatch(r'[A-Za-z0-9./_:-]+@sha256:[a-f0-9]{64}', args.jvm_image):
        parser.error('a fully qualified immutable JVM image reference is required')
    if args.jvm_samples and not args.jvm_image:
        parser.error('--jvm-samples requires --jvm-image')
    if not args.cargo or not Path(args.cargo).is_absolute():
        parser.error('an absolute cargo executable is required')
    try:
        storage = container_storage_path(account)
        io_device = io_device_for_storage(storage, args.io_device)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Rootless container storage: {storage}; whole I/O device: {io_device}", flush=True)
    unit = 'toolgate-sandbox-test-' + uuid.uuid4().hex[:12]
    command = ['systemd-run', '--collect', '--wait', '--pipe', '--unit=' + unit,
               '--property=Delegate=yes', '--property=DelegateSubgroup=supervisor',
               '--property=KillMode=control-group', '--property=KillSignal=SIGKILL',
               '--property=SendSIGKILL=yes', '--working-directory=' + str(ROOT)]
    if args.service_user:
        command += ['--uid=' + account.pw_name, '--gid=' + str(account.pw_gid)]
        parent = '/system.slice/' + unit + '.service'
    else:
        command += ['--user']
        manager = subprocess.check_output(['systemctl', '--user', 'show', '--property=ControlGroup', '--value'], text=True).strip()
        parent = manager + '/app.slice/' + unit + '.service'
    environment = {'HOME': account.pw_dir, 'XDG_RUNTIME_DIR': f'/run/user/{account.pw_uid}',
                   'PATH': os.environ.get('PATH', '/usr/local/bin:/usr/bin:/bin'),
                   'TOOLGATE_SANDBOX_BROKER_IMAGE': args.broker_image,
                   'TOOLGATE_SANDBOX_IMAGE': args.image, 'TOOLGATE_SANDBOX_IO_DEVICE': io_device,
                   'TOOLGATE_SANDBOX_CGROUP_PARENT': parent, 'CARGO_TERM_COLOR': 'never'}
    for name in ('RUSTUP_HOME', 'CARGO_HOME', 'CARGO_BUILD_JOBS', 'CARGO_INCREMENTAL',
                 'CARGO_PROFILE_DEV_DEBUG', 'CARGO_PROFILE_TEST_DEBUG'):
        if name in os.environ:
            environment[name] = os.environ[name]
    if args.jvm_image:
        environment['TOOLGATE_SANDBOX_JVM_IMAGE'] = args.jvm_image
    if args.jvm_samples:
        environment['TOOLGATE_SANDBOX_JVM_SAMPLES'] = str(args.jvm_samples.resolve(strict=True))
    command += ['--setenv=' + name + '=' + value for name, value in environment.items()]
    command += [args.cargo, 'test', '-p', 'olo-toolgate-tool-host', '--lib', '--test', 'sandbox', '--test', 'dispatch',
                *(['--test', 'jvm_sandbox'] if args.jvm_image else []),
                '--locked', '--', '--ignored', '--test-threads=1', '--show-output']
    output = ROOT / 'build/security/sandbox'
    output.mkdir(parents=True, exist_ok=True)
    before = source_digest()
    revision = subprocess.check_output(GIT + ['rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    evidence = json.loads(args.broker_image_evidence.read_text(encoding='utf-8'))
    binary = args.broker_binary
    if (evidence.get('sourceSha256') != before or evidence.get('revision') != revision
            or evidence.get('image') != args.broker_image
            or not binary.is_file()
            or evidence.get('binarySha256') != hashlib.sha256(binary.read_bytes()).hexdigest()):
        parser.error('broker image evidence must match the current source, revision, binary and immutable image')
    result = subprocess.run(command, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(result.stdout, end='')
    (output / 'conformance.log').write_text(result.stdout, encoding='utf-8')
    passed = re.findall(r'^test (\S+) \.\.\. ok$', result.stdout, re.MULTILINE)
    required = {
        'sandbox::tests::restart_reconciles_an_owned_running_container_before_reopening_the_pool',
        'a_pinned_sdk_package_runs_in_oci_and_lease_revocation_tears_it_down',
        'broker_crash_cancels_worker_and_reclaims_both_owned_containers',
        'broker_works_but_cancellation_and_deadline_remove_the_entire_worker',
        'concurrent_workers_have_distinct_ids_and_private_scratch',
        'frame_and_diagnostic_flooding_end_the_worker_before_the_deadline',
        'rootless_workers_deny_ambient_authority_and_preserve_the_stdio_protocol',
        'worker_cannot_impersonate_the_private_broker_authority_channel',
        'qualified_worker_interface_attacks_fail_without_recovering_to_success',
        'isolated_pool_refuses_unsupported_profiles_before_consuming_authority',
        'sequential_invocations_reuse_no_scratch_environment_or_broker_authority',
        'worker_inherits_no_supervisor_file_descriptor_or_platform_credentials',
        'uncertain_engine_completion_fences_the_pool_and_retains_the_owned_journal',
    }
    success = (result.returncode == 0 and required.issubset(passed)
               and len(passed) == len(set(passed)) and before == source_digest())
    if args.jvm_image:
        success = success and 'java_worker_preserves_protocol_denies_network_and_cleans_up_after_failure_timeout_and_cancel' in passed
    sdk_samples = re.findall(r'^SDK sample executed: (\S+)$', result.stdout, re.MULTILINE)
    if args.jvm_samples:
        requested = json.loads(args.jvm_samples.read_text(encoding='utf-8'))
        expected = [row['toolId'] for row in requested]
        success = success and bool(expected) and sorted(sdk_samples) == sorted(expected) and len(set(expected)) == len(expected)
    report = {'revision': subprocess.check_output(GIT + ['rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              'sourceSha256': before, 'image': args.image, 'brokerImage': args.broker_image,
              'jvmImage': args.jvm_image,
              'jvmSamplesSha256': hashlib.sha256(args.jvm_samples.read_bytes()).hexdigest() if args.jvm_samples else None,
              'executedJvmSamples': sdk_samples,
              'brokerBinarySha256': evidence['binarySha256'], 'ioDevice': io_device, 'containerStoragePath': str(storage),
              'tier': 'OCI_SANDBOX', 'architecture': platform.machine(), 'passed': success, 'executedTests': passed,
              'scope': ('Python rootless worker and per-invocation broker identity/namespace separation with paired lifecycle'
                        + ('; additional Java 21 protocol, network denial, failure, deadline and cancellation vectors' if args.jvm_image else '')
                        + '; no Marketplace published-artifact acceptance, generalized per-effect authorization or compromised-kernel guarantee')}
    (output / 'conformance.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return 0 if success else 1


if __name__ == '__main__':
    raise SystemExit(main())
