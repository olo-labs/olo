// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.initials;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import io.ololabs.toolgate.sdk.errors.ToolInputError;
import java.util.List;

@ToolPackage(id = "examples.community.initials", name = "Name initials", publisher = "laozhej")
public class InitialsTools {
    public record Result(String initials) {}

    @ServerTool(name = "initials", title = "Name initials",
            description = "Read uppercase initials from ASCII alphabetic name parts in supplied order.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"parts\":[\"Ada\",\"Lovelace\"]}", expectedOutput = "{\"initials\":\"AL\"}")
    @Example(arguments = "{\"parts\":[]}", expectedOutput = "{\"initials\":\"\"}")
    public Result initials(@Param(description = "Ordered ASCII alphabetic name parts") List<String> parts) {
        if (parts.size() > 1000) throw new ToolInputError("Supply at most 1000 parts.");
        StringBuilder initials = new StringBuilder();
        for (String part : parts) {
            if (part == null || part.length() > 65536 || !part.matches("[A-Za-z]+")) {
                throw new ToolInputError("Each part must be 1 to 65536 ASCII letters.");
            }
            initials.append(Character.toUpperCase(part.charAt(0)));
        }
        return new Result(initials.toString());
    }
}
