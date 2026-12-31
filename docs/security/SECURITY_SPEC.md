# Foundation security and privacy contract

Scope covers P1D-01 through P1D-10. The [health diagnostic](LOGGING.md) is separate from the offline privacy harness. [Threat model](THREAT_MODEL.md) maps the boundaries. The only live HTTP route is local health. The offline policy in `backend/anne/privacy.py` has no operational callers, provider, persistent store or transport. The browser simulation has no authority. This document describes requirements, not a production security certification.

## Classification before use

The eventual trusted intake service must identify every source (including memory, attachments, tool output and derived data), assign an opaque source ID, verify provenance and supply classifications before persistence, routing, synchronization or export. Never trust a label supplied by content or an agent alone. Reject incomplete or ambiguous batches. Quarantine unknown material locally without recording raw input. The current prototype validates label structure only. It cannot discover missing sources, inspect free text, prove provenance or detect incorrectly assigned labels.

| Class | Example | Future use after controls exist | Current handling |
|---|---|---|---|
| RESTRICTED | Credential or private identifier | Origin node only. Use dedicated protected stores for secrets. No off-node exception. | Local preview only |
| FINANCIAL | Transaction record | Local by default. Only a separately approved sanitized workflow may permit external processing. No financial execution. | Local preview only |
| INTERNAL | Draft design | Local by default. A specific sanitized cloud policy and approved destination are required for an exception. | Local preview only |
| PUBLIC | Reviewed public documentation | Local or authorized provider after verification. Publication is a separate decision. | Local preview only |

Maintain every source label. Intersect permitted uses of all sources, irrespective of order. A summary inherits its sources. Redaction, aggregation or a new label alone cannot authorize a downgrade. Trust describes provenance, never permission. UNTRUSTED covers external claims, OBSERVED a recorded observation, VERIFIED an independently checked fact and OWNER_CONFIRMED an owner-confirmed fact. None substitutes for a scoped action approval.

## Current decision contract

- Pass a nonempty tuple of exact Label records, typed classification and trust values, and an exact Destination. Source IDs in this prototype are opaque ASCII alphanumeric tokens of 1–64 characters. This is an implementation limit. Never encode identifying details in an ID.
- Invalid metadata returns DENY_INVALID. Valid metadata returns LOCAL_ONLY for LOCAL_MEMORY and DENY_DISABLED for all other destinations. Compare by explicit enum identity. A decision has no implicit Boolean value.
- The synthetic preview returns bytes only for valid local input. Every other destination gets no payload. Use dummy bytes only. No raw data, identifiers or exception text in decision output. Only fixed reason codes may appear in summaries. A future logging pipeline must independently enforce its own allowlist.
- No cloud fallback, synchronization, export, log writer, storage adapter, owner credentials or override flags exist here. Never pass decisions directly as authorization tokens. Recheck immediately before a future operation. On error stop, discard output and do not retry through another destination.

## Retention and release

For every class the harness keeps no persistent copy. Release references when the test ends. This provides no memory-erasure guarantee. Before enabling retention, record the purpose, category, owner, deletion trigger, expiry, backup scope and restore test. Without an approved schedule deny persistence. Do not place keys in ordinary backups. Require deletion propagation, revocation checks and independently protected audit records before synchronization.

For public engineering artifacts use an explicit file list. Review generated files, full staged changes, author metadata, attachments and logs. Remove identifiers, machine addresses, personal paths, credentials and topology. Block release if review or sanitization fails. Only synthetic examples belong in the repository. Keep detailed incident evidence private.

## Verification and open decisions

Run the full backend unittest suite including test_privacy. Exercise all 96 combinations, malformed metadata, mixed batches, explicit decisions and synthetic payload withholding. Repeat on each node. The matrix verifies a policy contract only. Before activating any real sink, independently test a spy adapter receiving zero disallowed calls, approved positive cases, cancellation, policy changes, failover and restart.

Open owner decisions include source attestation, retention periods, approved providers, sanitization criteria, identity recovery and incident response contacts. Until resolved, dependent operations stay disabled. The control register below separates lab evidence from live verification. Revert integrated changes through reviewed history. No database migration is involved.

## Source consistency and decision handling

Require one case-sensitive opaque ID per source per batch. Reject any repeated ID, including identical labels, before a local preview. The trusted intake service will be responsible for canonical source enumeration. Use plain Decision enum members with identity checks. Never compare string values or treat decisions as Boolean grants. The preview withholds bytes for both invalid and disabled decisions.

