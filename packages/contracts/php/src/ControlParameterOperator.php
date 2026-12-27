<?php
// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
// GENERATED FILE — DO NOT EDIT DIRECTLY; tools/contracts/generate.py
declare(strict_types=1);
namespace OloLabs\ToolGate\Contracts;

/** Canonical ControlParameterOperator wire values. */
enum ControlParameterOperator: string {
    case EQ = 'EQ';
    case IN = 'IN';
    case GT = 'GT';
    case GTE = 'GTE';
    case LT = 'LT';
    case LTE = 'LTE';
    case EXISTS = 'EXISTS';
    case ALL = 'ALL';
    case ANY = 'ANY';
    case NOT = 'NOT';
}
