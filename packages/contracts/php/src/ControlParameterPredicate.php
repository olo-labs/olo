<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts;

/** Bounded predicate AST. Control validates operator-specific fields, type, node/depth budgets and scalar literals; no executable expressions. */
final readonly class ControlParameterPredicate implements \JsonSerializable {
    public function __construct(
        public ControlParameterOperator $operator,
        public ?string $pointer = null,
        public ?ControlParameterType $type = null,
        public mixed $value = null,
        public ?array $values = null,
        public ?array $children = null
    ) {}

    /** Decode a structural model; canonical schema validation is also required. */
    public static function fromArray(array $data): self {
        if (array_diff(array_keys($data), ['operator', 'pointer', 'type', 'value', 'values', 'children']) || array_diff(['operator'], array_keys($data))) {
            throw new \InvalidArgumentException('Unknown or missing contract fields');
        }
        return new self(
            ControlParameterOperator::from($data['operator']),
            array_key_exists('pointer', $data) ? $data['pointer'] : null,
            array_key_exists('type', $data) ? ControlParameterType::from($data['type']) : null,
            array_key_exists('value', $data) ? $data['value'] : null,
            array_key_exists('values', $data) ? array_map(static fn ($item) => $item, $data['values']) : null,
            array_key_exists('children', $data) ? array_map(static fn ($item) => ControlParameterPredicate::fromArray($item), $data['children']) : null
        );
    }

    public function jsonSerialize(): object {
        return (object) array_filter(get_object_vars($this), static fn ($v) => $v !== null);
    }
}
