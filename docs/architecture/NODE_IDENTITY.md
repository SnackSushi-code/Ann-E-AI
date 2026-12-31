# Local node identity proposal

Assign a stable random node ID at enrollment. Store device credentials separately in protected OS storage. A node ID identifies a record and grants no authority. Bind authenticated sessions to registered devices. Reject revoked, expired, unknown or mismatched credentials. A peer outage must leave local work available. Never resend a tool action on reconnect.

## Prototype schema

Use an empty disposable database. SQLite callers must use `anne.storage.connect` on every connection and `install_empty` once to initialize the schema and protections together. PostgreSQL uses the psql driver `backend/migrations/postgresql/install.psql` in a fresh, noninteractive session with `-X -v ON_ERROR_STOP=1`. Both paths require the shared SQL and engine guards in the same transaction. No startup migration runs. Earlier prototype databases require a separate upgrade plan. Version 1 alone cannot distinguish prototype revisions.

Each node can have at most one Ann-E and one CEO. The only permitted chain is Ann-E → CEO → manager → worker. The derived parent role enforces decreasing depth on every link. This is a reporting model and grants no permissions.

Audit triggers reject ordinary updates and deletes. SQLite also guards conflicting replacement inserts. PostgreSQL rejects truncation. Use a separate non-owner runtime identity without DDL or trigger control. Grant only required insert and scoped read access. Protect SQLite files from untrusted writers. These guards cannot prevent privileged tampering. Retention and recovery need owner-approved procedures before production.
