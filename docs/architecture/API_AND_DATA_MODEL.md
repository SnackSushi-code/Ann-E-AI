# API and data model

**P1E design candidate · P1-02 · contract revision 1**

## Implemented boundary

The launcher's local GET /health returns HTTP 200 and {"status":"ok"} on success. It indicates liveness only. It cannot establish identity, database readiness, model availability or authorization. No proposed command below is an exposed endpoint.

The [fresh schema](../../backend/migrations/001_foundation.sql) and engine-specific guards model version 1 on SQLite and PostgreSQL. Install only on an empty test database using the engine's installation procedure. No upgrade or production rollback is provided.

| Existing table | Identity and constraints |
|---|---|
| schema_versions | Integer version key |
| nodes | node_id, positive config_revision and policy_revision |
| agents | (node_id, agent_id), role, parent_id and derived required_parent_role. At most one anne and one ceo per node. Only anne has no parent. Each ceo, manager and worker reports to anne, ceo and manager respectively on the same node |
| audit_events | event_id, node_id, nullable agent_id for system events, positive sequence_no unique within node, occurred_at, event_kind and classification. A supplied agent belongs to that node |

Reporting lines confer no permissions. Classifications are PUBLIC, INTERNAL, FINANCIAL and RESTRICTED. Do not infer permission from a label. The table alone cannot provide independent tamper evidence.

## Proposed local contracts

These are logical operations behind the [node backend](ARCHITECTURE.md). Transport and storage choices remain open. Use opaque IDs and bounded typed data, positive integer revisions for policy and configuration, opaque record revisions, UTC timestamps for display and trusted expiry checks for authorization. Reject malformed, oversized, duplicate-key or unknown fields and unsupported versions. Negotiate optional extensions explicitly. Do not fall back to a weaker contract.

Every normal request includes version, request ID, operation, node, purpose, policy revision and payload. Bind verified caller, session and device from trusted context. Never accept identity from a payload. Require task and delegation references for delegated work, source inventory and classifications for data, expected revision for updates and an idempotency key for mutations. Check scope again on retries. Scope keys to node, principal and operation. Atomically bind the key to canonical inputs and decision. Identical requests may retrieve a permitted prior status. Changed inputs under the same key fail with CONFLICT. A missing receipt requires reconciliation before another attempt.

Return version, request ID, status, safe reason code, permitted result or reference, current revision when visible and an authorized audit reference when recorded. Distinguish OK, ACCEPTED, DENIED, INVALID, STALE, CONFLICT, BLOCKED, UNAVAILABLE and OUTCOME_UNKNOWN. Never include secrets, raw prompts, internal paths or hidden resource existence in errors. Only retry temporary unavailability within budget with the same key and a known safe outcome. A timeout alone proves nothing.

| Operation | Required operation data | Result and invariant |
|---|---|---|
| model.select / model.invoke | Capability, input references, privacy limits, context size, time and cost ceiling | Eligible provider and model revision, then classified output reference, usage and evidence. Recheck before invocation. No eligible option blocks routing |
| memory.put / memory.query / memory.forget | Namespace, purpose, provenance, consent and retention scope, typed record or bounded filter or target revision | Scoped revision, filtered hits with provenance or suppression receipt. Propagate corrections and deletions to derived indexes. No automatic promotion of generated claims |
| agent.propose / agent.assign | Role, parent, task, execution node, narrower capabilities, budget and expiry | Inert proposal or assignment ID. Changes to organization need separate owner authorization. Refuse cycles, cross-node parentage and escalation. Both operations must respect the [foundation schema](../../backend/migrations/001_foundation.sql). The single_leader_per_role index limits each node to one Ann-E and one CEO at most. The required_parent_role column and parent foreign key enforce the four-tier hierarchy. |
| task.read / task.signal | Task ID and for a mutation a signal and typed evidence | Authorized state projection or next revision. Serialize per task, preserve child dependencies and cancellation |
| question.answer | Question ID, task revision and classified response | Record information only. Reevaluate the plan if scope changes |
| approval.decide | Verified owner, proposal revision, exact action binding, decision and expiry | Denial or local single-use grant reference. No execution on decision |
| tool.invoke / tool.receipt | Adapter version, exact arguments and destination, capability, budget and required grant or an existing operation reference for lookup | Protected receipt or unresolved outcome. Never invoke during lookup |
| audit.append / audit.read | Restricted writer with typed decision evidence or authorized reader with a bounded cursor | Durable event reference or redacted page. Reject updates and deletes through this interface |
| workforce.snapshot / workforce.follow | Viewer scope, node, generation and cursor for continuation | Filtered hierarchy and watermark or ordered events. Read only |
| sync.exchange | Enrolled peer, stream, epoch, watermark and eligible changes | Durable acknowledgement or stop per [sync specification](NODE_SYNC_SPEC.md) |

