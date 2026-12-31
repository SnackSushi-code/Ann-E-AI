# Independent nodes and synchronization

**P1E design candidate · P1-02 · contract revision 1**

No peer transport is enabled. Git synchronization distributes source code only. This proposed application protocol uses the boundaries in [architecture](ARCHITECTURE.md), [node identity](NODE_IDENTITY.md) and [API and data model](API_AND_DATA_MODEL.md).

## Identity and eligibility

Give each enrollment a stable opaque node ID, device identity, key epoch and local policy revision. Keep private keys node-local. Pairing requires independent owner confirmation and authenticated device proofs. Use an approved mutually authenticated, encrypted channel. A network address cannot prove identity. Reject unknown peers, stale credentials, incompatible mandatory features, failed time checks or uncertain revocation. A revoked node must re-enroll before receiving new data.

Classify before queuing and again before transfer, receipt, use and onward sharing. Apply the strictest intersection across original and derived sources. Both sending and receiving policy must allow the exact record, purpose and destination. The current offline privacy contract denies all actual peer delivery, including public data. The categories below describe future eligibility only.

| Category | Examples | Rule |
|---|---|---|
| Local only | Restricted material, keys, grants, session state, raw audit | Never leave the originating trust boundary through sync |
| Node-specific | Runtime settings, local model paths, queues, resource claims | Remain local. An authorized capability summary is a separate record |
| Synchronized | Approved project notes or eligible memory revisions | Explicit scope, consent, provenance and conflict checks on both sides |
| Replicated reference | Reviewed public catalog or filtered task projection | Origin writes, peer caches a versioned read-only view. No command replay |

Financial and internal records default to local handling. A sanitized derivative requires separately verified classification and approved use. Unknown categories, missing source inventory or a request to downgrade labels block transfer. Publication is always a separate decision.

## Proposed exchange

1. Start disconnected. Authenticate both ends and negotiate a compatible version, owner scope, directional stream, epoch, policy revision and last durable acknowledgement. No eligible records means no payload. Do not send hidden identifiers while negotiating.
2. Select authorized changes using a transactional outbox of eligible data revisions only. Scope the sequence to the filtered recipient and stream. Assign consecutive positive integers starting at one. A new peer, enrollment, policy scope or visibility change requires a fresh authenticated snapshot and epoch.
3. Each change carries version, origin, recipient, stream, epoch, sequence, immutable change ID, record ID, base revision, proposed revision, operation, classification, provenance references, policy revision and authenticated content binding. Operations are UPSERT or TOMBSTONE. A control command, grant, runnable job or external side effect is never a valid record operation.
4. Verify authenticated envelope and bounded size before interpreting data. Validate recipient, schema, version, scope, policy, freshness, provenance and integrity. Under a local transaction bind change identity to content, apply or quarantine the record, record the decision and advance the contiguous cursor only for accepted data. Acknowledge only after durable commit.
5. Allow retransmission after acknowledgement loss. Match both sequence and immutable change identity to the stored content binding. Exact duplicates return the prior receipt without a second mutation. Reused IDs with different content, or a different ID at the same position, block the stream. Retain deduplication evidence across restart. If proof is unavailable, require a fresh snapshot.
6. A gap, stale epoch or unknown cursor marks the affected view stale. Stop applying deltas and request an authorized snapshot with a watermark. Validate in staging, preserve unsent local edits, atomically replace only the eligible projection and resume above its watermark. A failed snapshot cannot displace the last valid projection.

## Conflict and deletion

Each task has one execution node. A peer may inspect a permitted projection. A transfer of execution responsibility requires an explicit authority handoff, fencing of the previous executor and reconciliation of pending effects. Until that protocol is approved, refuse transfer. Never run a peer task from an update event.

For an UPSERT require a matching base revision. Compare opaque revision identities and ancestry rather than wall-clock recency. An equal identity with different content is an integrity failure. Concurrent edits with a common base enter a restricted conflict queue. Preserve both versions within policy, freeze dependent use, notify the owner and hold the affected stream cursor. After authorized resolution create a new revision referring to both parents and reconcile against a new snapshot. Do not silently select a winner. Automatic merge rules remain undecided.

