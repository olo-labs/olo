# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
ARG QUICKSTART_IMAGE=ololab/olo-toolgate-quickstart:dev
FROM ${QUICKSTART_IMAGE} AS cli
FROM eclipse-temurin:21-jdk-noble@sha256:70898f0f893a6b772a0f29834d8b022e3ac20b6a0c33a922973cf66342ef56be AS build
# Patch the independent Noble base before installing other packages.
# Zero retries mitigates CVE-2026-109518 while bootstrapping patched APT.
RUN test -s /etc/ssl/certs/ca-certificates.crt && \
    sed -i -e 's@http://@https://@g' \
      -e 's@https://archive.ubuntu.com@https://azure.archive.ubuntu.com@g' \
      -e 's@https://security.ubuntu.com@https://azure.archive.ubuntu.com@g' \
      /etc/apt/sources.list.d/ubuntu.sources && \
    apt-get -o APT::Update::Error-Mode=any -o Acquire::Retries=0 update && \
    apt-get -o Acquire::Retries=0 install -y --no-install-recommends --only-upgrade apt libapt-pkg6.0t64 && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' apt)" ge 2.8.4ubuntu0.1 && \
    dpkg --compare-versions "$(dpkg-query -W -f='${Version}' libapt-pkg6.0t64)" ge 2.8.4ubuntu0.1 && \
    apt-get install -y --no-install-recommends curl unzip git && rm -rf /var/lib/apt/lists/*
COPY --from=cli /usr/local/bin/toolgate /usr/local/bin/toolgate
WORKDIR /src
COPY gradlew settings.gradle.kts build.gradle.kts gradle.properties VERSION TOOL-SDK-GUIDE.md ./
COPY gradle/ gradle/
COPY packages/contracts/ packages/contracts/
COPY backend-libs/package-archive/ backend-libs/package-archive/
COPY backend-libs/service-authorization/ backend-libs/service-authorization/
COPY config/initial/ config/initial/
COPY apps/control-plane/build.gradle.kts apps/control-plane/build.gradle.kts
COPY tool-sdk/java-sdk/ tool-sdk/java-sdk/
COPY tool-sdk/json-sdk/ tool-sdk/json-sdk/
COPY examples/java-tools/ examples/java-tools/
COPY tools/ci/sdk-isolation.init.gradle tools/ci/sdk-isolation.init.gradle
RUN --mount=type=cache,id=toolgate-langchain-gradle,target=/root/.gradle \
    chmod +x gradlew examples/java-tools/gradlew && \
    ./gradlew --no-daemon --configure-on-demand --init-script tools/ci/sdk-isolation.init.gradle :publishJavaSdkLocally && \
    cd examples/java-tools && ./gradlew --no-daemon -PtoolgateSdkRepo=/src/build/sdk-repo :hotfolder:toolgatePackage :hotfolder-watch:toolgatePackage
FROM scratch
COPY --from=build /src/examples/java-tools/hotfolder/build/toolgate/hotfolder-0.1.0.olotool /hotfolder.olotool
# The hot-folder trigger (issue #274): a trigger-only package the deployment profile releases and assigns.
COPY --from=build /src/examples/java-tools/hotfolder-watch/build/toolgate/hotfolder-watch-0.1.0.olotool /hotfolder-watch.olotool