Emergency stop has an independent local control path, separate from ordinary admission. It takes precedence even if normal requests cannot be validated or logged. Record the stop when possible. Release requires authenticated owner recovery, reconciliation and new authorization.

## Proposed records and lifecycle

Scope operational records by node and opaque ID. Each mutable record has an expected predecessor and a new revision. Keep a task's parent, dependencies, assignee, original requester, plan revision, execution node, state, budget, deadlines and evidence references. Reject dependency cycles. Each input and derivative carries provenance, permitted purpose, effective restrictions, retention and deletion state. A task reference does not grant access to its inputs.

A proposal binds the exact operation and adapter version, normalized parameters, resource revisions, destination, task, caller and delegation chain, policy, node, budget and expiry. Material changes invalidate the decision. Follow [delegation rules](../security/DELEGATION_AND_APPROVALS.md). Before a consequential effect, revalidate everything and durably consume the matching grant once with an audit entry and dispatch intent. An adapter must support safe deduplication or block automatic retries. Correlate receipt, result and audit by operation ID. A crash after intent can leave an unknown outcome. Freeze dependent tasks until evidence resolves it. Cancellation cannot undo an existing effect.

## Task examples

Only task.signal initiates ask and request_approval. Bind each pending request to one task revision and request ID. Only question.answer may supply the answer event. Only approval.decide may supply the verified approve or reject event. These response events are internal results, never accepted directly from a task.signal caller. Reject stale or mismatched replies and close pending requests on cancellation.

Newly admitted tasks start queued. Only the scheduler can dispatch after checking prerequisites. The cases model resulting state transitions, including internal events. The cases below assume valid current context and evidence for each applicable signal. An approval signal represents a verified matching grant. Returning to queued never grants a capability. DENY means reject without changing state. Stop overrides every transition. Unsupported transitions default to denial.

```json
[
  {"from":"queued","signal":"dispatch","to":"running"},
  {"from":"running","signal":"ask","to":"waiting_input"},
  {"from":"waiting_input","signal":"answer","to":"queued"},
  {"from":"waiting_input","signal":"approve","to":"DENY"},
  {"from":"running","signal":"request_approval","to":"waiting_approval"},
  {"from":"waiting_approval","signal":"answer","to":"DENY"},
  {"from":"waiting_approval","signal":"approve","to":"queued"},
  {"from":"waiting_approval","signal":"reject","to":"cancelled"},
  {"from":"queued","signal":"cancel","to":"cancelled"},
  {"from":"cancelled","signal":"dispatch","to":"DENY"},
  {"from":"running","signal":"lose_receipt","to":"blocked"},
  {"from":"blocked","signal":"dispatch","to":"DENY"},
  {"from":"running","signal":"complete","to":"completed"},
  {"from":"completed","signal":"resume","to":"DENY"},
  {"from":"running","signal":"pause","to":"paused"},
  {"from":"paused","signal":"resume","to":"queued"},
  {"from":"running","signal":"fail","to":"failed"},
  {"from":"failed","signal":"dispatch","to":"DENY"},
  {"from":"running","signal":"cancel","to":"cancelled"},
  {"from":"paused","signal":"cancel","to":"cancelled"},
  {"from":"waiting_input","signal":"cancel","to":"cancelled"},
  {"from":"waiting_approval","signal":"cancel","to":"cancelled"},
  {"from":"blocked","signal":"cancel","to":"cancelled"}
]
```

Allow cancellation from any nonterminal state after fencing execution. Preserve unresolved effects separately. Pause running work at a safe checkpoint, then resume only to queued after fresh checks. A definitive failure ends in failed. A blocked operation needs reconciliation and a separately evaluated plan before requeue. Terminal tasks are immutable. Retrying a terminal task creates a linked successor subject to duplicate-effect checks.

## View and verification

Publish only after authoritative commit. A filtered [3D and accessible view](WORKFORCE_3D_SPEC.md) snapshot contains node, viewer-scoped generation, sequence watermark, visible reporting lines, tasks, effective capabilities and question or approval indicators. Each event includes node, generation, consecutive viewer sequence, event ID, time, agent, task, type, revision and opaque audit reference. A viewer sequence is independent of raw audit numbering. Apply a matching next event once. A duplicate with different binding, gap, disconnect or changed visibility invalidates the projection. Hide revoked data immediately, disable actions and fetch a fresh authorized snapshot. Playback cannot execute tools.

Before connecting services, verify duplicate submission, simultaneous grant consumption, changed arguments, lost receipts, policy revocation, inaccessible records, stop during dispatch, stale view and restart on both platforms. Require evidence for each outcome. Disable a failing integration and reconcile effects before recovery. Removing these documents requires no database changes.
