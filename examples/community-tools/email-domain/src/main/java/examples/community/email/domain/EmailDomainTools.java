// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.email.domain;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.nio.charset.StandardCharsets;
import java.util.Locale;

@ToolPackage(id = "examples.community.email.domain", name = "Email domain", publisher = "Vishalattri2110")
public class EmailDomainTools {
    public record Result(String domain) {}

    @ServerTool(name = "email_domain", title = "Email domain",
            description = "Extract the lowercase domain from a restricted ASCII email sample.",
            effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"email\":\"demo@EXAMPLE.COM\"}", expectedOutput = "{\"domain\":\"example.com\"}")
    public Result emailDomain(@Param(description = "Restricted ASCII email sample") String email) {
        if (email.getBytes(StandardCharsets.UTF_8).length > 65536) {
            throw new ToolInputError("Email must fit in 64 KiB of UTF-8.");
        }
        if (!email.chars().allMatch(c -> c < 128)) {
            throw new ToolInputError("Supply ASCII text only.");
        }
        int at = email.indexOf('@');
        if (at <= 0 || at != email.lastIndexOf('@')) {
            throw new ToolInputError("Supply exactly one @ between a nonempty local part and a domain.");
        }
        String local = email.substring(0, at);
        if (local.chars().anyMatch(Character::isWhitespace)) {
            throw new ToolInputError("The local part must not contain whitespace.");
        }
        String domain = email.substring(at + 1).toLowerCase(Locale.ROOT);
        if (domain.length() > 253) {
            throw new ToolInputError("Domain must fit in 253 characters.");
        }
        String[] labels = domain.split("\\.", -1);
        if (labels.length < 2) {
            throw new ToolInputError("Supply a dot-separated domain with at least two labels.");
        }
        for (String label : labels) {
            if (label.isEmpty() || label.length() > 63
                    || !label.chars().allMatch(c -> (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-')
                    || label.startsWith("-") || label.endsWith("-")) {
                throw new ToolInputError("Each domain label must be ASCII letters, digits or hyphens.");
            }
        }
        return new Result(domain);
    }
}
