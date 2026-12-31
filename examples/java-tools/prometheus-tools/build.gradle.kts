// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
plugins {
    id("io.ololabs.toolgate.sdk")
}

toolgate {
    // Pinned so an SDK upgrade never changes the generated descriptors until you move it.
    descriptorGeneration.set(1)
}

dependencies {
    implementation("com.fasterxml.jackson.core:jackson-databind:2.21.7")
    testImplementation("org.junit.jupiter:junit-jupiter:5.14.2")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher:1.14.2")
}

tasks.withType<JavaCompile>().configureEach { options.release.set(17) }
tasks.test { useJUnitPlatform() }

// Prepare synthetic SDK example settings only on fresh checkouts.
val preparePrometheusFixtures = tasks.register("preparePrometheusFixtures") {
    val example = layout.projectDirectory.file("toolgate.dev.example.json")
    val local = layout.projectDirectory.file("toolgate.dev.json")
    inputs.file(example)
    doLast {
        if (!local.asFile.exists()) example.asFile.copyTo(local.asFile, overwrite = false)
    }
}
tasks.named("toolgateCheck") { dependsOn(preparePrometheusFixtures) }
