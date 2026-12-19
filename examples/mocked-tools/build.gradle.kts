// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
plugins {
    // The SDK version every example builds against; each example applies the plugin without a version.
    id("io.ololabs.toolgate.sdk") apply false
}

subprojects {
    group = "io.ololabs.examples.mocked"
    val isolatedImage = providers.gradleProperty("toolgateJvmImageDigest")
        .orElse(providers.environmentVariable("TOOLGATE_JVM_IMAGE_DIGEST"))
    version = providers.gradleProperty("toolgatePackageVersion")
        .orElse(providers.provider { rootProject.file("../../VERSION").readText().trim() }).get()
    require(version.toString() != "0.1.0") { "Demo 3 requires a new isolated package version" }
    plugins.withId("io.ololabs.toolgate.sdk") {
        extensions.configure<io.ololabs.toolgate.gradle.ToolGateExtension> {
            baseImageDigest.set(isolatedImage)
        }
        tasks.named("toolgatePackage") {
            doFirst {
                require(isolatedImage.isPresent) {
                    "Demo 3 packages require an explicit qualified JVM image digest; native packaging is unsupported"
                }
            }
        }
    }
}
