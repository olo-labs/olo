<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts;

/** Pinned trusted IdP requirements. Signed sid, nonce, auth_time, acr and amr evidence is required; JSON flags cannot establish authentication. */
final readonly class ControlStepUpProfile implements \JsonSerializable {
    public function __construct(
        public string $id,
        public string $issuer,
        public string $audience,
        public array $acrValues,
        public array $amrValues,
        public int $maxAgeSeconds,
        public int $challengeTtlSeconds
    ) {}

    /** Decode a structural model; canonical schema validation is also required. */
    public static function fromArray(array $data): self {
        if (array_diff(array_keys($data), ['id', 'issuer', 'audience', 'acrValues', 'amrValues', 'maxAgeSeconds', 'challengeTtlSeconds']) || array_diff(['id', 'issuer', 'audience', 'acrValues', 'amrValues', 'maxAgeSeconds', 'challengeTtlSeconds'], array_keys($data))) {
            throw new \InvalidArgumentException('Unknown or missing contract fields');
        }
        return new self(
            $data['id'],
            $data['issuer'],
            $data['audience'],
            array_map(static fn ($item) => $item, $data['acrValues']),
            array_map(static fn ($item) => $item, $data['amrValues']),
            $data['maxAgeSeconds'],
            $data['challengeTtlSeconds']
        );
    }

    public function jsonSerialize(): object {
        return (object) array_filter(get_object_vars($this), static fn ($v) => $v !== null);
    }
}
