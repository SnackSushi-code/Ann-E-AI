# Health diagnostics and protected audit

## Implemented diagnostic

The local GET /health handler generates a fresh UUID4 as 32 lowercase hexadecimal characters. X-Request-ID carries it back to the caller. The body remains unchanged. At INFO the handler offers only the generated ID to a bounded queue. A background writer attempts one compact JSON line on standard error. Response delivery is independent of the write. The event means the handler reached its success path. It cannot prove delivery or database, model or authorization readiness.

```json
{"version":1,"event":"health.ok","level":"INFO","request_id":"0123456789ab4def8123456789abcdef"}
```

The record contains only these four fields. Exclude client IDs, headers, cookies, network details, query strings, body, paths, environment values, input, prompts, credentials and exception text by construction. There is no free-form message. A request ID conveys no authority. Do not use it for identity or durable correlation across systems.

WARNING and ERROR suppress the INFO record. They retain the response ID. Missing routes and rejected methods never emit health.ok. The supplied launcher disables access logs. This narrow contract does not sanitize third-party or host diagnostics. Standard error can contain other lines. Treat captures as private and avoid forwarding or retaining them. No new log file, exporter, telemetry service or retention schedule is configured.

## Backpressure and failure behavior

The supplied launcher starts the ASGI lifespan. Each INFO application starts one daemon writer with the standard error stream available at startup. Without a lifespan, with no stream, at a quieter level or on thread start failure, liveness remains available without diagnostics. There is no fallback to standard output. Only the writer serializes the fixed schema, writes and flushes. The async route never waits for output or queue space.

At most 32 IDs wait behind one active diagnostic. This is a development limit, not a measured production budget. On saturation drop the newest diagnostic. No retries, extra threads, unbounded futures or spill files. A serialization, write or flush error may lose a line or leave partial output. The writer proceeds to the next record without exposing exception text. Loss is silent. Never infer inactivity from absent diagnostics.

On shutdown stop accepting records, signal the writer and allow a 250 ms join off the event loop. Pending events may be lost. A hung sink may retain a daemon thread and stream until the operating system unblocks it. This does not bound process termination or other users of the same stream. Before operational use test host shutdown, collector stalls and resource limits, define loss monitoring and isolate other host logs.

The 13 [logging tests](../../backend/tests/test_health_logging.py) include separate write and flush errors, worker recovery, unavailable output, startup failure, shutdown and controlled stalls. In each pressure test hold the first operation, complete 40 more requests and release the sink. Check that only 32 additional records were retained and that output ran off the request thread. Synthetic stalls do not establish a real-time latency guarantee.

## Protected decisions

Keep diagnostics separate from the [audit and stop contract](AUDIT_AND_STOP.md). Before a consequential action require authenticated, minimal, durable decision evidence. If recording fails, block dispatch and report the gap through an independent approved channel. Emergency stop still takes precedence. Reconcile unresolved outcomes before any retry. Never use diagnostic success as an execution receipt.

Before storing or exporting anything, the owner must approve purpose, classification, reader and writer scope, rotation, retention, deletion and recovery. Require independently protected integrity and verified redaction at each destination. These controls remain open in the [security register](SECURITY_SPEC.md).

## Local check

From backend run the project interpreter with -B -m unittest discover -s tests -p test_health_logging.py -v. The tests call the real ASGI route in process with synthetic inputs. They do not open a port. To roll back, restore the reviewed app and launcher together and remove the associated test only as part of an authorized reversal. No schema migration is involved.
