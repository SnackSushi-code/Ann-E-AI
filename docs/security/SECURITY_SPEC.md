# Foundation security and privacy contract

Scope covers P1D-01 and P1D-02. [Threat model](THREAT_MODEL.md) maps the boundaries. The only live HTTP route is local health. The offline policy in `backend/anne/privacy.py` has no operational callers, provider, persistent store or transport. The browser simulation has no authority. This document describes requirements, not a production security certification.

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

Open owner decisions include source attestation, retention periods, approved providers, sanitization criteria, identity recovery and incident response contacts. Until resolved, dependent operations stay disabled. P1D-03 through P1D-10 own implementation and independent evidence. Roll back this additive prototype by removing only its four reviewed files from a disposable copy or reverting the eventual approved commit. No database migration is involved.

## Source consistency and decision handling

Require one case-sensitive opaque ID per source per batch. Reject any repeated ID, including identical labels, before a local preview. The trusted intake service will be responsible for canonical source enumeration. Use plain Decision enum members with identity checks. Never compare string values or treat decisions as Boolean grants. The preview withholds bytes for both invalid and disabled decisions.

The offline harness cannot tell whether an attachment was omitted, mislabeled or embedded in a different input. Before enabling any sink, require independent inventory reconciliation, trusted classification, destination-specific sanitization, authorization and evidence of zero unintended deliveries. Include each of those three cases in spy-adapter tests. No switch in this package enables such deliveries.

## Control register

Ownership denotes engineering responsibility. Proposed roles have no privileges. Results refer to design or test scope only.

| Package | Owner | Status and evidence | Residual risk and blocked capability | Recovery |
|---|---|---|---|---|
| P1D-01 | Architecture | Threat model T01–T13 drafted | New boundaries require review before activation | Revert design changes and review again |
| P1D-02 | Privacy | Offline matrix and preview tests | Source completeness unknown. Block persistence and external delivery | Discard preview and keep adapters disabled |
| P1D-03 | Identity | Pending session and revocation tests | Stale grants. Block protected routes | Revoke and reauthenticate |
| P1D-04 | Authorization | Pending delegation and replay tests | Reused approvals. Block consequential tools | Invalidate grants and require fresh approval |
| P1D-05 | Secrets | Pending rotation and redaction tests | Leaks. Block live credentials | Revoke and rotate |
| P1D-06 | Runtime | Pending isolation and quota tests | Unconfined tools. Block execution | Stop isolated job |
| P1D-07 | Operations | Partial schema tests. Stop drills pending | Privileged changes. Block unattended actions | Stop and reconcile protected evidence |
| P1D-08 | Recovery | Restore rehearsal pending | Stale grants. Block operational restores | Isolate restored state and revalidate |
| P1D-09 | AI safety | Benign content tests pending | Untrusted instructions. Block model-driven tools | Discard context and revoke grants |
| P1D-10 | Independent review | Consolidated retest pending | Missing evidence. Hold phase closure | Return findings for correction |
