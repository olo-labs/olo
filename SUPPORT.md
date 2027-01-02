# Support

## Questions and Ideas

Use [GitHub Discussions](https://github.com/olo-labs/olo/discussions) for:

- architecture questions
- integration ideas
- use cases
- contributor questions
- Marketplace/package ideas

## Bugs

Open a [Bug Report](https://github.com/olo-labs/olo/issues/new?template=bug.yml) issue.

Include:

```text
ToolGate version
component
OS/environment
steps to reproduce
expected behavior
actual behavior
safe logs / trace ID
```

For Docker reports, follow [Review the page and capture your version](docs/testing/become-an-olo-tester.md#3-review-the-page-and-capture-your-version) and include the displayed version and actual image identity, when available; a mutable image tag alone does not identify the tested bytes.

Never attach credentials.

A fictional report for a local text-normalization tool could read:

```text
Tool: demo-trim 0.1.0; toolgate-sdk 1.0.0.dev1; Python 3.12
From the project root: python -m unittest discover -s tests -p test_trim.py
Failing case: TrimTest.test_trailing_space
Input: {"text": "Blue "}
Expected: {"text": "Blue"}
Actual: {"text": "Blue "}
```

Use synthetic input and include the exact command and versions from your run.
Report suspected vulnerabilities through [the security reporting process](SECURITY.md).

## Feature Requests

Open a [Feature Request](https://github.com/olo-labs/olo/issues/new?template=feature.yml) or
[Discussion](https://github.com/olo-labs/olo/discussions).

Explain the workflow you are trying to accomplish before proposing an implementation.

## Security

Do not open a public issue.

Read [`SECURITY.md`](SECURITY.md).
