// Copyright 2026 OLO Labs
// SPDX-License-Identifier: Apache-2.0
//! Offline validation against the contract set v2 schemas embedded in the contracts crate.

use crate::Error;
use jsonschema::Validator;
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::sync::OnceLock;

struct Schemas {
    registry: jsonschema::Registry<'static>,
    models: BTreeMap<String, Model>,
}

struct Model {
    uri: String,
    validator: OnceLock<Result<Validator, String>>,
}

impl Schemas {
    fn validator(&self, name: &str) -> Result<&Validator, Error> {
        // Only embedded definition names can allocate a cache entry or select
        // a reference. Unknown caller input never grows the cache or fetches a URL.
        let model = self
            .models
            .get(name)
            .ok_or_else(|| Error::Invalid(format!("no v2 definition named {name}")))?;
        model
            .validator
            .get_or_init(|| {
                let wrapper = json!({"$schema": "https://json-schema.org/draft/2020-12/schema", "$ref": format!("{}#/$defs/{name}", model.uri)});
                jsonschema::options()
                    .with_registry(&self.registry)
                    .build(&wrapper)
                    .map_err(|_| format!("cannot compile {name}"))
            })
            .as_ref()
            .map_err(|error| Error::Invalid(error.clone()))
    }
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
    let mut definitions = Vec::new();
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
                definitions.push((name.clone(), uri.to_string()));
            }
        }
        registry = registry
            .add(*uri, schema)
            .map_err(|_| "invalid embedded schema")?;
    }
    let registry = registry
        .prepare()
        .map_err(|_| "invalid embedded schema references")?;
    let mut models = BTreeMap::new();
    for (name, uri) in definitions {
        models.insert(
            name,
            Model {
                uri,
                validator: OnceLock::new(),
            },
        );
    }
    Ok(Schemas { registry, models })
}

/// The first validation errors of `value` against the v2 definition `name`; empty when valid.
pub fn errors(name: &str, value: &Value) -> Result<Vec<String>, Error> {
    let validator = schemas()?.validator(name)?;
    Ok(validator
        .iter_errors(value)
        .take(5)
        .map(|e| format!("{e} at {}", e.instance_path()))
        .collect())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn first_frame_compiles_only_its_model_and_unknown_names_never_expand_the_cache() {
        let schemas = build().unwrap();
        let count = schemas.models.len();
        assert!(count > 100);
        assert!(schemas
            .models
            .values()
            .all(|model| model.validator.get().is_none()));
        for name in [
            "unknown",
            "https://invalid.example/schema",
            "../PackageManifest",
        ] {
            assert!(schemas.validator(name).is_err());
        }
        assert_eq!(schemas.models.len(), count);
        assert!(schemas
            .models
            .values()
            .all(|model| model.validator.get().is_none()));
        let validator = schemas.validator("LogFrame").unwrap();
        assert!(validator.is_valid(&json!({"kind":"LOG", "level":"info", "message":"ready"})));
        assert!(!validator.is_valid(&json!({"kind":"LOG", "level":"invalid", "message":"ready"})));
        assert_eq!(
            schemas
                .models
                .values()
                .filter(|model| model.validator.get().is_some())
                .count(),
            1
        );
        assert!(schemas.models["PackageManifest"].validator.get().is_none());
    }

    #[test]
    fn concurrent_calls_share_one_compilation_per_known_model() {
        let schemas = build().unwrap();
        std::thread::scope(|scope| {
            let calls: Vec<_> = (0..8)
                .map(|_| scope.spawn(|| schemas.validator("ResultFrame").unwrap()))
                .collect();
            let expected = schemas.validator("ResultFrame").unwrap();
            for call in calls {
                assert!(std::ptr::eq(expected, call.join().unwrap()));
            }
        });
        assert_eq!(
            schemas
                .models
                .values()
                .filter(|model| model.validator.get().is_some())
                .count(),
            1
        );
    }
}
