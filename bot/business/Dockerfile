# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
FROM python:3.12-slim-bookworm AS dependencies
RUN apt-get update && apt-get install -y --no-install-recommends gcc libjpeg62-turbo-dev zlib1g-dev libfreetype6-dev \
    && rm -rf /var/lib/apt/lists/*
COPY bot/business/requirements.txt /requirements.txt
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r /requirements.txt

FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng fonts-dejavu-core libjpeg62-turbo zlib1g libfreetype6 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=dependencies /wheels /wheels
RUN pip install --no-cache-dir --no-index /wheels/*.whl && rm -rf /wheels
COPY bot/__init__.py /app/bot/__init__.py
COPY bot/business /app/bot/business
USER 65532:65532
EXPOSE 8443
ENTRYPOINT ["python", "-m", "bot.business.server"]
