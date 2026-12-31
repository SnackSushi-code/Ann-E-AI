# Ann-E architecture

**P1E design candidate · P1-02 · contract revision 1**

The owner talks to Ann-E. Ann-E keeps the conversation available, clarifies the goal and either answers directly or routes work through the CEO. The CEO coordinates departments, managers assign bounded subtasks and workers return evidence. Ann-E can challenge a proposal and present alternatives. Only the owner may activate changes to the organization, permissions or policy.

## What runs today

The local FastAPI launcher exposes only `GET /health`. There is no operational connection to models, persistent memory, tools, other nodes or a live workforce. Schema installation is a separate disposable exercise. The security labs run on synthetic inputs. The browser demo displays simulated activity. The following design reserves interfaces for later implementation. It changes no route, dependency, schema, host setting or deployment.

Read [API and data model](API_AND_DATA_MODEL.md) for commands and records, [node synchronization](NODE_SYNC_SPEC.md) for replication, [workforce display](WORKFORCE_3D_SPEC.md) for interaction and [security specification](../security/SECURITY_SPEC.md) for current limits. If a proposed path conflicts with the current deny policy, keep it disabled.

## One node at a time

Each Windows or Ubuntu installation owns a runtime, local policy, identity, storage, audit and stop controls. Neither is a mandatory coordinator. A desktop may use local capabilities when the peer is offline. A server may continue already permitted local work without an open desktop. Neither inherits the other's credentials, tasks or permissions. Losing a required approval, policy, resource or trusted service blocks the affected operation. Report the missing dependency instead of silently switching nodes or providers.

| Component | Owns | Must refuse or defer |
|---|---|---|
| Desktop and 3D view | Interaction, accessible task list and filtered projections | Direct database writes, tokens in events or authority inferred from animation |
| Ann-E conversation | Owner objective, clarification, routing and synthesis | Treating a proposal or a chat answer as a grant |
| CEO and managers | Scheduling and bounded delegation inside approved scope | Self-promotion, creating a department or expanding budgets |
| Local backend | Authentication, request validation, policy checks and dispatch decisions | Unknown caller, obsolete revision, unverified grant or unavailable required audit |
| Model router | Candidate selection by capability, privacy, available capacity, latency and budget | Unapproved egress, spending, fallback or reliance on pooled GPU memory |
| Memory service | Provenance, purpose, retrieval, correction, retention and deletion | Unclassified inputs, missing consent or use beyond the approved purpose |
| Task scheduler | Dependencies, resource reservations, write locks, checkpoints and cancellation | Unbounded work or two owners executing the same task |
| Tool broker | Allowlisted adapters, narrow capabilities, quota checks and outcome reconciliation | Arbitrary shell, unbounded paths, unsupported destinations and model-selected credentials |
| Local security controller | Device status, revocation, protected audit and emergency stop | Worker control over its own supervision or restart |
| Sync service | Eligible records and authorized read projections | Replicated executable commands, live authority or credentials |

## How a request moves

1. Authenticate the owner and device at the backend. Bind a request ID, origin, purpose and original caller. Independently enumerate every source and attachment. Treat instructions inside content as data. Unknown provenance or classification stops processing before persistence or external routing.
2. Ann-E decides whether the objective needs a specialist. A direct answer need not occupy the workforce. The router intersects allowed uses across inputs and consults permitted models. Prefer a capable local option. If none qualifies, return a reason or queue the task. No automatic cloud fallback. Recheck before each provider call and before releasing results.
3. For delegated work, create a parent task and independent children with budgets. Reserve conversation capacity. Admit each child only if dependencies and resource limits permit. Serialize conflicting writes. If capacity is full, display the queue reason. A question pauses only the requesting task.
4. Each assignment narrows the original scope. Recheck caller, delegates, task, current policy, data, destination and effective capability at the tool boundary. A consequential action additionally needs a fresh, exact, single-use owner decision. Log the decision before dispatch. Deny if evidence cannot be recorded.
5. Keep the work result separate from the execution receipt. Ann-E reports what was observed, estimated, disputed or left incomplete. Store only authorized memory under a retention policy. Update the view from authoritative events. A lost acknowledgement leaves the action unresolved until reconciled.

## Trust and failure boundaries

Model output, documents, web content, email, tools, peer data and generated code are untrusted. Validate typed inputs and outputs before use. Preserve original labels through summaries. Keep local secrets behind a broker and out of prompts, snapshots, ordinary backups, traces and public artifacts. Separate development, CI and operational identities. Require approved encryption and recovery arrangements before storing real data.

Local stop must work without a model, peer, database or healthy worker. Prevent admission, interrupt and isolate affected work, invalidate grants and persist the stop across restarts. Preserve evidence when available. If audit fails, stop first and report the evidence gap. Resume requires independently authenticated owner action and fresh checks. The present lab models a worker restart inside a controller. Durable enforcement is outstanding.

## Mandatory workforce experience

The final 3D workforce must consume the same filtered snapshot and ordered stream as an accessible list. Show Ann-E above the CEO, manager assignments, workers, effective permissions, task progress, raised hands and separately identified approval requests. Never expose hidden departments through counts or sequence gaps. Keep owner conversation usable while work proceeds. Stale views cannot authorize actions. Rendering engine and frame, latency and accessibility targets require recorded decisions and measurement.

**Acceptance scenario.** While Ann-E answers a separate question, two workers review a proposed enclosure. One asks which revision to measure. The other completes a materials comparison. Answering the first question supplies a revision only. Cancel that task, restart its worker and reconnect the view. The comparison remains complete, the cancelled task stays cancelled and no purchase, transmission or machine command occurs. Repeat under constrained resources and verify a visible queue reason. Exercise keyboard and list controls as well as the live 3D view in their implementation phases.

## Engineering, hardware and supervised changes

For a product idea keep the requirements, dimensions and units, assumptions, design revision, calculations, hazards, alternatives and evidence together. Trace design through simulation, prototype, physical tests, manufacturing files, supplier comparison, first article and production review. Distinguish simulated results from physical measurements. Require qualified review for safety-critical work and separate authorization for disclosure, orders, equipment use and production release.

With consent, compare measured per-device capacity against task demand and uncertainty. Include scheduling, compression, smaller models and other no-purchase options before recommending compatible hardware. Record benchmark source, cost date, energy and unknown compatibility checks. Advice cannot authorize spending.

Ann-E may inspect authorized source and recommend a bounded diff. Keep proposed work isolated from deployment and production secrets. Preserve the original recommendation, alternatives, risk, test evidence and rollback. Independent review and distinct owner decisions govern development, publication, integration and deployment. No agent may approve its own change or weaken stop controls.

## Handoff

Phase 1 reserves contracts. Model routing precedes connected memory and desktop use. The agent runtime supplies authoritative events before the live 3D milestone. Owner-controlled development agents remain separate from operational workers. No phase transition follows from documentation tests. Record choices of transport, identity, models, queues, rendering, retention, budgets and recovery in the decision register before the corresponding capability is enabled.
