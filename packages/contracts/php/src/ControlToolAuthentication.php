<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts;

/** Reviewed credential reference for one tool/route on this execution binding. A stored profile is not execution authority or proof of broker support. */
final readonly class ControlToolAuthentication implements \JsonSerializable {
    public function __construct(
        public string $id,
        public string $toolId,
        public string $routeId,
        public string $targetOrigin,
        public ControlToolAuthMethod $method,
        public string $credentialOwner,
        public string $secretName,
        public array $scopes,
        public ?string $header = null,
        public ?string $clientId = null,
        public ?string $tokenEndpoint = null,
        public ?string $audience = null
    ) {}

    /** Decode a structural model; canonical schema validation is also required. */
    public static function fromArray(array $data): self {
        if (array_diff(array_keys($data), ['id', 'toolId', 'routeId', 'targetOrigin', 'method', 'credentialOwner', 'secretName', 'header', 'clientId', 'tokenEndpoint', 'audience', 'scopes']) || array_diff(['id', 'toolId', 'routeId', 'targetOrigin', 'method', 'credentialOwner', 'secretName', 'scopes'], array_keys($data))) {
            throw new \InvalidArgumentException('Unknown or missing contract fields');
        }
        return new self(
            $data['id'],
            $data['toolId'],
            $data['routeId'],
            $data['targetOrigin'],
            ControlToolAuthMethod::from($data['method']),
            $data['credentialOwner'],
            $data['secretName'],
            array_map(static fn ($item) => $item, $data['scopes']),
            array_key_exists('header', $data) ? $data['header'] : null,
            array_key_exists('clientId', $data) ? $data['clientId'] : null,
            array_key_exists('tokenEndpoint', $data) ? $data['tokenEndpoint'] : null,
            array_key_exists('audience', $data) ? $data['audience'] : null
        );
    }

    public function jsonSerialize(): object {
        return (object) array_filter(get_object_vars($this), static fn ($v) => $v !== null);
    }
}
