<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts;

/** Required original argument type; missing, null or invalid values deny before policy matching. */
final readonly class ControlParameterRequirement implements \JsonSerializable {
    public function __construct(
        public string $pointer,
        public ControlParameterType $type,
        public ?int $minimum = null,
        public ?array $allowedValues = null
    ) {}

    /** Decode a structural model; canonical schema validation is also required. */
    public static function fromArray(array $data): self {
        if (array_diff(array_keys($data), ['pointer', 'type', 'minimum', 'allowedValues']) || array_diff(['pointer', 'type'], array_keys($data))) {
            throw new \InvalidArgumentException('Unknown or missing contract fields');
        }
        return new self(
            $data['pointer'],
            ControlParameterType::from($data['type']),
            array_key_exists('minimum', $data) ? $data['minimum'] : null,
            array_key_exists('allowedValues', $data) ? array_map(static fn ($item) => $item, $data['allowedValues']) : null
        );
    }

    public function jsonSerialize(): object {
        return (object) array_filter(get_object_vars($this), static fn ($v) => $v !== null);
    }
}
