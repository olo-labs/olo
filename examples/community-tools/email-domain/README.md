<!-- Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0 -->
# Email domain

Extract the lowercase domain from a restricted ASCII email sample.

The Java package exports `examples.community.email.domain/email_domain` at version `0.1.0`.

| Arguments | Result |
|---|---|
| `{"email": "demo@EXAMPLE.COM"}` | `{"domain": "example.com"}` |

This is a narrow sample format, not full email validation: the local part must be nonempty
ASCII without whitespace, the address must contain exactly one `@`, and the domain must be
ASCII labels of letters, digits or hyphens separated by dots. No lookup, DNS query or email
is sent.

With JDK 21, the [CLI and Java SDK](../../../TOOL-SDK-GUIDE.md) installed, run these commands from this directory.

```sh
toolgate check
toolgate pack
toolgate validate build/toolgate/email-domain-0.1.0.olotool
```

To trace the example, set a breakpoint in `emailDomain` in [the handler](src/main/java/examples/community/email/domain/EmailDomainTools.java). Debug `examplesAndBoundaryCases` in [the JUnit test](src/test/java/examples/community/email/domain/EmailDomainToolsTest.java), inspect the arguments and continue to the output assertion.
