// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
plugins {
    java
    alias(libs.plugins.quarkus)
}

val usePublishedContracts = providers.gradleProperty("usePublishedContracts").map(String::toBoolean).orElse(false)
// Pin initial configuration to the built release; upgrades never reseed stored tenant state.
val releaseConfigurations = groovy.json.JsonSlurper().parse(rootProject.file("config/initial/releases.json")) as Map<*, *>
val releaseConfiguration = (releaseConfigurations["releases"] as Map<*, *>)[rootProject.file("VERSION").readText().trim()] as String
val initialConfiguration = releaseConfiguration
check(initialConfiguration.matches(Regex("[A-Za-z0-9-]+"))) { "Invalid initial configuration bundle" }
val initialConfigurationDirectory = rootProject.file("config/initial/$initialConfiguration")
val contractsVersion = providers.gradleProperty("contractsVersion").getOrElse(rootProject.file("packages/contracts/VERSION").readText().trim())
dependencies {
    testImplementation(project(":service-authorization"))
    implementation(enforcedPlatform(libs.quarkus.bom))
    listOf("rest-jackson", "jdbc-postgresql", "flyway", "smallrye-jwt", "smallrye-health",
        "micrometer-registry-prometheus", "opentelemetry", "logging-json", "smallrye-openapi", "websockets-next")
        .forEach { implementation("io.quarkus:quarkus-$it") }
    implementation("org.flywaydb:flyway-database-postgresql")
    implementation(libs.sqlite.jdbc)
    implementation(libs.jackson.yaml)
    implementation(libs.json.schema)
    implementation(libs.cel)
    implementation(libs.bouncycastle.pkix)
    implementation(project(":package-archive"))
    implementation(project(":sdk-java-api"))
    implementation(project(":sdk-json"))
    if (usePublishedContracts.get()) {
        implementation("io.github.olo-labs:toolgate-contracts:$contractsVersion")
    } else {
        implementation(project(":contracts-java"))
    }
    testImplementation(libs.junit.jupiter)
    testImplementation(testFixtures(project(":package-archive")))
    testRuntimeOnly(libs.junit.launcher)
}

tasks.test {
    systemProperty("toolgate.published", usePublishedContracts.get())
    systemProperty("toolgate.fixtures", rootProject.file("tests/fixtures/contracts/v1/valid.json").absolutePath)
    systemProperty("toolgate.productVersion", rootProject.file("VERSION").readText().trim())
    // A fresh PostgreSQL boundary is supplied for each verification invocation.
    outputs.upToDateWhen { false }
}

// Worker proof has separate reports so the full regression evidence remains intact.
tasks.register<Test>("sdkWorkerTest") {
    description = "Builds real JSON SDK packages through the isolated worker and checks byte equality and cleanup"
    dependsOn("testClasses", ":sdk-json:installDist")
    testClassesDirs = sourceSets.test.get().output.classesDirs
    classpath = sourceSets.test.get().runtimeClasspath
    filter { includeTestsMatching("io.ololabs.toolgate.control.JsonSdkWorkerTest") }
    val cli = providers.environmentVariable("TOOLGATE_CLI").getOrElse("")
    doFirst { require(cli.isNotBlank()) { "sdkWorkerTest requires TOOLGATE_CLI pointing to the verified native package CLI" } }
    systemProperty("toolgate.cli", cli)
    systemProperty("toolgate.productVersion", rootProject.file("VERSION").readText().trim())
    systemProperty("toolgate.fixtures", rootProject.file("tests/fixtures/contracts/v1/valid.json").absolutePath)
    systemProperty("toolgate.sdkLibraries", rootProject.file("tool-sdk/json-sdk/build/install/toolgate-json-sdk/lib").absolutePath)
    systemProperty("toolgate.workerWorkRoot", rootProject.file("build/sdk-worker-e2e").absolutePath)
    outputs.upToDateWhen { false }
}

