# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
ARG ADMIN_UI_SOURCE=console-build
ARG CONTROL_SOURCE=build
ARG PACKAGE_CLI_SOURCE=package-cli-build
FROM rust:1.94.1-alpine@sha256:77237dd363a0b127bb5ef532c2d64c0deb380b738e43a9c4bdac73398d6d0a08 AS package-cli-build
WORKDIR /src
COPY Cargo.toml Cargo.lock rust-toolchain.toml VERSION TOOL-SDK-GUIDE.md ./
COPY packages/contracts/rust packages/contracts/rust
COPY packages/tenant-identity/rust packages/tenant-identity/rust
COPY crates/trigger-supervisor crates/trigger-supervisor
COPY apps/gateway/Cargo.toml apps/gateway/Cargo.toml
COPY apps/gateway/src apps/gateway/src
COPY apps/gateway/benches apps/gateway/benches
COPY apps/endpoint-client/Cargo.toml apps/endpoint-client/Cargo.toml
COPY apps/endpoint-client/src apps/endpoint-client/src
COPY apps/tool-host/Cargo.toml apps/tool-host/Cargo.toml
COPY apps/tool-host/src apps/tool-host/src
COPY tool-sdk/cli tool-sdk/cli
COPY tools/gateway/collect-notices.sh collect-notices.sh
RUN --mount=type=cache,id=toolgate-gateway-registry,target=/usr/local/cargo/registry \
    --mount=type=cache,id=toolgate-package-cli-musl,target=/src/target,sharing=locked \
    cargo build --release --locked -p toolgate-cli && cp target/release/toolgate /usr/local/bin/toolgate && \
    sh collect-notices.sh /licenses

FROM scratch AS package-cli-prebuilt
COPY build/ci/compiled/rust/toolgate /usr/local/bin/toolgate
COPY build/ci/compiled/rust/licenses /licenses
FROM ${PACKAGE_CLI_SOURCE} AS package-cli

FROM node:22-bookworm-slim@sha256:43ac6c60b8f89723f746e8a92ce91abd5017e627ce1ddfe4238355d3a30b772c AS console-build
WORKDIR /workspace
COPY package.json package-lock.json VERSION LICENSE ./
COPY packages/contracts/typescript/ packages/contracts/typescript/
COPY packages/contracts/schemas/ packages/contracts/schemas/
COPY packages/contracts/VERSION packages/contracts/VERSION
COPY apps/admin-ui/ apps/admin-ui/
COPY config/initial/ config/initial/
COPY tests/fixtures/contracts/v1/valid.json tests/fixtures/contracts/v1/valid.json
COPY tests/fixtures/contracts/v2/valid.json tests/fixtures/contracts/v2/valid.json
COPY tools/ui/build.mjs tools/ui/build.mjs
ARG BUILD_NUMBER=local
ENV TOOLGATE_BUILD=$BUILD_NUMBER
RUN npm ci --ignore-scripts && npm run ui:build && node tools/ui/build.mjs --metadata-only

# CI consumes the UI already checked and packaged by this run's foundation job.
FROM scratch AS console-prebuilt
COPY apps/admin-ui/dist/ /workspace/apps/admin-ui/dist/

FROM ${ADMIN_UI_SOURCE} AS console

