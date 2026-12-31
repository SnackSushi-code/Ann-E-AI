# Ann-E foundation threat model

Baseline is the merged foundation at 3a27343f6788. This is a design review of owned code using synthetic data. Windows and Ubuntu are separate trust domains. Either can operate without the other. Assume external documents and generated answers may be misleading, a user process may contact a local service, and a worker may request more access than intended. A privileged host administrator can modify local storage. No application-level guarantee covers a compromised operating system.

## Actual flows and planned boundaries

| Flow | Assets crossing the boundary | Current evidence and limits |
|---|---|---|
| Local client to backend on either node | Availability and configuration | backend/anne/app.py and __main__.py restrict binding and expose health. Local binding is not identity verification. |
| Test process to SQLite or disposable PostgreSQL | Node identity, reporting lines and audit integrity | backend/anne/storage.py and backend/migrations enforce selected invariants. The health route does not write events. No operational credentials are provisioned. |
| User to workforce display | Task status and intent | workforce3d/index.html simulates clarification. No live tools, persistent decisions or authorization. |
| Developer to repository and CI | Source, workflow integrity, public artifacts | .github/workflows/foundation.yml uses read-only contents, pinned actions and locked backend dependencies. Container tags can change. |
| Future intake to memory, agents and tools | Personal data, instructions, context and authority | Offline labels and previews only. All tool execution and durable memory remain outside this package. |
| Future node to peer or model provider | Classified inputs and derived outputs | No adapter. An approved peer remains a separate destination. Disabled by default. |

## Misuse cases, owners and checks

Priority expresses the impact if the affected capability were enabled. Rows are design risks, not confirmed incidents. Owners identify engineering responsibilities, not new agent appointments.

| ID and impact | Failure and consequence | Owner and control | Evidence or required verification |
|---|---|---|---|
| T01 High | Another local process requests protected data | Backend. Keep health minimal and require device and owner identity for protected routes | test_node health and settings today. P1D-03 must reject revoked sessions on both nodes. |
| T02 High | An external document asks a worker to send private context | Intake and tool broker. Preserve untrusted provenance and deny unauthorized destinations | test_privacy matrix and preview. P1D-09 must test live tool boundaries with benign fixtures. |
| T03 High | A public summary includes a restricted attachment | Privacy service. Intersect source permissions and fail closed on incomplete metadata | Mixed batch and invalid metadata tests. Source completeness and semantic classification remain unverified. |
| T04 High | A clarification is reused as permission or delegated to another worker | Policy service. Check original caller, delegate, target and one-time owner decision | Demo is illustrative. P1D-04 must reject altered targets, duplicate use and concurrent replay. |
| T05 High | Reconnection sends stale data or repeats an action | Synchronization service. Recheck peer identity, expiry and policy. Separate data replication from actions | Peer preview denied. P1D-03/04 and later integration tests must cover revoked peers and restart. |
| T06 High | A privileged writer modifies audit evidence or restores stale permissions | Storage and recovery. Separate runtime and administrative roles, protect audit copies and verify restores | test_schema and postgresql_guards.sql cover selected constraints. P1D-07/08 require independent stop and restore drills. |
| T07 High | Credentials or local identifiers reach logs, builds or public artifacts | Release engineering. Limit permissions, inspect staged files and discard payloads | Log and artifact previews denied. P1D-05/10 must check actual outputs and dummy key rotation. |
| T08 High | A worker consumes shared resources or proposes a change that disables oversight | Runtime and owner. Isolate workloads, cap resources, preserve independent stop and require reviewed changes | P1D-06/07 require interruption and isolation tests. No live workers here. |
| T09 High | A provider outage causes silent fallback or disclosure | Router. Reclassify every request, refuse unapproved destinations and keep restricted data on origin | Cloud preview denied. Test provider failure before enabling routing. |
| T10 Medium | A changing CI dependency alters verification results | Release engineering. Record versions and review changes before pin updates | Lockfile and current workflow. Image digest selection and repeatable build review remain open. |

## Response and review

For a suspected disclosure, stop the affected operation, prevent retries, preserve minimal private evidence, notify the owner directly and revoke affected grants. Resume only after independent verification and owner authorization. Local emergency stop must remain usable without the other node or model. These are required procedures for future implementation.

Repeat this review when adding a route, tool, provider, role, persistence layer, synchronization channel or physical control. Record each decision, affected boundary, evidence, residual risk and recovery plan. Keep operational details and real incident records outside the public tree.

## Additional trust boundaries

| ID and impact | Failure and consequence | Owner and control | Evidence or required verification |
|---|---|---|---|
| T11 High | An offline node continues using a grant revoked elsewhere | Identity and synchronization. Keep independent local stop available. Deny operations needing current remote authority while revocation state is unknown. Refresh grants before resuming. | P1D-03/04. Disconnect, revoke, reconnect, verify denial and no queued replay. Grant freshness remains undecided. |
| T12 High | A locked artifact already contains an unwanted change | Release engineering. Hash verification alone establishes byte identity. Review origin, provenance and dependency updates. Isolate builds. | P1D-10. Verify a synthetic artifact with unapproved provenance stays quarantined even when its test hash matches. |
| T13 High | A compromised runner alters output or misreports checks | Release engineering. Limit runner credentials, separate build and release authority and verify artifacts in an independent environment. | P1D-10. Reconcile a simulated mismatch against trusted source and withhold publication. No release authority is granted here. |
