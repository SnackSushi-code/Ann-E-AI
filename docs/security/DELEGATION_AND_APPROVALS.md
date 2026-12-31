# P1D-04 • Task authority and one-time decisions

Scope covers T02, T04, T08 and T09. The role path is a fixed fixture. Each role has one separate local identity. The runtime policy owner is responsible for this contract. The access checks live in backend/anne/authority.py. There is no tool, HTTP route, persistence or live model integration.

| Principal | Allowed in the lab | Excluded |
|---|---|---|
| Owner with current session | Assign an exact request, cancel, advance policy, rotate credentials or revoke device. Only the original session may approve its routed change. | No direct worker execution. A chat answer is never an approval. |
| Ann-E | Hand the assigned task to the CEO | No manager bypass or approval |
| CEO | Hand the same task to its manager | No direct worker routing or privilege grant |
| Manager | Hand the same task to its worker | No approval or scope change |
| Worker | Consume a routed simulation once | No re-delegation, policy change or self-approval |

## Execution boundary

- The only actions are PREVIEW_SAMPLE with routine risk and SIMULATE_CHANGE with consequential risk. The owner explicitly assigns both. The latter also requires a separately issued owner approval after routing. These return enum markers only. No data access is granted. Financial, shell, network, publication and physical operations are absent.
- Bind the node, task ID, action, target, parameter tuple, execution context, risk and policy revision in an immutable Request. Parameters must be a sorted tuple of at most eight unique key/value pairs with unique keys. Each identifier, key and value is a case-sensitive ASCII alphanumeric string of 1–64 characters. No free text or secrets. These are lab constraints. Reject noncanonical forms. Never silently alter scope.
- The local task record binds its owner session and exact request. The owner session binds to this instance's device generation. Delegation moves the single holder forward only. An agent cannot choose another identity through a role string. Role rotation and policy changes invalidate all tasks. A different request cannot reuse the approval. To revise a task cancel it and issue a new ID. A rejected mismatch does not mutate the original request.
- Approval is valid only for the recorded task and worker, bounded by both session and approval deadlines. An issued grant cannot be replaced. Cancel expired work and reassign with a new ID. One lock serializes checks, deletion and result generation. Two simultaneous uses produce one success at most. Restart discards pending work. No replay or retry service exists.
- Only operation names and outcomes are collected in volatile test evidence. This is not a tamper-resistant audit trail. No request content or credential should be included in published evidence.

## Verification and continuing blocks

Run test_authority and the entire suite. Include concurrent use, task interleaving, altered fields, wrong sessions, clarification strings, cancellation, stale policy and invalid delegation. A single-process race test cannot prove distributed atomicity. Before connecting a real tool require authenticated workload identities, persistent policy and delegation records, trusted source intake, independent audit and stop controls, atomic consumption with execution reconciliation, resource bounds and recovery drills. No agent may revise its own permissions. No implicit approvals through the workforce display.

P1D-M01 remains open. No destination restrictions are relaxed. Identity and privacy checks must both pass at future execution boundaries. P1D-03 and P1D-04 are prototype evidence only. P1D-05 through P1D-10 remain pending. Review again before expanding beyond one actor per role or authorizing real data. Rollback follows IDENTITY_AND_RECOVERY.md.
