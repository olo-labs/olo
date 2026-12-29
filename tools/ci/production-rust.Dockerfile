# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
FROM rust:1.94.1-alpine@sha256:77237dd363a0b127bb5ef532c2d64c0deb380b738e43a9c4bdac73398d6d0a08 AS rust-build
WORKDIR /src
COPY Cargo.toml Cargo.lock rust-toolchain.toml VERSION TOOL-SDK-GUIDE.md ./
COPY packages/contracts/rust packages/contracts/rust
COPY packages/tenant-identity/rust packages/tenant-identity/rust
COPY crates/trigger-supervisor crates/trigger-supervisor
COPY apps/gateway apps/gateway
COPY apps/endpoint-client apps/endpoint-client
COPY apps/tool-host apps/tool-host
COPY tool-sdk/cli tool-sdk/cli
# The CLI embeds the community guide for `toolgate guide`.
COPY TOOL-SDK-GUIDE.md TOOL-SDK-GUIDE.md
COPY tools/gateway/collect-notices.sh /src/collect-notices.sh
RUN --mount=type=cache,id=toolgate-gateway-registry,target=/usr/local/cargo/registry \
    --mount=type=cache,id=toolgate-quickstart-musl,target=/src/target,sharing=locked \
    find apps/gateway/src apps/endpoint-client/src apps/tool-host/src tool-sdk/cli/src packages/contracts/rust/src packages/tenant-identity/rust/src -type f -exec touch {} + && \
    cargo build --release --locked -p olo-toolgate-gateway --bin olo-toolgate-gateway -p olo-toolgate-tool-host --bin olo-toolgate-tool-host -p toolgate-cli --bin toolgate && \
    cp target/release/olo-toolgate-gateway target/release/olo-toolgate-tool-host target/release/toolgate /usr/local/bin/ && \
    sh /src/collect-notices.sh /licenses

FROM scratch
COPY --from=rust-build /usr/local/bin/olo-toolgate-gateway /usr/local/bin/olo-toolgate-tool-host /usr/local/bin/toolgate /
COPY --from=rust-build /licenses /licenses/
