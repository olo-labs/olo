<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts\V2;

/** Immutable exact-effect preview created by Control from authenticated original arguments and pinned reviewed mappings. Its canonical digest must be explicitly approved; ordinary invocation approval is not exact consent. Validity never exceeds original operation and credential deadlines. */
final readonly class EffectConsentPreview implements \JsonSerializable {
    public function __construct(
        public string $consentId,
        public string $tenantId,
        public string $operationId,
        public string $runId,
        public string $toolId,
        public string $action,
        public string $argumentsDigest,
        public array $resources,
        public string $profileDigest,
        public int $notBeforeUnixMs,
        public int $expiresAtUnixMs,
        public array $slots,
        public string $invocationDigest,
        public string $toolDigest,
        public string $packageDigest,
        public int $authorizationEpoch,
        public int $directoryRevision,
        public array $requirements
    ) {}

    /** Decode a structural model; canonical schema validation is also required. */
    public static function fromArray(array $data): self {
        if (array_diff(array_keys($data), ['consentId', 'tenantId', 'operationId', 'runId', 'toolId', 'action', 'argumentsDigest', 'resources', 'profileDigest', 'notBeforeUnixMs', 'expiresAtUnixMs', 'slots', 'invocationDigest', 'toolDigest', 'packageDigest', 'authorizationEpoch', 'directoryRevision', 'requirements']) || array_diff(['consentId', 'tenantId', 'operationId', 'runId', 'toolId', 'action', 'argumentsDigest', 'resources', 'profileDigest', 'notBeforeUnixMs', 'expiresAtUnixMs', 'slots', 'invocationDigest', 'toolDigest', 'packageDigest', 'authorizationEpoch', 'directoryRevision', 'requirements'], array_keys($data))) {
            throw new \InvalidArgumentException('Unknown or missing contract fields');
        }
        return new self(
            $data['consentId'],
            $data['tenantId'],
            $data['operationId'],
            $data['runId'],
            $data['toolId'],
            $data['action'],
            $data['argumentsDigest'],
            array_map(static fn ($item) => \OloLabs\ToolGate\Contracts\ResourceDescriptor::fromArray($item), $data['resources']),
            $data['profileDigest'],
            $data['notBeforeUnixMs'],
            $data['expiresAtUnixMs'],
            array_map(static fn ($item) => EffectConsentSlot::fromArray($item), $data['slots']),
            $data['invocationDigest'],
            $data['toolDigest'],
            $data['packageDigest'],
            $data['authorizationEpoch'],
            $data['directoryRevision'],
            array_map(static fn ($item) => \OloLabs\ToolGate\Contracts\EnterpriseApprovalRequirement::fromArray($item), $data['requirements'])
        );
    }

    public function jsonSerialize(): object {
        return (object) array_filter(get_object_vars($this), static fn ($v) => $v !== null);
    }
}
