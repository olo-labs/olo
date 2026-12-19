// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
package io.ololabs.toolgate.control;

import io.ololabs.toolgate.control.adapter.JsonSdkProcessWorker;
import java.net.URLClassLoader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfSystemProperty;
import static org.junit.jupiter.api.Assertions.*;

/** Real compiler and canonical CLI; no build mocks. Also runs in the foundation core-package gate. */
@EnabledIfSystemProperty(named = "toolgate.cli", matches = ".+")
class JsonSdkWorkerTest {
    private Path javaExecutable() { return Path.of(System.getProperty("java.home"), "bin", System.getProperty("os.name").startsWith("Windows") ? "java.exe" : "java"); }
    private byte[] source() throws Exception {
        var json = new com.fasterxml.jackson.databind.ObjectMapper();
        var source = (com.fasterxml.jackson.databind.node.ObjectNode) json.readTree(
                json.readTree(Path.of(System.getProperty("toolgate.fixtures")).toFile()).path("SdkBuilderSave").path("source").asText());
        source.put("sdkVersion", System.getProperty("toolgate.productVersion"));
        return json.writeValueAsBytes(source);
    }
    private record Exports(Path packageFile, Path sourceFile) {}
    private Exports standalone(byte[] source, Path work, Path exports) throws Exception {
        var libraries = Path.of(System.getProperty("toolgate.sdkLibraries"));
        java.net.URL[] urls;
        try (var files = Files.list(libraries)) {
            urls = files.filter(path -> path.toString().endsWith(".jar")).sorted()
                .map(path -> { try { return path.toUri().toURL(); } catch (java.net.MalformedURLException invalid) { throw new IllegalArgumentException(invalid); } })
                .toArray(java.net.URL[]::new);
        }
        // The standalone API must use the same installed dependency closure as
        // the worker, rather than Control's independently aligned Quarkus BOM.
        try (var loader = new URLClassLoader(urls, ClassLoader.getPlatformClassLoader())) {
            var api = loader.loadClass("io.ololabs.toolgate.jsonsdk.JsonSdk");
            var result = api.getMethod("bundle", byte[].class, Path.class, Path.class, Map.class)
                .invoke(null, source, work, exports, Map.of("TOOLGATE_CLI", System.getProperty("toolgate.cli")));
            return new Exports((Path) result.getClass().getMethod("packageFile").invoke(result),
                (Path) result.getClass().getMethod("sourceFile").invoke(result));
        }
    }
    @Test void builderWorkerAndStandaloneSdkProduceIdenticalPackagesAndSourceArchives() throws Exception {
        Path root = Path.of(System.getProperty("toolgate.workerWorkRoot")); Files.createDirectories(root);
        Path workerJobs = Files.createTempDirectory(root, "worker-proof-");
        Files.writeString(workerJobs.resolve("keep.txt"), "preserve unrelated data");
        var worker = new JsonSdkProcessWorker(javaExecutable(), Path.of(System.getProperty("toolgate.sdkLibraries")),
                Path.of(System.getProperty("toolgate.cli")), workerJobs, Duration.ofMinutes(2));
        var outputs = worker.build(source());
        Path proof = root.resolve("api-" + UUID.randomUUID());
        var direct = standalone(source(), proof.resolve("work"), proof.resolve("exports"));
        assertArrayEquals(Files.readAllBytes(direct.packageFile()), outputs.packageBytes());
        assertArrayEquals(Files.readAllBytes(direct.sourceFile()), outputs.sourceArchive());
        assertEquals("preserve unrelated data", Files.readString(workerJobs.resolve("keep.txt")));
        try (var files = Files.list(workerJobs)) { assertEquals(1, files.count()); }
    }
    @Test void timeoutKillsCompilationAndCleansOnlyItsOwnWorkspace() throws Exception {
        Path root = Path.of(System.getProperty("toolgate.workerWorkRoot")); Files.createDirectories(root);
        Path work = Files.createTempDirectory(root, "timeout-proof-");
        var worker = new JsonSdkProcessWorker(javaExecutable(), Path.of(System.getProperty("toolgate.sdkLibraries")),
                Path.of(System.getProperty("toolgate.cli")), work, Duration.ofMillis(1));
        assertThrows(java.io.IOException.class, () -> worker.build(source()));
        try (var files = Files.list(work)) { assertEquals(0, files.count()); }
    }
    @Test void compilerProcessEnforcesItsDeadlineWithoutAParentSupervisor() throws Exception {
        Path root = Path.of(System.getProperty("toolgate.workerWorkRoot")); Files.createDirectories(root);
        Path work = Files.createTempDirectory(root, "self-deadline-"); Files.write(work.resolve("toolgate.json"), source());
        var process = new ProcessBuilder(javaExecutable().toString(), "-Dtoolgate.sdk.workerTimeoutMs=1", "-cp",
                System.getProperty("toolgate.sdkLibraries") + java.io.File.separator + "*", "io.ololabs.toolgate.jsonsdk.Main", "bundle", work.toString(), work.resolve("exports").toString())
                .redirectOutput(ProcessBuilder.Redirect.DISCARD).redirectError(ProcessBuilder.Redirect.DISCARD).start();
        try {
            assertTrue(process.waitFor(10, java.util.concurrent.TimeUnit.SECONDS)); assertEquals(124, process.exitValue());
            assertFalse(Files.exists(work.resolve("exports/build.json")));
        } finally { process.destroyForcibly(); }
    }
}
