# Decision register

The owner decides scope, spending, permissions, integration and deployment separately. The status of a design cannot authorize execution. Keep sensitive rationale and dated approvals in the private record. Use the [development process](../DEVELOPMENT.md) for changes.

## Direction and evidence

| ID | Status | Decision and rationale | Consequence and verification |
|---|---|---|---|
| D01 | CONFIRMED | The owner directs Ann-E. Ann-E remains available during delegated work and can propose alternatives. The CEO coordinates managers and workers. | Only the owner can approve a change in roles or scope. Demonstrate overlapping tasks and uninterrupted conversation before live acceptance. |
| D02 | CONFIRMED | Each node must support independent work. Avoid a mandatory network coordinator. | Fail closed when a required peer or authorization is unavailable. Drill partition and reconciliation per the [sync specification](../architecture/NODE_SYNC_SPEC.md). |
| D03 | CONFIRMED | An interactive 3D workforce is required. Provide an accessible view of the same authorized state. | The offline demo is a prototype. Verify live events, visibility and recovery per the [workforce contract](../architecture/WORKFORCE_3D_SPEC.md). |
| D04 | CONFIRMED | Support engineering from concept through manufacturing, evidence-based hardware advice and supervised source review. | Separate a recommendation from purchase, physical operation, code integration or production release. Preserve alternatives and rollback. |
| D05 | CONFIRMED | Apply security controls throughout development. | Require independent verification at each real boundary. Maintain the [control register](../security/SECURITY_SPEC.md). |
| D06 | OBSERVED | The current launcher uses a flat Python package, FastAPI and a local liveness route. SQLite and PostgreSQL have separate disposable checks. | Retain reproducibility while technology proofs compare alternatives. These observations do not select production components. |
| D07 | PROPOSED | Use an allowlisted diagnostic record with an opaque request ID. A request dump could expose private values. | Test the [logging contract](../security/LOGGING.md) before integration. A change of sink requires new review. |
| D08 | PROPOSED | Dedicated security and infrastructure departments, forecasting and workshop automation are design options. | Compare smaller alternatives, resource costs and risks before any staffing or access decision. |

## Choices still requiring the owner

| ID | Status | Decision point | Evidence and safe default |
|---|---|---|---|
| D09 | OPEN | Before protected sessions or peer traffic | Compare enrollment, authentication, revocation, transport, key custody and conflict policies. Require a clean recovery drill. Keep peers disabled. |
| D10 | OPEN | Before retention, telemetry or backup | Decide classes, purpose, expiry, deletion, recovery time and loss limits, escalation and custodians. Require restore and deletion evidence. No new persistent sink. |
| D11 | OPEN | Before model, memory or tool connections | Benchmark each device, model placement, costs, egress and provider policies. No cloud fallback, spend or live adapters. |
| D12 | OPEN | Before runtime and interface selection | Compare desktop, browser, database, queue, cache, rendering and voice choices. Agree measured accessibility, performance and resource targets before acceptance. |
| D13 | OPEN | Before department or product activation | Decide role scope, first product, tool licenses, qualified reviewers and manufacturing limits. Keep consequential operations disabled. |
| D14 | OPEN | Before phase acceptance | Reconcile charter, evidence gaps, deferrals and residual risks with the owner. No automatic phase transition. |

For each revision record ID, prior revision, status, alternatives, tradeoffs, affected requirements, owner disposition, date, evidence, reopening trigger and rollback. Supersede earlier entries explicitly. Reopen when the trust boundary, evidence, cost or exposure changes.
