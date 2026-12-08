# Document Workbench benchmark tracker

Standalone static GitHub Pages site for synthetic document-task results. Planned coverage and completed observations are kept distinct; incomplete formats remain pending.

## Scope and public safety
The public aggregate JSON is allowlist-only. Never copy raw run rows, session identifiers, evaluator-only keys, backups, credentials/configuration, local paths or telemetry records here. The exporter reads a local snapshot and writes only approved aggregates. The study is independent and synthetic, not a vendor endorsement or production-readiness assessment. Unavailable telemetry is never zero-filled.

## Refresh aggregates
Provide paths as command-line arguments; keep the source snapshot outside this repository:

```sh
python -I scripts/export_public_summary.py /path/to/local/verified_results_snapshot.json data/benchmark-summary.json
python -I -m unittest discover -s tests -v
```

Review the output JSON before publishing. It validates run rollups and emits only aggregate quality, by-format counts/scores, access counts and explicit scope/telemetry notes. Only individually reviewed public artifacts belong under `assets/`. Never add the study workbook, raw sessions, downloaded models, evaluator-only materials or local logs.

## Hosting
Plain HTML, CSS and JavaScript. GitHub Pages can serve repository root on `main`; no build step or third-party runtime dependency is required. A web font is optional; system fallbacks are configured.