FROM eclipse-temurin:21-jdk-noble@sha256:70898f0f893a6b772a0f29834d8b022e3ac20b6a0c33a922973cf66342ef56be AS build
WORKDIR /workspace
# Patch APT, glibc and shadow before other installs; require fixed package floors.
# Zero retries mitigates CVE-2026-109518 during bootstrap.
RUN test -s /etc/ssl/certs/ca-certificates.crt && \
    sed -i -e 's@http://@https://@g' \
      -e 's@https://archive.ubuntu.com@https://azure.archive.ubuntu.com@g' \
      -e 's@https://security.ubuntu.com@https://azure.archive.ubuntu.com@g' \
      /etc/apt/sources.list.d/ubuntu.sources && \
    apt-get -o APT::Update::Error-Mode=any -o Acquire::Retries=0 update && \
    apt-get -o Acquire::Retries=0 install -y --no-install-recommends --only-upgrade apt libapt-pkg6.0t64 libc6 libc-bin login passwd && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' apt)" ge 2.8.4ubuntu0.1 && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libapt-pkg6.0t64)" ge 2.8.4ubuntu0.1 && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libc6)" ge 2.39-0ubuntu8.13 && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libc-bin)" ge 2.39-0ubuntu8.13 && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' login)" ge 1:4.13+dfsg1-4ubuntu3.4 && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' passwd)" ge 1:4.13+dfsg1-4ubuntu3.4 && \
    apt-get install -y --no-install-recommends unzip python3 && rm -rf /var/lib/apt/lists/*
COPY gradlew gradlew.bat settings.gradle.kts build.gradle.kts gradle.properties VERSION ./
COPY gradle/ gradle/
COPY packages/contracts/ packages/contracts/
COPY backend-libs/package-archive/ backend-libs/package-archive/
COPY backend-libs/service-authorization/ backend-libs/service-authorization/
COPY apps/control-plane/ apps/control-plane/
COPY config/initial/ config/initial/
COPY --from=console /workspace/apps/admin-ui/dist/ apps/admin-ui/dist/
# Gradle configures every project included in settings, including the SDK modules.
COPY tool-sdk/java-sdk/ tool-sdk/java-sdk/
COPY tool-sdk/json-sdk/ tool-sdk/json-sdk/
COPY tool-sdk/python-sdk/ tool-sdk/python-sdk/
COPY core-mcp/ core-mcp/
COPY examples/java-tools/ examples/java-tools/
COPY deploy/compose/WorkflowStack/scripts/seal_assets.py /workspace/seal-workflow-assets.py
COPY deploy/compose/WorkflowStack/scripts/package_assets.py /workspace/package_assets.py
COPY --from=package-cli /usr/local/bin/toolgate /usr/local/bin/toolgate
COPY tools/ci/gradle_build.py /workspace/tools/ci/gradle_build.py
ARG QUARKUS_PROFILE=prod
RUN --mount=type=cache,target=/root/.gradle chmod +x gradlew && \
    python3 tools/ci/gradle_build.py --log-directory build/image-gradle/control -- ./gradlew --no-daemon --console=plain -PprebuiltAdminUi=true -Dquarkus.profile=${QUARKUS_PROFILE} :control-plane:quarkusBuild :sdk-json:installDist && \
    python3 core-mcp/build.py --cli /usr/local/bin/toolgate && \
    chmod +x examples/java-tools/gradlew && \
    cd examples/java-tools && ./gradlew --no-daemon -PtoolgateSdkRepo=/workspace/build/sdk-repo :hotfolder:toolgatePackage :hotfolder-watch:toolgatePackage && \
    cd /workspace && python3 seal-workflow-assets.py examples/java-tools build/workflow-stack-packages

# CI imports the exact captured profile and shared package outputs.
FROM scratch AS control-prebuilt
ARG QUARKUS_PROFILE=prod
COPY build/ci/compiled/control-${QUARKUS_PROFILE}/ /workspace/
COPY build/core-mcp/ /workspace/build/core-mcp/
COPY build/workflow-stack-packages/ /workspace/build/workflow-stack-packages/
FROM ${CONTROL_SOURCE} AS compiled

# Builder compiles canonical SDK projects; its fixed toolchain requires javac.
FROM eclipse-temurin:21-jdk-noble@sha256:70898f0f893a6b772a0f29834d8b022e3ac20b6a0c33a922973cf66342ef56be
ARG VERSION
ARG REVISION
LABEL org.opencontainers.image.title="OLO ToolGate Control Plane" \
      org.opencontainers.image.source="https://github.com/olo-labs/olo" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.version=$VERSION \
      org.opencontainers.image.revision=$REVISION
# Control and its composed images inherit fixes absent from the pinned base.
# Disable retries until APT itself is patched (CVE-2026-109518).
RUN test -s /etc/ssl/certs/ca-certificates.crt && \
    sed -i -e 's@http://@https://@g' \
      -e 's@https://archive.ubuntu.com@https://azure.archive.ubuntu.com@g' \
      -e 's@https://security.ubuntu.com@https://azure.archive.ubuntu.com@g' \
      /etc/apt/sources.list.d/ubuntu.sources && \
    apt-get -o APT::Update::Error-Mode=any -o Acquire::Retries=0 update && \
    DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=0 install -y --no-install-recommends \
      --only-upgrade apt libapt-pkg6.0t64 login passwd libbrotli1 libc-bin libc6 locales && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' apt)" ge 2.8.4ubuntu0.1 && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libapt-pkg6.0t64)" ge 2.8.4ubuntu0.1 && \
    for package in login passwd; do \
      dpkg --compare-versions "$(dpkg-query -W -f='${Version}' "$package")" ge 1:4.13+dfsg1-4ubuntu3.4 || exit 1; \
    done && \
    for package in libc-bin libc6 locales; do \
      dpkg --compare-versions "$(dpkg-query -W -f='${Version}' "$package")" ge 2.39-0ubuntu8.13 || exit 1; \
    done && \
    rm -rf /var/lib/apt/lists/*
WORKDIR /app
ARG CLIENT_ASSETS_DIR=deploy/client-assets/empty
ARG CLIENT_DOWNLOADS_DIRECTORY=""
COPY --chown=65532:65532 ${CLIENT_ASSETS_DIR}/ /opt/toolgate/client-downloads/
ENV TOOLGATE_CLIENT_DOWNLOADS_DIRECTORY=$CLIENT_DOWNLOADS_DIRECTORY
COPY --from=compiled --chown=65532:65532 /workspace/apps/control-plane/build/quarkus-app/ /app/
COPY --from=compiled /workspace/tool-sdk/json-sdk/build/install/toolgate-json-sdk/ /opt/toolgate/json-sdk/
COPY --from=compiled /workspace/build/core-mcp/ /opt/toolgate/core-mcp/
COPY --from=compiled /workspace/build/workflow-stack-packages/ /opt/toolgate/workflow-stack/packages/
COPY --from=package-cli /usr/local/bin/toolgate /usr/local/bin/toolgate
COPY --from=package-cli /licenses /usr/share/licenses/olo-toolgate/package-cli/
COPY LICENSE apps/control-plane/NOTICE.md /usr/share/licenses/olo-toolgate/
COPY apps/control-plane/gradle.lockfile /usr/share/licenses/olo-toolgate/third-party/gradle.lockfile
COPY tools/dependency-license-reviews.json /usr/share/licenses/olo-toolgate/third-party/
COPY package-lock.json /usr/share/licenses/olo-toolgate/third-party/package-lock.json
COPY LICENSE NOTICE.md /usr/share/licenses/olo-toolgate/
COPY RELEASE-NOTES.md /usr/share/doc/olo-toolgate/RELEASE-NOTES.md
USER 65532:65532
EXPOSE 8082 9092
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=70 -Djava.io.tmpdir=/tmp"
ENTRYPOINT ["java", "-jar", "/app/quarkus-run.jar"]
