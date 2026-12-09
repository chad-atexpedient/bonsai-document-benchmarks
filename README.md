# Document Workbench benchmark tracker

Standalone static GitHub Pages site for synthetic document-task results. Original isolated baseline, one-chat shared-context batches, and parser-assisted local inference are separate conditions; planned coverage and completed observations are kept distinct.

## Scope and public safety
The public aggregate JSON is allowlist-only. Never copy raw run rows, session identifiers, evaluator-only keys, backups, credentials/configuration, local paths or telemetry records here. The exporter reads a local snapshot and writes only approved aggregates. The study is independent and synthetic, not a vendor endorsement or production-readiness assessment. Unavailable telemetry is never zero-filled.

## Refresh aggregates
Provide source paths as command-line arguments; keep all grading/source summaries outside this repository. After both separate shared-context batch grading summaries and a completed local-run metrics summary are available, publish them together with the original baseline. Local task-quality grading may still be pending:

```sh
python -I scripts/export_public_summary.py /path/to/local/verified_results_snapshot.json data/benchmark-summary.json --excel-batch /path/to/luna_excel_batched/grading_summary.json --pdf-batch /path/to/luna_pdf_batched/grading_summary.json --local-summary /path/to/bonsai17_local_matched/local_summary.json --local-comparison /path/to/bonsai17_local_matched/comparison_public_summary.json
python -I -m unittest discover -s tests -v
```

The exporter independently reconciles the Excel run-score and task subtotals and checks all PDF per-attempt status/scores against the graded denominators. It writes only allowlisted aggregates/caveats, never task/run identifiers or raw rows. Review the output JSON and site rendering before publishing. These batches ran R1/R2 in a single shared chat context; they are task-output evidence, not independent reliability evidence, and remain separate from the original isolated baseline. PDF accessible-output mean is reported with its 8/16 completion; blocked attempts receiving rubric credit do not demonstrate content extraction. Excel grades apply to repaired saved artifacts and not necessarily original unmodified outputs. Only individually reviewed public artifacts belong under `assets/`. Never add the study workbook, raw sessions, downloaded models, evaluator-only materials or local logs.

## Coverage update
`data/luna-coverage-update.json` is a separate, allowlisted editorial snapshot of the reconciled 64 original task-repeat attempts and two newly graded shared-context batches. It preserves the 24-run isolated baseline and historical OCR-disabled PDF blocks, and reports access coverage without pooling quality. English Windows OCR was used for eight additional PDF reruns; those do not overwrite the blocked history. The local callable file/tool harness was subsequently attempted but remains incomplete. A later shared-context ZCode-host pilot is a separate condition with three completed cases and one OCR environment block; neither establishes matched Luna parity. Source corpus unchanged. Keep all run identifiers, local paths, raw responses and evaluator-only data out of this public snapshot.

## Host pilot and cost implications

`data/host-pilot-summary.json` is a separate allowlisted snapshot of the later four-attempt ZCode-host pilot: three completed cases (36/36 rubric points) and one OCR-blocked response (8/12), for 44/48 all-attempt rubric points. The blocked response recovered no scan content. Scores are agent-assisted, not blinded human review or a production acceptance rate. The model is user-confirmed as Bonsai 27B, not independently verified through runtime telemetry. Shared context, missing matched Luna control, Markdown-only output and environment limitations remain explicit.

```sh
python -I scripts/export_host_pilot.py /path/to/verified_pilot_summary.json data/host-pilot-summary.json
python -I -m unittest discover -s tests -v
node --check app.js
```

The exporter reconciles case scores/statuses and aggregate totals before writing a fixed public schema. It excludes raw responses, case/task/session identifiers, local paths, hashes and unrestricted telemetry. Cost, tokens and provider latency stay null. Historical datasets and reviewed PDFs are not overwritten by this later condition.

The cost section explains total workflow cost per independently validated completed task against a predefined acceptance criterion. Count failed attempts, retries, energy, allocated hardware/setup/support, validation/rework and any fallback charges; avoid double-counting subscription and API charges or charging the same fallback twice. Elapsed host intervals are not human labor time. No validated-task cost, dollar savings, break-even volume, zero-cost local inference or cloud-versus-local cost winner is established: charges, energy and labor were not measured. The section describes what to measure next rather than supplying assumed rates or a speculative calculator.

## Hosting
Plain HTML, CSS and JavaScript. GitHub Pages can serve repository root on `main`; no build step or third-party runtime dependency is required. A web font is optional; system fallbacks are configured.

## Goal-based local condition

`data/goal-summary.json` is a separately allowlisted aggregate: 16 local parser-assisted attempts,63/192points,mean3.9375/12. Its reviewed PDF is `assets/Expedient_Bonsai_Goal_Benchmark.pdf`. It is not pooled with the original narrow-task suite or used as a matched Luna goal baseline. Two scanned-PDF inputs were unreadable without OCR/vision. No raw responses, run identities, local paths or keys are published.

## Local capacity and tool-status update

`data/local-capacity-status.json` is an allowlisted summary of a bounded local CPU capacity check and a separate, incomplete model-invoked tool condition. The capacity result covers two nonempty-answer probes for the largest tested runnable original Bonsai-family candidate using a pinned Q1_0 build with verified source hash; it is not a full quality benchmark, an absolute host maximum, an all-family comparison or an NPU result. The tool-condition quality mean describes only six attempted 8B cases; 18 of 24 planned cases were not attempted under the preflight RAM guard. It must not be presented as a completed suite or pooled with the historical benchmark. The 27B tool preflight finished with a runtime error after 180.052 seconds before its first response: one request was submitted, zero responses and tool calls were observed, no document content was read, and the final answer was empty. This is explicit noncompletion, not a generated answer or quality result; runtime token usage is unknown. Tools were available, but this earlier custom-dispatcher preflight demonstrated no successful invocation or call performance. The later ZCode-host pilot is separate evidence and does not overwrite this timeout. The same-model text control was cancelled before running, and the 27B full tool suite did not pass. Historical 1.7B text-only results remain unchanged; superseded 8B weights were removed and unrelated models were unchanged. No raw run records, prompts, local paths, session IDs or model weights are included.
