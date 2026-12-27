<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts;

/** JSON-configured policy predicates. At most 128 nodes, depth 8 and 64 KiB; unsupported runtime enforcement denies rather than ignoring this configuration. */
final readonly class ControlParameterRules implements \JsonSerializable {
    public function __construct(
        public array $requirements,
        public ControlParameterPredicate $predicate
    ) {}

    /** Decode a structural model; canonical schema validation is also required. */
    public static function fromArray(array $data): self {
        if (array_diff(array_keys($data), ['requirements', 'predicate']) || array_diff(['requirements', 'predicate'], array_keys($data))) {
            throw new \InvalidArgumentException('Unknown or missing contract fields');
        }
        return new self(
            array_map(static fn ($item) => ControlParameterRequirement::fromArray($item), $data['requirements']),
            ControlParameterPredicate::fromArray($data['predicate'])
        );
    }

    public function jsonSerialize(): object {
        return (object) array_filter(get_object_vars($this), static fn ($v) => $v !== null);
    }
}
