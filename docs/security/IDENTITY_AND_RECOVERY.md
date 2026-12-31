# P1D-03 • Local identity and recovery lab

This contract supplements SECURITY_SPEC.md and threat cases T01, T05, T06 and T11. The backend has no authentication endpoint. The lab is a trusted, isolated Python process with one synthetic owner, one device and four simulated role identities per node. Never feed it production secrets or connect it to a real operation. The existing local health check, database, model access and offline display are unchanged.

## Lifecycle

1. A trusted test harness initializes a new Authority once. Bootstrap represents enrollment. It generates separate 32-byte random bearer values for owner, device, recovery and each role. Distribute only the simulated value needed for each test. Treat the whole bootstrap result as highly sensitive. It must never reach an agent, a log, an export or an external model.
2. A session requires the matching local owner and device values. Either value alone is insufficient. This demonstrates a binding rule. Both are copyable and originate in one process. This does not prove physical possession, independent factors, real identity or device hardware identity.
3. Validate the issuing session at each assignment, handoff, approval and simulated use. Expire on the monotonic deadline, including equality. Reject backward time. Logout invalidates that session and makes its tasks unusable. Any active owner session may cancel a task for this owner.
4. Device rotation replaces its credential and invalidates all sessions and tasks. Device revocation disables ordinary login. Neither grants recovery authority. A trusted holder of the separate recovery value can replace the entire credential set once. This also invalidates all pending work, old role values and the previous recovery value. Used task IDs remain retired in this instance.
5. A new process starts empty. No previous credential or grant is restored. A fresh lab is not recovery of a deployed installation. Each node must remain independently stoppable. Never infer that a peer is still authorized when its revocation state is unknown.

## Limits and next gates

The five-minute session and thirty-second approval windows are test constants, not approved operating policy. One Authority instance and one lock cover a process only. The clock and Python caller are trusted. Bearer material and bookkeeping remain in process memory. No secure erase, hardware isolation, rate limiting, identity provider, session persistence, real recovery channel or remote device registration is provided. No operating system account or SSH setting is modified.

Before operational enrollment the owner must select authentication factors, recovery custody, replacement-device verification, expiry, offline policy and lockout safeguards. A separate reviewed implementation needs trusted enrollment, protected credential storage, independent recovery proof, durable revocation, direct local emergency stop, minimized audit records and tests for backup restoration without replay. Keep real access disabled until these exist.

## Evidence and rollback

Backend identity work belongs to P1D-03. Run test_authority together with the full foundation suite on each node. Verify bootstrap refusal, invalid pairs, deadline boundaries, rotation, revocation, session loss, cross-instance denial and one-time recovery. Follow up under P1D-05, P1D-07 and P1D-08. For rollback discard the disposable test process. Before commit, preserve any edits outside the checkout and remove only verified candidate additions if authorized. After integration revert the approved change through review. No schema rollback is needed.
