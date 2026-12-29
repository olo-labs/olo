# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
ARG RUNTIME_IMAGE
FROM ${RUNTIME_IMAGE}
USER 0:0
RUN apk add --no-cache openssl
USER 65532:65532
