# Ann-E local node experiment

From the repository root, run these commands with uv 0.14.0. Skip virtual environment creation if you already have a project environment with Python 3.12.16.

```sh
cd backend
uv venv --python 3.12.16 .venv
```

### Windows PowerShell

```powershell
uv pip install --python .venv\Scripts\python.exe --link-mode=copy --require-hashes -r requirements.lock
uv pip check --python .venv\Scripts\python.exe
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m anne
```

### Ubuntu

```bash
uv pip install --python .venv/bin/python --require-hashes -r requirements.lock
uv pip check --python .venv/bin/python
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m anne
```

Open http://127.0.0.1:8000/health and expect `{"status":"ok"}`. Stop with Ctrl+C.
This endpoint checks process liveness only. No agent, database, model or peer is required.
Use the supplied launcher. Do not expose this unauthenticated experiment through a proxy.

The launcher reads process environment variables only. It does not load .env files.
ANN_E_HOST accepts 127.0.0.1 only. ANN_E_PORT defaults to 8000 (1–65535).
ANN_E_ENV accepts development or test. ANN_E_LOG_LEVEL accepts INFO, WARNING or ERROR.
Only those four ANN_E_ keys are allowed, case-insensitively. Unknown or duplicate names stop startup. Leave future model provider settings unset. No credentials are needed.

Use the connection helper described in [node identity](../docs/architecture/NODE_IDENTITY.md) for disposable schema experiments. Run the full Python suite from this directory. For PostgreSQL 16, use an empty disposable test database and the exact psql invocation in the Foundation workflow. The test creates a temporary non-login role in a rolled-back transaction and requires a test administrator. Never run it against a shared database.
