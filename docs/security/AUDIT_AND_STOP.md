# P1D-07 • Audit and interruption

This offline exercise supplements the control register in SECURITY_SPEC.md for
T06 and T08. Operations owns interruption and audit evidence. RecoveryLab wraps
one NodeLab. No endpoint, live agent, OS process control, database or provider
is attached. The caller is a trusted local test driver. It creates a unique
opaque owner reference per controller. Possession models owner authority only.

## Contract

- Start stopped. Only the fixture owner may resume or issue a job. A stop or
  worker restart requires no credential, database, peer, model or audit success.
  Discard the worker and all tickets before recording the event. Repeated stops
  are safe. A false return from stop indicates loss of audit evidence. Inspect
  the stopped state independently. Never infer permission to continue.
- Serialize operations under one local lock. A step already inside the lock may
  complete before stop. After stop returns no previous ticket may advance the
  count. No preemption of a hung worker or bounded latency is demonstrated.
  A worker restart discards tickets and remains stopped until owner resume.
- Record fixed event codes only. Issue attempts and step attempts do not imply
  success. Only a recorded counted event increments the synthetic counter.
  Denials contain no caller input. Snapshot restore leaves the log intact.
- Each controller uses a fresh in-memory random key. Chain HMAC-SHA256 over
  a domain label, previous 32-byte tag and event code, starting at 32 zero
  bytes. Recompute against the controller-held tip before append and on
  inspection. Expose an immutable tuple of codes. Mutation, truncation,
  reordering, tag failure or an attempted append beyond 256 events causes
  a latched fault. The cap is a fixture bound. Fault status hides the count
  and events. Stop and preserve evidence privately if inspection fails.

## Evidence and limits

Run python -B -m unittest discover -s tests -v in backend on each node.
test_recovery_lab covers rejected commands, tamper cases, audit outages, slot
invalidation, racing work, worker restart and owner recovery. test_lab_regressions
adds rotation versus revocation and exact runtime input tests from prior review.
Record outcomes separately per node. Retain the existing schema and privacy tests.

The tip and key share the controller process. A hostile controller, replacement
of both log and anchor, and durable cross-process evidence are outside this
model. The log is lost on process exit. No guaranteed secure memory erasure.
Do not enable live jobs until there is an independently protected audit anchor,
durable stop state, authenticated reset, an out-of-process stop path and tested
termination under worker, storage, power and network failures. A new controller
starts locked with no history and cannot establish a prior clean shutdown.
See BACKUP_AND_RESTORE.md for rollback and unresolved controls.
