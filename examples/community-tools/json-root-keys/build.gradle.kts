// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
plugins {
    id("io.ololabs.toolgate.sdk") version "1.0.0-dev.1"
}

group = "examples.community.json.root.keys"
version = "0.1.0"

repositories {
    mavenLocal()
    mavenCentral()
}

toolgate {
    // Pinned so an SDK upgrade never changes the generated descriptors until you move it.
    descriptorGeneration.set(1)
}

dependencies {
    // Use the JSON codec already supplied by the Java MCP runtime.
    compileOnly("io.ololabs.toolgate:toolgate-sdk-runtime-mcp:1.0.0-dev.1")
    testImplementation("org.junit.jupiter:junit-jupiter:5.14.2")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher:1.14.2")
}

tasks.withType<JavaCompile>().configureEach { options.release.set(17) }
tasks.test { useJUnitPlatform() }
