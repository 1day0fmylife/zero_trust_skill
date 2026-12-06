# Changelog

## 0.9.0 — 2026-12-07

- Add public synthetic agent evaluation corpus (14 cases, 42 claims), independent adjudication protocol, offline scoring/comparison, synthetic fixtures and 12 unit tests.
- Retain all 116 controls; bump catalog version and fixtures without adding AI-specific controls to ZTA.
- No real model runs, model ranking, automatic judge or certification. Public corpus is not a hidden benchmark.

## 0.8.0 — 2026-12-06

- Add configuration review profile, five local controls (116 total), six limited static rules for Kubernetes and resolved Compose JSON, JSON/SARIF output, review template and 14 unit tests.
- No live scanning, rendering or automatic compliance determination; unsupported formats remain manual review.
- Preserve prior IDs, update synthetic catalog-version fixtures. No general SARIF schema/consumer conformance claim.

## 0.7.0 — 2026-12-06

- Add vendor-neutral SCM integration profile, five local controls (111 total), a read-only catalog import planner and ten unit tests.
- Preserve old IDs, compare catalog revisions and require independent approval; never transfer assessments automatically or trigger enforcement.
- No product API/DB integration, publisher verification or production import implemented.

## 0.6.0 — 2026-12-06

- Add OSCAL compliance profile, five local controls (106 total), seven linked synthetic JSON documents and seven pinned official JSON schemas (downloaded separately).
- Add offline schema validation, limited lab bundle checks, 11 unit tests and CI.
- Preserve earlier control IDs; reassess scope and evidence before migrating reports. No general resolver, automatic export or compliance certification.

## 0.5.0 — 2026-12-06

- Add threat modeling and architecture assurance profile, 10 local controls (101 total), STRIDE, risk governance and resilience guidance.
- Add offline model validator, semantic record diff, synthetic model, review template and 12 unit tests.
- Model validation is not runtime verification; preserve earlier IDs and reassess scope when upgrading.

## 0.4.0 — 2026-12-06

- Add policy engineering profile, 10 local controls (91 total), profile index and one informative crosswalk group.
- Add strict synthetic contract, Python reference, OPA/Rego and Cedar policies and schema, 25 shared vectors, nine unit tests and a pinned real-engine CI job (including Cedar request serialization regression).
- Add lifecycle and policy review guidance; examples are not production enforcement or formal equivalence proofs.
- Bump local catalog version while preserving earlier IDs; reassessment required.

## 0.3.0 — 2026-12-06

- Add six engineering profiles (network, device, application, infrastructure, data, administration) and 30 local controls; preserve all previous IDs.
- Add machine-readable profile index and offline scope selection, six crosswalk groups, profile review template and tests.
- Bump local catalog version; assessments require explicit catalog version and review when migrating. No automatic certification.

## 0.2.0 — 2026-12-06

- Add six supplementary profiles and two assessment templates.
- Extend matrix to 51 controls while preserving original IDs; distinguish local mappings from official requirements.
- Add machine-readable local catalog and crosswalk, offline assessment validation, pinned OSCAL source import/verification and unit tests.
- Fix Markdown control table and clarify local source identifiers.
- Add source version register, maturity/control-assessment modes, evaluation scenarios and structural CI.
- Keep SP 800-82 Rev. 4 draft out of final baseline.

## 0.1.0 — 2026-12-06

- Initial independent Russian-language guide and Agent Skill based on SP 800-207 and SP 800-207A.
- Control mapping, four implementation profiles, templates, example and structural checks.
- Source download script; original PDFs not bundled due to container network restrictions.
