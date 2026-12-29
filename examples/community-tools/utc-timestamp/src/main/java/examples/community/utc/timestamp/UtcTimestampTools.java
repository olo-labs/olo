// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.utc.timestamp;

import io.ololabs.toolgate.sdk.annotations.EffectSafety;
import io.ololabs.toolgate.sdk.annotations.Example;
import io.ololabs.toolgate.sdk.annotations.Param;
import io.ololabs.toolgate.sdk.annotations.ServerTool;
import io.ololabs.toolgate.sdk.annotations.ToolPackage;
import java.time.Instant;

@ToolPackage(id = "examples.community.utc.timestamp", name = "UTC timestamp", publisher = "laozhej")
public class UtcTimestampTools {
    public record Result(String timestamp) {}

    @ServerTool(name = "utc_timestamp", title = "UTC timestamp",
            description = "Format integer Unix seconds from 1970 through 2100 as a UTC timestamp.", effect = EffectSafety.READ_ONLY)
    @Example(arguments = "{\"seconds\":0}", expectedOutput = "{\"timestamp\":\"1970-01-01T00:00:00Z\"}")
    @Example(arguments = "{\"seconds\":4133980799}", expectedOutput = "{\"timestamp\":\"2100-12-31T23:59:59Z\"}")
    public Result utcTimestamp(@Param(description = "Unix timestamp in seconds", min = "0", max = "4133980799") long seconds) {
        return new Result(Instant.ofEpochSecond(seconds).toString());
    }
}
