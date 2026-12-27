<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts\V2;

/** One distinct reviewer approval of the exact immutable consent digest. Authentication expiry, when present, is enforced online. */
final readonly class EffectConsentReview implements \JsonSerializable {
    public function __construct(
        public string $obligationId,
        public string $reviewerUserId,
        public int $approvedAtUnixMs,
        public ?int $authenticationExpiresAtUnixMs = null
    ) {}

    /** Decode a structural model; canonical schema validation is also required. */
    public static function fromArray(array $data): self {
        if (array_diff(array_keys($data), ['obligationId', 'reviewerUserId', 'approvedAtUnixMs', 'authenticationExpiresAtUnixMs']) || array_diff(['obligationId', 'reviewerUserId', 'approvedAtUnixMs'], array_keys($data))) {
            throw new \InvalidArgumentException('Unknown or missing contract fields');
        }
        return new self(
            $data['obligationId'],
            $data['reviewerUserId'],
            $data['approvedAtUnixMs'],
            array_key_exists('authenticationExpiresAtUnixMs', $data) ? $data['authenticationExpiresAtUnixMs'] : null
        );
    }

    public function jsonSerialize(): object {
        return (object) array_filter(get_object_vars($this), static fn ($v) => $v !== null);
    }
}
