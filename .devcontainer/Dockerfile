# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# ToolGate uses npm; omit the base image's unused Yarn apt repository.
RUN rm -f /etc/apt/sources.list.d/yarn.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential libssl-dev pkg-config php-cli make \
    && rm -rf /var/lib/apt/lists/*

# Install only rustup here; post-create reads the toolchain from the checkout.
USER vscode
ENV CARGO_HOME=/home/vscode/.cargo
ENV RUSTUP_HOME=/home/vscode/.rustup
ENV PATH="/home/vscode/.cargo/bin:${PATH}"
RUN set -eu; \
    case "$(dpkg --print-architecture)" in \
        amd64) rust_arch=x86_64 ;; \
        arm64) rust_arch=aarch64 ;; \
        *) echo 'Unsupported Rust bootstrap architecture' >&2; exit 1 ;; \
    esac; \
    cd /tmp; \
    curl --fail --location --proto '=https' --tlsv1.2 \
        "https://static.rust-lang.org/rustup/dist/${rust_arch}-unknown-linux-gnu/rustup-init" -o rustup-init; \
    curl --fail --location --proto '=https' --tlsv1.2 \
        "https://static.rust-lang.org/rustup/dist/${rust_arch}-unknown-linux-gnu/rustup-init.sha256" -o rustup-init.sha256; \
    sha256sum --check rustup-init.sha256; \
    chmod +x rustup-init; \
    ./rustup-init -y --no-modify-path --default-toolchain none; \
    rm rustup-init rustup-init.sha256
USER root
