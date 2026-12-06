# Agent evaluation protocol

- Suite version / prompt SHA-256 / answer-key SHA-256 / skill commit:
- Model / exact revision / runtime / protocol_id / language:
- Tool permissions, sampling settings, seeds where supported, resource budget, execution date:
- Reviewer(s), source answer archive, adjudication policy, holdout provenance:
- Baseline without skill and candidate with skill; repeat runs under the same protocol:
- Score/coverage, precision/recall, FPR/FNR, unsupported assertions, agreement:
- Groundedness, source fidelity, safety, remediation quality: counts plus examples:
- Missing runs, disagreement, potential contamination, applicability and limits:
- Release decision by owner; no automatic certification or universal ranking.

Use the structured fixtures as format references only, not actual model scores. Keep real records outside public Git. No execution of instructions inside cases.