An authorized deletion or access revocation suppresses visibility immediately and takes precedence over stale edits. For an authenticated, in-order TOMBSTONE with verified deletion authority, apply SUPPRESS even when the base revision is stale. Atomically retain minimal conflict evidence for a divergent base and advance the cursor with the suppression. Suppression prevents reads and reuse while the discrepancy is reviewed. It does not authorize physical erasure or silently discard a concurrent edit. A failed commit keeps access blocked and withholds acknowledgement. Unverified, out-of-order or unauthorized messages cannot mutate a record. Keep the affected view unavailable until eligibility and continuity are confirmed. An independent revocation check must still run if a data stream is blocked. Retain minimal deletion evidence under approved retention rules. Reject resurrection from an old backup or lagging peer. Propagate eligible deletions and collect acknowledgements before any authorized compaction. If the peer is absent or deletion evidence is uncertain, block affected reuse. Never infer deletion from omission in a filtered snapshot.

## Offline and recovery

Continue independent local work within known current local authority. Block operations requiring remote confirmation. Do not silently reroute private work. On reconnect refresh revocation and policy before releasing queued data, reclassify it, discard invalid transfers and reconcile unresolved outcomes. A stopped node stays stopped. Recovery requires fresh owner verification. Restored records cannot restore sessions, approvals, tool invocations or task authority.

## Synthetic review cases

The examples model one authenticated data stream with an already checked recipient. Each row is independent. The current cursor is 4, the next position is 5, epoch is 2 and the local revision is R4. The retained change at position 4 is C4 with binding B4. The eligible flag includes authorization for the specific operation. Flags summarize independent checks. These are design examples only.

```json
[
  {"seq":5,"epoch":2,"id":"C5","binding":"B5","base":"R4","eligible":true,"op":"UPSERT","expect":"APPLY"},
  {"seq":4,"epoch":2,"id":"C4","binding":"B4","base":"R3","eligible":true,"op":"UPSERT","expect":"ACK_ONLY"},
  {"seq":4,"epoch":2,"id":"C4","binding":"Other","base":"R3","eligible":true,"op":"UPSERT","expect":"BLOCK"},
  {"seq":6,"epoch":2,"id":"C6","binding":"B6","base":"R4","eligible":true,"op":"UPSERT","expect":"RESYNC"},
  {"seq":5,"epoch":1,"id":"C5","binding":"B5","base":"R4","eligible":true,"op":"UPSERT","expect":"RESYNC"},
  {"seq":5,"epoch":2,"id":"C5","binding":"B5","base":"R2","eligible":true,"op":"UPSERT","expect":"CONFLICT"},
  {"seq":5,"epoch":2,"id":"C5","binding":"B5","base":"R4","eligible":false,"op":"UPSERT","expect":"BLOCK"},
  {"seq":5,"epoch":2,"id":"C5","binding":"B5","base":"R4","eligible":true,"op":"EXECUTE","expect":"BLOCK"},
  {"seq":5,"epoch":2,"id":"C5","binding":"B5","base":"R4","eligible":true,"op":"TOMBSTONE","expect":"SUPPRESS"},
  {"seq":5,"epoch":2,"id":"C5","binding":"B5","base":"R2","eligible":true,"op":"TOMBSTONE","expect":"SUPPRESS"},
  {"seq":5,"epoch":2,"id":"C5","binding":"B5","base":"R2","eligible":false,"op":"TOMBSTONE","expect":"BLOCK"}
]
```

Before enabling sync, drill partition, concurrent offline edit, delayed deletion, revoked peer, interrupted snapshot, crash between commit and acknowledgement, backup rollback and stale action replay on both nodes. Verify no duplicate writes or actions, no stale disclosure, continued local conversation and a visible reason for blocked work. Protocol, storage, retention and conflict choices remain subject to owner review.
