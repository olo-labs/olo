# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
"""Distinguish a never-assigned hosted macOS runner from an execution failure."""
import argparse
import json
from pathlib import Path


ACQUISITION_ERROR = 'The job was not acquired by Runner of type hosted even after multiple attempts'


def unavailable(job, annotations):
    """Only GitHub's explicit acquisition failure with no execution is excused."""
    labels = job.get('labels')
    return (
        job.get('status') == 'completed'
        and job.get('conclusion') == 'cancelled'
        and type(job.get('runner_id')) is int and job['runner_id'] == 0
        and job.get('runner_name') == ''
        and job.get('steps') == []
        and isinstance(labels, list) and bool(labels)
        and all(isinstance(label, str) for label in labels)
        and 'self-hosted' not in [label.lower() for label in labels]
        and any(label.lower().startswith('macos-') for label in labels)
        and isinstance(annotations, list)
        and any(isinstance(annotation, dict)
                and annotation.get('annotation_level') == 'failure'
                and annotation.get('message') == ACQUISITION_ERROR
                for annotation in annotations)
    )


def classify(job, annotations):
    if unavailable(job, annotations):
        return 'unavailable'
    if any(step.get('conclusion') in ('failure', 'cancelled', 'timed_out')
           for step in job.get('steps', []) if isinstance(step, dict)):
        return 'failure'
    if job.get('status') == 'completed' and job.get('conclusion') == 'success':
        return 'success'
    if (job.get('status') == 'completed' and job.get('conclusion') == 'skipped'
            and job.get('runner_id') in (None, 0) and job.get('runner_name') in (None, '')
            and job.get('steps', []) == []):
        return 'skipped'
    return 'failure'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--job', type=Path, required=True)
    parser.add_argument('--annotations', type=Path, required=True)
    args = parser.parse_args()
    result = classify(json.loads(args.job.read_text(encoding='utf-8')),
                      json.loads(args.annotations.read_text(encoding='utf-8')))
    print(result)
    return 1 if result == 'failure' else 0


if __name__ == '__main__':
    raise SystemExit(main())
