# Offline secrets and runtime checks

P1D-05 and P1D-06 supplement the control register in SECURITY_SPEC.md.
Evidence applies only to synthetic Python objects. No HTTP caller, migration,
model, secret provider, worker, tool dispatcher or change to privacy decisions.
These objects grant no operational authority. Discard the fixture after testing.

## P1D-05 / Secrets engineering

A trusted controller creates one DummyVault per simulated node and issues one
opaque in-memory handle. The current object alone matches. Rotation invalidates
the previous object under a lock. Revocation ends the lifecycle. New instances
cannot recognize old handles. The module logs only constant event names.
Test all paths with a capture handler and compare the complete message sequence
and arguments. Never log handles at a call site. Caller logs, configured handlers,
crashes and other application output still need separate review. No durable
audit, secure erasure, caller authentication or encryption is simulated.

Before live use, require a separate access-controlled OS credential store per
node. Use platform-protected wrapping keys and authenticated encryption through
reviewed libraries for any encrypted records. Bind records to node, purpose
and version. Only the trusted broker may resolve a reference for an authorized
operation. Keep plaintext and keys out of model context, workers, logs, ordinary
backups and synchronization. Require authenticated encrypted transport for any
approved remote broker operation. No external secret destination is approved.
Deny access on provider, identity, approval, policy or audit failure.

For suspected exposure suspend dependent use, revoke at the provider, rotate
under owner control, invalidate caches and grants, verify rejection of the old
version on every affected node, and review redacted evidence. Never roll back to
an exposed key. For loss, isolate the node, reverify ownership independently,
revoke old access and provision fresh material. Test restore in isolation before
reconnection. Recovery custody, escrow, provider choice, retention and recovery
targets remain owner decisions. Without approved recovery material, keep data
locked. Do not infer recoverability from this fixture.

## P1D-06 / Runtime engineering

The trusted test driver owns admission, cancellation and stop. Each ticket is a
bearer reference to one job in one instance. No caller identity is inferred.
Only COUNT on the exact virtual identifier fixture/sample records a synthetic
step. No real path is resolved. There are no callbacks, file reads, shell
commands, network requests or execution adapters. All other requests fail
closed. Explicit outcomes are observations only. A denied malformed request
does not debit a budget. Expiry or overflow invalidates the ticket.

Fixture constants are two simultaneous jobs, three simulated CPU ticks per job,
four cumulative memory units per job and a 30-second monotonic deadline.
They are test values, not operational policy. Charges do not measure CPU or RAM.
A lock serializes admission, charges, cancellation and stop. Stop clears that
instance and prevents reopening. A prior completed step is never undone.
Deadline checks occur on admission or step. There is no preemption, restart
latch, durable task state, authenticated stop or protection from in-process code.

Keep real workloads disabled until the backend verifies each caller and task,
privacy, approval and audit at dispatch, and independent OS controls confine
each worker. Require isolated identities, approved file roots with link checks,
denied network by default, enforced process, CPU and memory limits, independent
timeouts and process-tree termination. Exercise these on both nodes with a
disposable worker before enabling tools. Reconcile partial outcomes before
retry. Local emergency stop and restart drills remain under P1D-07.

## Evidence and rollback

Run python -B -m unittest discover -s tests -v from backend with the locked
environment. Inspect test_secret_lab and test_runtime_lab, then repeat on the
other node. Record results privately. Retain open intake and privacy issues.
Before integration, discard only verified candidate additions and leave the
baseline register intact. After integration use
a reviewed revert. No persistent records or dependencies change.
