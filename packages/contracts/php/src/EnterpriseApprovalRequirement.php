<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts;

/** Immutable approval requirement selected by Control. A mandatory exact-consent requirement is separate from an operation ASK. */
final readonly class EnterpriseApprovalRequirement implements \JsonSerializable {
    public function __construct(
        public string $obligationId,
        public EnterpriseApprovalRequirementSource $source,
        public int $quorum,
        public ?ControlStepUpProfile $stepUp = null
    ) {}

    /** Decode a structural model; canonical schema validation is also required. */
    public static function fromArray(array $data): self {
        if (array_diff(array_keys($data), ['obligationId', 'source', 'quorum', 'stepUp']) || array_diff(['obligationId', 'source', 'quorum'], array_keys($data))) {
            throw new \InvalidArgumentException('Unknown or missing contract fields');
        }
        return new self(
            $data['obligationId'],
            EnterpriseApprovalRequirementSource::from($data['source']),
            $data['quorum'],
            array_key_exists('stepUp', $data) ? ControlStepUpProfile::fromArray($data['stepUp']) : null
        );
    }

    public function jsonSerialize(): object {
        return (object) array_filter(get_object_vars($this), static fn ($v) => $v !== null);
    }
}