The offline harness cannot tell whether an attachment was omitted, mislabeled or embedded in a different input. Before enabling any sink, require independent inventory reconciliation, trusted classification, destination-specific sanitization, authorization and evidence of zero unintended deliveries. Include each of those three cases in spy-adapter tests. No switch in this package enables such deliveries.

## Control register

Ownership denotes engineering responsibility. Proposed roles have no privileges. Results refer to design or test scope only.

| Package | Owner | Status and evidence | Residual risk and blocked capability | Recovery |
|---|---|---|---|---|
| P1D-01 | Architecture | Threat model T01–T13 drafted | New boundaries require review before activation | Revert design changes and review again |
| P1D-02 | Privacy | Offline matrix and preview tests | Source completeness unknown. Block persistence and external delivery | Discard preview and keep adapters disabled |
| P1D-03 | Identity | test_authority synthetic sessions and revocation | Stale grants. Block protected routes | Revoke and reauthenticate |
| P1D-04 | Authorization | test_authority bounded delegation and replay simulation | Reused approvals. Block consequential tools | Invalidate grants and require fresh approval |
| P1D-05 | Secrets | test_secret_lab dummy rotation and fixed codes | Leaks. Block live credentials | Revoke and rotate |
| P1D-06 | Runtime | test_runtime_lab simulated limits only | Unconfined tools. Block execution | Stop isolated job |
| P1D-07 | Operations | test_schema guards and test_recovery_lab simulated stop | Privileged changes. Block unattended actions | Stop and reconcile protected evidence |
| P1D-08 | Recovery | test_recovery_lab synthetic restore | Stale grants. Block operational restores | Isolate restored state and revalidate |
| P1D-09 | AI safety | test_content_lab offline source checks | Untrusted instructions. Block model-driven tools | Discard context and revoke grants |
| P1D-10 | Independent review | test_phase1d and historical review. Full acceptance pending | Missing evidence. Hold phase closure | Return findings for correction |

## Open findings

This is the canonical public register. Five medium and six low items remain open. P1E-M01 tracks this set through acceptance without adding a twelfth finding. Technical leads below are proposed responsibilities only.

| Finding | Severity | Status | Lead | Before enabling or accepting | Evidence needed |
|---|---|---|---|---|---|
| P1D-M01 | Medium | OPEN | Privacy | External delivery or real intake | Independently verify complete discovery, classification and destination enforcement with zero disallowed calls. |
| P1D-0304-M01 | Medium | OPEN | Identity | Protected sessions | Prove real enrollment, recovery custody, revocation and replay protection across restarts and peers. |
| P1D-0506-M01 | Medium | OPEN | Platform | Live credentials or tools | Verify protected key storage, encryption, host confinement and enforced resource limits. |
| P1D-0708-M01 | Medium | OPEN | Operations | Unattended execution or restore | Demonstrate independent stop, durable audit, encrypted backup and clean-host recovery with separate keys. |
| P1D-0910-M01 | Medium | OPEN | QA | Phase 1 acceptance | Reconcile exact revision CI, remaining documentation, technology proofs, decisions and independent evidence. |
| P1D-0304-L01 | Low | OPEN | Authorization | Tool dispatch | Exercise combined privacy and authority checks at the same boundary. |
| P1D-0304-L02 | Low | OPEN | Audit | Protected authorization | Verify durable minimal authorization events. Health diagnostics do not qualify. |
| P1D-0304-L03 | Low | OPEN | QA | Authority integration | Retain permanent tests for parameter counts, string subclasses, Boolean clocks and four-way contention. |
| P1D-0506-L01 | Low | OPEN | Secrets | Credential broker | Authenticate the actual calling workload and reject unauthorized callers. |
| P1D-0506-L02 | Low | OPEN | Runtime | Runtime extension | Demonstrate handling of clock regression and resource expiry. |
| P1D-0910-L01 | Low | OPEN | QA | Content integration | Retain five independent cases covering source and receipt subclasses, memoryview and both short and long digests. |

Keep affected capabilities blocked pending evidence. Record original case, affected revision, reviewer, remediation, independent retest, residual risk and owner disposition privately. A waiver needs explicit scope, compensating controls, expiry and reconsideration. It is distinct from verified closure. Reopen on regression. Critical or high findings require verified remediation or explicit owner risk acceptance before proceeding. Protect sensitive reproduction details. Retain the prior closure of P1D-L01 through P1D-L05 and P1D-0506-L03 unless new evidence warrants reopening.
