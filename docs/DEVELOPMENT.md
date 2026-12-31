# Development Notes

## Project status

The foundation includes a [local backend](../backend/README.md) and an offline workforce demo. Use a separate checkout and virtual environment on each machine.

## Dependency changes

Run setup from the backend directory. Install from `requirements.lock` with hash checking. Edit `requirements.txt` when changing direct dependencies. To regenerate the lock intentionally, run the following command with uv 0.14.0 from that directory.

```sh
uv pip compile requirements.txt --python-version 3.12.16 --universal --generate-hashes --output-file requirements.lock
```

Review changed versions and hashes. Test a fresh installation on Windows and Ubuntu before accepting an update. Never copy virtual environments across machines.

The Foundation workflow tests the locked installation on both operating systems. A separate job applies the initial SQL migration to a disposable PostgreSQL 16 database. The local schema tests use SQLite. Neither check validates a production upgrade or restore.

## Workspace guidance

The active implementation workspace is maintained separately from this public repository. When synchronizing project work, avoid treating a cloud-synced folder as a live multi-machine database or as a substitute for an application-level synchronization protocol.

Do not run concurrent Git operations against the same working copy from multiple machines.

## Keep out of version control

Never commit:

- API keys, passwords, tokens, certificates, or private keys.
- Personal memories, private conversation exports, or personal records.
- Private planning documents or internal agent instructions.
- Local databases, runtime state, caches, model weights, or machine-specific configuration.
- Logs that may contain personal data, credentials, or internal paths.

Use `.env.example` for placeholder configuration names only. The launcher reads only ANN_E_ENV, ANN_E_HOST, ANN_E_PORT and ANN_E_LOG_LEVEL from the process environment. It does not load .env. Leave the example model provider, name and API key entries unset. Exporting reserved ANN_E_ names prevents startup. Use synthetic fixtures only.

## Change workflow

1. Make one focused change at a time.
2. Record assumptions and unresolved questions.
3. Add tests for behavior as implementation begins.
4. Run relevant checks locally before proposing a change.
5. Review the diff for secrets and private data before pushing.
6. Document what was tested and what remains unverified.

## Architecture and approval

Public documentation should describe only high-level, non-sensitive project direction. Proposed designs must not be described as implemented or owner-approved until the relevant decision or work package has been explicitly approved.

Do not begin application implementation solely from this starter repository. Follow the project's separately maintained approval and work-package process.

## Foundation checks

Keep the flat backend/anne package for the current launcher. Evaluate a src layout with packaging separately. Run these commands from backend. Ruff is a separate development tool and does not change the application lock.

```sh
uvx ruff@0.14.10 check anne tests
uvx ruff@0.14.10 format --check anne tests
```

The pinned GitHub action revisions correspond to checkout v6 and setup-python v5.6.0. Review any replacement commit before updating the workflow. The PostgreSQL container tracks version 16. Its role tests exercise an isolated fixture, not deployed permissions.

## Development governance

Apply the [decision register](decisions/DECISIONS.md) and [security register](security/SECURITY_SPEC.md). The owner controls scope, public disclosure, integration, deployment and spending. A question, review result, simulation or successful build cannot grant any of these permissions.

1. Record scope, approved work, parent revision, acceptance checks, data boundary, risks and rollback privately. Keep planning instructions and review archives outside this checkout.
2. Work on an isolated branch with synthetic data. Separate author, QA, security review and independent technical review. Treat proposed edits from models as untrusted. Do not let the author sign off on their own change.
3. Test a clean candidate on both systems. Include untracked additions in the reviewed diff. Record exact inputs, outcomes and remaining checks. Review the actual candidate independently after QA. Resolve disagreements and retest corrections. Re-review any changed candidate.
4. Obtain publication authority before committing or pushing. Allowlist reviewed paths. Check author and committer no-reply identities, full content, metadata and destination. Exclude machine details, private plans, credentials, logs and review artifacts.
5. Require successful branch checks on the reviewed commit before opening a draft. Verify pull request checks and unchanged base and head. Stop on drift. Obtain separate owner integration authority before merging. Verify the resulting main revision and CI. Sync clean copies by fast-forward and repeat tests.
6. Document failed checks and rollback. Preserve unrelated work. Use the verified private backup before publication or a reviewed revert after integration. Retest the restored baseline. Review production rollout, access and spend separately.

The [foundation evidence index](phases/phase-01-foundation.md) lists outstanding gates. New evidence supersedes a prior result only within its tested scope.
