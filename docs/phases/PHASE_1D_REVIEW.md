# Phase 1D • Review candidate for P1-08

This evidence update supplements the original control register in
[SECURITY_SPEC.md](../security/SECURITY_SPEC.md). Its pending entries describe
the earlier baseline. This table records later lab coverage. No row authorizes
a live capability. Branch CI, independent review of this candidate, integration,
deployment and owner phase acceptance require separate evidence.

## Provenance and reproduction

The starting point is main c88a1604eec3. Public merge checkpoints for PRs
1 through 5 are 3a27343f6788, de42f4310a2e, 2f823bdd5448, 924a4d161ef9 and
c88a1604eec3. The suite grew from 20 to 33, 58, 79 and 110 tests. This
candidate adds 21 content tests and five cross-checks for a total of 136.
The five cross-checks also exercise earlier packages. Count each test once.

On each node, use Python 3.12.16 in the existing isolated backend environment.
Run the following from a disposable backend snapshot using that interpreter.
Keep reports outside the repository. Record missing checks as BLOCKED or
NOT TESTED. An unsuccessful assertion is FAILED. Ambiguous evidence is
INCONCLUSIVE. A pass requires the expected coverage with no skips.

```text
uv --offline pip check --python <environment-python>
<environment-python> -B -m unittest discover -s tests -v
uvx --offline ruff@0.14.10 check anne tests
uvx --offline ruff@0.14.10 format --check anne tests
```

## Control evidence

| Work | Owner and threats | Evidence and limits | Recovery |
|---|---|---|---|
| 01 | Architecture, T01–T13 | Review THREAT_MODEL.md against current routes and boundaries. test_node and test_phase1d cover health and configuration only. | Disable unreviewed interfaces and update the model. |
| 02 | Privacy, T02–03 and T09 | test_privacy and test_content_lab cover labels, mixed batches and blocked destinations. Independent source discovery is pending. | Quarantine locally and suspend delivery. |
| 03 | Identity, T01 and T11 | test_authority covers device, owner, expiry and recovery using synthetic credentials. | Revoke and reauthenticate. |
| 04 | Authorization, T04–05 | test_authority and test_content_lab cover delegation, altered requests, fresh approval and replay in one process. | Cancel tasks and invalidate grants. |
| 05 | Secrets, T07 | test_secret_lab and test_lab_regressions check synthetic rotation, revocation and fixed log codes. | Suspend use, revoke and rotate. |
| 06 | Runtime, T08 | test_runtime_lab and test_lab_regressions exercise synthetic budgets and strict types. | Stop jobs and reconcile effects. |
| 07 | Operations, T06 and T08 | test_recovery_lab, test_schema and test_phase1d cover event integrity, interruption and restart within stated boundaries. | Stay stopped and preserve evidence. |
| 08 | Recovery, T05–06 and T11 | test_recovery_lab restores a count from a disposable file. It cannot restore a lost controller. | Isolate copies and verify freshness before recovery. |
| 09 | Intake, T02–04 and T09 | test_content_lab and test_phase1d cover inert data and selected call sites. No model is connected. | Discard input and block adapters. |
| 10 | Release, T07 and T10–13 | Compare all files, test identities, node reports, independent review and hosted jobs. Hash agreement cannot attest a runner. | Hold publication on differences and retest original failures. |

## Open risks and decisions

- P1D-M01 remains open. Require trusted source discovery, classification and
  real destination controls before external data handling.
- P1D-0506-M01 remains open. Require protected key storage and enforceable
  OS isolation before live credentials or workers. P1D-0506-L01 and L02 retain
  caller verification and clock assumptions. L03 has rotation and type tests.
- P1D-0708-M01 remains open. Require independent stop, durable audit anchors,
  separate key custody, encrypted backups and clean-host recovery drills.
- Live model behavior, endpoint authorization, provider fallback and
  cross-node under-failure behavior remain untested. No new provider, policy
  value, budget, retention schedule, recovery target or risk acceptance is set.

## Handoff and rollback

Keep the review open. Capture the two node reports and independent findings,
triage by severity, fix or document explicit owner acceptance of critical or
high issues, and retest. After publication approval, verify the exact hosted
commit, workflow, Windows and Ubuntu jobs and disposable PostgreSQL checks.
The local suite does not run the PostgreSQL service. Never substitute a prior
run for this candidate. Reconcile evidence after any change.

Before Phase 1 closure review all P1-01 through P1-08 deliverables separately,
including governance, architecture and sync documentation, hardware and
technology proof plans, the required 3D workforce contract and owner decisions.
The current workforce demo remains simulated. No Phase 2 activation follows
from a passing test suite.

Discard temporary copies after testing. Before publication retain unrelated
edits and remove only verified candidate files if authorized. After integration
revert through reviewed history and rerun the prior baseline. No configuration,
schema, dependency, workflow, browser demo or service change is included.
