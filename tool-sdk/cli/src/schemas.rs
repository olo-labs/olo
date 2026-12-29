// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
//! Offline validation against the contract set v2 schemas embedded in the contracts crate.

use crate::Error;
use jsonschema::{Registry, Validator};
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::sync::OnceLock;

struct Schemas {
    registry: Registry<'static>,
    definitions: BTreeMap<String, Definition>,
}

struct Definition {
    uri: &'static str,
    validator: OnceLock<Result<Validator, String>>,
}

fn schemas() -> Result<&'static Schemas, Error> {
    static SCHEMAS: OnceLock<Result<Schemas, String>> = OnceLock::new();
    SCHEMAS
        .get_or_init(build)
        .as_ref()
        .map_err(|e| Error::Invalid(e.clone()))
}

fn build() -> Result<Schemas, String> {
    let mut registry = jsonschema::Registry::new();
    let mut definitions = BTreeMap::new();
    // Register both bundled versions so v2 can reuse closed endpoint health records.
    // Only v2 names are exposed by this validator; no network resolution is enabled.
    for (uri, content) in olo_toolgate_contracts::CANONICAL_SCHEMAS {
        let schema: Value = serde_json::from_str(content).map_err(|_| "invalid embedded schema")?;
        if uri.contains("/v2/") {
            for name in schema["$defs"]
                .as_object()
                .into_iter()
                .flatten()
                .map(|(n, _)| n)
            {
                definitions.insert(
                    name.clone(),
                    Definition {
                        uri,
                        validator: OnceLock::new(),
                    },
                );
            }
        }
        registry = registry
            .add(*uri, schema)
            .map_err(|_| "invalid embedded schema")?;
    }
    let registry = registry
        .prepare()
        .map_err(|_| "invalid embedded schema references")?;
    Ok(Schemas {
        registry,
        definitions,
    })
}

/// The first validation errors of `value` against the v2 definition `name`; empty when valid.
pub fn errors(name: &str, value: &Value) -> Result<Vec<String>, Error> {
    let schemas = schemas()?;
    let definition = schemas
        .definitions
        .get(name)
        .ok_or_else(|| Error::Invalid(format!("no v2 definition named {name}")))?;
    // The first worker frame must fit inside the invocation deadline. Compile only
    // the requested definition against the same offline registry and share it across calls.
    let validator = definition
        .validator
        .get_or_init(|| {
            let wrapper = json!({
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "$ref": format!("{}#/$defs/{name}", definition.uri)
            });
            jsonschema::options()
                .with_registry(&schemas.registry)
                .build(&wrapper)
                .map_err(|_| format!("cannot compile {name}"))
        })
        .as_ref()
        .map_err(|e| Error::Invalid(e.clone()))?;
    Ok(validator
        .iter_errors(value)
        .take(5)
        .map(|e| format!("{e} at {}", e.instance_path()))
        .collect())
}
