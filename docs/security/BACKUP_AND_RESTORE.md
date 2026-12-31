# P1D-08 • Disposable restore drill

Recovery engineering owns this T06 exercise. It supplements SECURITY_SPEC.md.
Only a synthetic count may be restored. Use a disposable directory and dummy
objects. Never supply real credentials, databases, user files or host backups.

## Image and authority

The fixture owner may take a snapshot while running. The 40-byte format is
two ASCII version bytes v1, a two-byte sequence, a four-byte count (unsigned
big endian), and HMAC-SHA256 over the snapshot domain label and first eight
bytes. This is integrity checking only. The count is readable. No permissions,
tickets, owner material, keys, prompts, grants, sessions, audit records or
runnable queue entries are serialized.

Only the latest issued image held by the same controller is eligible. Stop
first. Require the owner reference, exact bytes, size, version, match against
the retained image and valid authentication tag. Record the restore before
installing the count and consuming the image under the same lock. A rejected
restore cannot change the count or consume the eligible image. A failed audit
or integrity service locks the controller. A successful restore stays stopped.
Owner resume and a fresh ticket are separate steps. An earlier count may
replace a later count intentionally. Audit history never rolls back.

## Rehearsal

1. In backend run python -B -m unittest discover -s tests -v on both nodes.
   test_disposable_file_round_trip writes a synthetic image to temporary storage.
2. Interrupt work and restart the simulated worker. Reject a truncated file,
   retain current data and deny stale tickets. Take a fresh image, advance the
   count, stop via restart, restore from disk and compare the count. Confirm
   that all former tickets remain unusable after owner resume.
3. Exercise corruption at each byte, modified stored copy, foreign controller,
   missing owner, stale or replayed image, concurrent restore and audit failure.
   Confirm temporary cleanup. Record failures privately. Do not retry by
   discarding evidence or relaxing verification.

## Failure handling and rollback

On failure keep the node stopped, isolate suspect copies and retain protected
evidence. Require independent integrity review and owner authorization before
resuming. The synthetic controller retains the reference image and key in
memory. Loss of either prevents recovery. A new process rejects old images.
This is a file round trip within a test process, not disaster recovery.

Live restore stays blocked pending encrypted backups, separate custody,
durable freshness and revocation records, authorization reconciliation,
independent restore on a clean host and owner decisions on retention, backup
frequency, recovery time and permissible data loss. P1D-M01 and P1D-0506-M01
remain open. There is no change to operational authorization or egress.

For development rollback, discard the temporary test copy. On the development
branch preserve edits and remove only verified candidate additions if approved.
After integration use a reviewed revert. No schema, dependency or data migration.
