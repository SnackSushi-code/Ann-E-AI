# Phase 1 foundation evidence index

**P1F candidate based on PR #7 at 3bd756a938b5. Phase acceptance pending.** The previous checkpoint passed the Windows, Ubuntu and PostgreSQL [Foundation run](https://github.com/SnackSushi-code/Ann-E-AI/actions/runs/53041021435). Its two local suites each passed 136 tests. These results describe that revision only. The architecture includes a required live 3D workforce. Current display evidence is synthetic.

Use PASSED, FAILED, BLOCKED, NOT TESTED or INCONCLUSIVE for each scoped check. Keep per-run evidence privately alongside the precise revision or candidate hashes. Do not treat a partial demonstration as whole-package approval.

| Requirement | Evidence and scope | Remaining verification | Responsible role |
|---|---|---|---|
| P1-01 | [Governance](../DEVELOPMENT.md) and [decisions](../decisions/DECISIONS.md) | Reconcile private guidance, charter, ratification and owner dispositions | Owner |
| P1-02 | [Architecture](../architecture/ARCHITECTURE.md), [data contracts](../architecture/API_AND_DATA_MODEL.md) and [sync](../architecture/NODE_SYNC_SPEC.md) reviewed in PR #7 | Recheck examples and boundaries after changes. Live behavior NOT TESTED | Architecture |
| P1-03 | [Threat model](../security/THREAT_MODEL.md), [control register](../security/SECURITY_SPEC.md) and [historical labs](PHASE_1D_REVIEW.md) | Eleven open findings. Dependent operational capabilities BLOCKED | Security |
| P1-04 | Local backend, schema fixtures and [workforce experiment](../architecture/WORKFORCE_3D_SPEC.md) | P1G records independent GPU, desktop, cache, authentication, browser, queue, sync, database, backend and 3D proofs or explicit owner timing decisions | Engineering |
| P1-05 | [Foundation workflow](../../.github/workflows/foundation.yml), dependency lock and flat package rationale | Run hosted workflow on exact candidate after authorization. No inference from prior CI | QA |
| P1-06 | [Settings and launcher](../../backend/README.md), test_node and dummy secret tests | Verify environment parity. Protected operational secrets BLOCKED | Platform |
| P1-07 | [Fresh schema](../../backend/migrations/001_foundation.sql), health and [diagnostics](../security/LOGGING.md) | Check diagnostic failure, correlation, schema and hosted PostgreSQL. Live workforce state, task persistence and protected audit remain unproven | Backend |
| P1-08 | This index and private evidence record | P1H reconciles decisions, independent technical and security reviews, retests, deferred work and explicit owner disposition | Owner |

## P1F candidate checks

From backend, use Python 3.12.16 in the verified environment. Substitute its executable for PYTHON. Use the exact reviewed snapshot. Keep paths, raw output, review reports and owner decisions outside the public repository.

```sh
uv --offline pip check --python PYTHON
PYTHON -B -m unittest discover -s tests -v -b
uvx --offline ruff@0.14.10 check anne tests
uvx --offline ruff@0.14.10 format --check anne tests
```

Expect 149 passing cases without skips, including 13 diagnostic tests. The private kit also checks the registers, requirements, links and architecture examples. Its two node reports establish only the checks they record. P1F-01 covers decisions, P1F-02 the risk register, P1F-03 health diagnostics, P1F-04 change governance and P1F-05 this evidence index. No dependency, schema, workflow, browser or deployment change is required.

For each outstanding proof record the question, alternatives, approved environment, versions, synthetic workload, measurement method, limits, raw evidence location, result, failure cases, cleanup and owner decision. Inventory alone is insufficient. Record missing evidence explicitly. Do not start a live workload on the strength of this document.

Before acceptance identify the exact revision, review the combined diff, rerun both node suites and CI, resolve or document owner decisions on remaining risks and check rollback. A phase decision cannot enable blocked capabilities. No production release follows from this index.
