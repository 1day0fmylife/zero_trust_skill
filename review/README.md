# Static configuration review lab

Six defensive warning rules for local JSON files: Kubernetes Pod and apps/v1 Deployment/StatefulSet/DaemonSet, batch/v1 Job/CronJob; resolved, sanitized Compose JSON. Input is not a full Kubernetes or Compose schema; absence of findings is UNKNOWN. Unsupported formats and selected malformed fields do not produce a successful review. No template evaluation, external imports, deployment, live scanning, subprocesses or network. All input must already be prepared in an approved environment.

```bash
python3 scripts/config_review.py kubernetes review/fixtures/pod.json
python3 scripts/config_review.py compose review/fixtures/compose.json --output sarif
```

Output is JSON or SARIF 2.1.0 (OASIS format; no claim of complete schema/consumer conformance yet). Optional `--artifact` is a sanitized repository-relative path label. Reports include input digest, fixed messages, local control IDs and JSON Pointer, not arbitrary field values or fabricated line numbers. Artifact labels and service keys may still contain sensitive metadata; review before sharing. Do not upload reports automatically. Exit 0: selected checks completed (not a pass); 2: unsupported; 1: rejected input. Run on an isolated authorized workstation; trust parent directories and avoid special files. Bounds: 1 MiB, 48 levels, 30,000 nodes, 2,000 findings. This is not a production untrusted-input service.

Other formats are manual review only; see [profile](../references/profiles/config-review.md) and [template](../templates/config-review.md). Do not render untrusted Helm, Compose, Ansible, Terraform or other project input just to obtain JSON. The tool neither modifies nor reads beyond the explicitly supplied input and its own rule registry.
