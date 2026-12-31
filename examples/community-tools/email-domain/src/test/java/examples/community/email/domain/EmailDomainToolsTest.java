// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package examples.community.email.domain;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import io.ololabs.toolgate.testing.ToolHarness;
import java.util.Map;
import org.junit.jupiter.api.Test;

class EmailDomainToolsTest {
    private static final String NAME = "email_domain";
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void examplesAndBoundaryCases() throws Exception {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            tools.assertExamples();
            assertEquals(JSON.readTree("{\"domain\":\"example.com\"}"),
                    tools.call(NAME, Map.of("email", "demo@EXAMPLE.COM")).output());
            assertEquals(JSON.readTree("{\"domain\":\"sub.example.co.uk\"}"),
                    tools.call(NAME, Map.of("email", "first.last@SUB.Example.CO.UK")).output());
        }
    }

    @Test
    void rejectsInvalidInput() {
        try (ToolHarness tools = ToolHarness.builder().build()) {
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("email", "a@b@c.com")).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("email", "demo@example")).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("email", "demo.example.com")).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("email", "")).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("email", "demo@example.com ")).errorCode());
            assertEquals("INVALID_ARGUMENT", tools.call(NAME, Map.of("email", "demo@ex\u00e4mple.com")).errorCode());
            assertEquals("INVALID_ARGUMENT",
                    tools.call(NAME, Map.of("email", "a".repeat(65537) + "@example.com")).errorCode());
        }
    }
}
