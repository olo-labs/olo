<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts;

/** Single-use IdP nonce bound privately to tenant, reviewer, signed IdP session, target digest, obligation, profile and current authority. It grants no access. */
final readonly class EnterpriseApprovalChallenge implements \JsonSerializable {
    public function __construct(
        public string $id,
        public string $nonce,
        public ControlStepUpProfile $profile,
        public string $targetDigest,
        public int $issuedAtUnixMs,
        public int $expiresAtUnixMs
    ) {}

    /** Decode a structural model; canonical schema validation is also required. */
    public static function fromArray(array $data): self {
        if (array_diff(array_keys($data), ['id', 'nonce', 'profile', 'targetDigest', 'issuedAtUnixMs', 'expiresAtUnixMs']) || array_diff(['id', 'nonce', 'profile', 'targetDigest', 'issuedAtUnixMs', 'expiresAtUnixMs'], array_keys($data))) {
            throw new \InvalidArgumentException('Unknown or missing contract fields');
        }
        return new self(
            $data['id'],
            $data['nonce'],
            ControlStepUpProfile::fromArray($data['profile']),
            $data['targetDigest'],
            $data['issuedAtUnixMs'],
            $data['expiresAtUnixMs']
        );
    }

    public function jsonSerialize(): object {
        return (object) array_filter(get_object_vars($this), static fn ($v) => $v !== null);
    }
}