// Security conformance has an independent source set so it can run during migration
// work without weakening the ordinary regression suite or its compile boundaries.
val enterpriseTests = sourceSets.create("enterpriseTest") {
    compileClasspath += sourceSets.main.get().output
    runtimeClasspath += sourceSets.main.get().output
}
sourceSets.test { java.srcDir("src/sharedTest/java") }
sourceSets.test { resources.srcDir("src/enterpriseTest/resources") }
enterpriseTests.java.srcDir("src/sharedTest/java")
// The enforced Quarkus 3.40 BOM pins Guava 33.6.0; 33.7.2 fixes CVE-2026-102554.
val guava = libs.guava.get()
configurations.configureEach {
    resolutionStrategy.eachDependency {
        if (requested.group == guava.group && requested.name == guava.name) {
            useVersion(guava.version!!)
            because("CVE-2026-102554")
        }
    }
}
// OpenTelemetry is never overridden: the Quarkus OpenTelemetry extension calls internal classes of the SDK and
// exporters, and the SDK calls internal classes of the API, so any module off the BOM's version fails at startup
// (1.67.0 removed both). CVE-2026-118259 in the 1.62.0 API waits for a Quarkus release that ships 1.67.0 or later.
// This fails the build, not the started app, when any OpenTelemetry module leaves the BOM's version.
val quarkusOpenTelemetry = configurations.detachedConfiguration(
    dependencies.enforcedPlatform("io.quarkus.platform:quarkus-bom:${libs.versions.quarkus.get()}"),
    dependencies.create("io.opentelemetry:opentelemetry-sdk"),
).apply { resolutionStrategy.deactivateDependencyLocking() }
val verifyOpenTelemetryAlignment = tasks.register("verifyOpenTelemetryAlignment") {
    group = "verification"
    description = "Checks that every OpenTelemetry module is on the Quarkus BOM's version"
    val expected = quarkusOpenTelemetry.incoming.resolutionResult.rootComponent.map { root ->
        root.dependencies.filterIsInstance<org.gradle.api.artifacts.result.ResolvedDependencyResult>()
            .map { it.selected.moduleVersion!! }.single { it.name == "opentelemetry-sdk" }.version
    }
    val resolved = configurations.runtimeClasspath.flatMap { it.incoming.resolutionResult.rootComponent }.map { root ->
        val seen = mutableSetOf<org.gradle.api.artifacts.result.ResolvedComponentResult>()
        fun walk(component: org.gradle.api.artifacts.result.ResolvedComponentResult) {
            if (seen.add(component)) component.dependencies
                .filterIsInstance<org.gradle.api.artifacts.result.ResolvedDependencyResult>().forEach { walk(it.selected) }
        }
        walk(root)
        seen.mapNotNull { it.moduleVersion }.filter { it.group == "io.opentelemetry" }.map { "${it.name}:${it.version}" }
    }
    doLast {
        val bom = expected.get()
        val drifted = resolved.get().filter { it.substringAfter(":").removeSuffix("-alpha") != bom }
        check(drifted.isEmpty()) {
            "OpenTelemetry modules must match the Quarkus BOM ($bom); upgrade Quarkus instead of overriding them. " +
                "Found: ${drifted.joinToString()}"
        }
    }
}
tasks.named("check") { dependsOn(verifyOpenTelemetryAlignment) }
tasks.named("quarkusBuild") { dependsOn(verifyOpenTelemetryAlignment) }
configurations[enterpriseTests.implementationConfigurationName].extendsFrom(configurations.testImplementation.get())
configurations[enterpriseTests.runtimeOnlyConfigurationName].extendsFrom(configurations.testRuntimeOnly.get())
tasks.register<Test>("enterpriseTest") {
    description = "Runs enterprise group graph and authorization conformance tests"
    dependsOn("quarkusBuild")
    systemProperty("toolgate.control.runner", layout.buildDirectory.file("quarkus-app/quarkus-run.jar").get().asFile.absolutePath)
    systemProperty("toolgate.fixtures", rootProject.file("tests/fixtures/contracts/v1/valid.json").absolutePath)
    testClassesDirs = enterpriseTests.output.classesDirs
    classpath = enterpriseTests.runtimeClasspath
    useJUnitPlatform()
    outputs.upToDateWhen { false }
}
tasks.check { dependsOn("enterpriseTest") }

val runningInCi = providers.environmentVariable("CI").map { it == "true" }.orElse(false)
tasks.withType<Test>().matching { it.name == "test" || it.name == "enterpriseTest" }.configureEach {
    if (runningInCi.get()) {
        failFast = true
        systemProperty("junit.jupiter.execution.timeout.default", "6 m")
        systemProperty("junit.jupiter.execution.timeout.thread.mode.default", "SEPARATE_THREAD")
        systemProperty("junit.jupiter.execution.timeout.threaddump.enabled", "true")
        testLogging {
            events("started", "failed", "skipped")
            exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL
        }
    }
}

val consoleDirectory = rootProject.file("apps/admin-ui/dist")
val prebuiltConsole = providers.gradleProperty("prebuiltAdminUi").map(String::toBoolean).getOrElse(false)
val buildAdminUi = tasks.register<Exec>("buildAdminUi") {
    workingDir(rootProject.projectDir)
    commandLine("node", "tools/ui/build.mjs")
    inputs.files(rootProject.fileTree("apps/admin-ui") { exclude("dist/**", "node_modules/**", "coverage/**", "test-results/**") })
    inputs.files(rootProject.fileTree("packages/contracts/typescript/src"), rootProject.file("package-lock.json"), rootProject.file("VERSION"), rootProject.file("LICENSE"), rootProject.file("tools/ui/build.mjs"))
    inputs.files(rootProject.fileTree("config/initial"))
    outputs.dir(consoleDirectory)
    enabled = !prebuiltConsole
}

abstract class VerifyConsoleArtifact : DefaultTask() {
    @get:InputFile abstract val metadata: RegularFileProperty
    @get:Input abstract val releaseVersion: Property<String>
    @get:Input abstract val contractVersion: Property<String>
    @TaskAction fun verify() {
        val content = metadata.get().asFile.readText()
        check(content.contains("\"version\": \"${releaseVersion.get()}\"") && content.contains("\"contracts\": \"${contractVersion.get()}\"")) {
            "Admin UI artifact version mismatch; run node tools/ui/build.mjs"
        }
    }
}
val verifyAdminUi = tasks.register<VerifyConsoleArtifact>("verifyAdminUi") {
    dependsOn(buildAdminUi)
    metadata.set(consoleDirectory.resolve("release.json"))
    releaseVersion.set(rootProject.file("VERSION").readText().trim())
    contractVersion.set(contractsVersion)
}

tasks.processResources {
    dependsOn(verifyAdminUi)
    from(rootProject.file("VERSION")) {
        into("META-INF")
        rename { "toolgate-product.version" }
    }
    from(consoleDirectory) { into("META-INF/resources/console"); exclude(".vite/**") }
    from(initialConfigurationDirectory) { into("initial-configuration"); include("*.json") }
    from(rootProject.file("packages/contracts/openapi/control-v1.yaml")) {
        into("META-INF")
        rename { "openapi.yaml" }
    }
}
