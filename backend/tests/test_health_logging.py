import asyncio
import io
import json
import unittest
from contextlib import asynccontextmanager, redirect_stderr, redirect_stdout
from threading import Event, get_ident
from unittest.mock import patch

import httpx

from anne.__main__ import main
from anne.app import create_app


@asynccontextmanager
async def client_for(app):
    transport = httpx.ASGITransport(app=app)
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as client:
            yield client


class HealthLoggingTests(unittest.IsolatedAsyncioTestCase):
    async def request(self, level="INFO", path="/health", method="GET"):
        async with client_for(create_app(log_level=level)) as client:
            return await client.request(
                method,
                path,
                headers={
                    "X-Request-ID": "synthetic-untrusted-id",
                    "Authorization": "Bearer synthetic-value",
                    "Cookie": "sample=synthetic-cookie",
                },
                content=b"synthetic-body",
            )

    async def test_strict_record_and_correlation(self):
        with redirect_stderr(io.StringIO()) as stream:
            response = await self.request(path="/health?sample=synthetic-query%0Aextra")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        token = response.headers["x-request-id"]
        self.assertRegex(token, r"^[0-9a-f]{32}$")
        self.assertEqual(len(stream.getvalue().splitlines()), 1)
        self.assertEqual(
            json.loads(stream.getvalue()),
            {"version": 1, "event": "health.ok", "level": "INFO", "request_id": token},
        )

    async def test_parallel_correlation(self):
        with redirect_stderr(io.StringIO()) as stream:
            async with client_for(create_app()) as client:
                replies = await asyncio.gather(*(client.get("/health") for _ in range(8)))
        tokens = [reply.headers["x-request-id"] for reply in replies]
        self.assertEqual(len(set(tokens)), 8)
        events = [json.loads(row)["request_id"] for row in stream.getvalue().splitlines()]
        self.assertCountEqual(tokens, events)

    async def test_quiet_levels(self):
        for level in ("WARNING", "ERROR"):
            with redirect_stderr(io.StringIO()) as stream:
                response = await self.request(level=level)
            self.assertEqual(stream.getvalue(), "")
            self.assertIn("x-request-id", response.headers)

    async def test_no_success_event_for_rejected_routes(self):
        with redirect_stderr(io.StringIO()) as stream:
            self.assertEqual((await self.request(method="POST")).status_code, 405)
            self.assertEqual((await self.request(path="/missing")).status_code, 404)
        self.assertEqual(stream.getvalue(), "")

    async def test_sink_failure_preserves_liveness(self):
        with redirect_stderr(io.StringIO()) as stream:
            with patch.object(stream, "write", side_effect=OSError("synthetic-sink-detail")) as write:
                response = await self.request()
        write.assert_called()
        self.assertEqual(stream.getvalue(), "")
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertNotIn("synthetic-sink-detail", str(response.headers))

    async def test_flush_failure_preserves_liveness(self):
        with redirect_stderr(io.StringIO()) as stream:
            with patch.object(stream, "flush", side_effect=OSError("synthetic-flush-detail")) as flush:
                response = await self.request()
        flush.assert_called_once()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})
        self.assertNotIn("synthetic-flush-detail", stream.getvalue() + str(response.headers))
        self.assertEqual(json.loads(stream.getvalue())["request_id"], response.headers["x-request-id"])

    async def test_writer_continues_after_error(self):
        with redirect_stderr(io.StringIO()) as stream:
            with patch.object(stream, "flush", side_effect=[OSError("synthetic"), None]) as flush:
                async with client_for(create_app()) as client:
                    first = await client.get("/health")
                    second = await client.get("/health")
        self.assertEqual(flush.call_count, 2)
        ids = [json.loads(line)["request_id"] for line in stream.getvalue().splitlines()]
        self.assertEqual(ids, [r.headers["x-request-id"] for r in (first, second)])

    async def test_start_failure_keeps_health_available(self):
        with patch("anne.app.Thread.start", side_effect=RuntimeError("synthetic-start")):
            response = await self.request()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    async def test_stalled_write(self):
        await self.exercise_stall("write")

    async def test_stalled_flush(self):
        await self.exercise_stall("flush")

    async def exercise_stall(self, method):
        entered = Event()
        release = Event()
        timed_out = Event()
        loop_thread = get_ident()
        callers = set()
        stream = io.StringIO()
        original = getattr(stream, method)

        def stall(*args):
            callers.add(get_ident())
            entered.set()
            if not release.wait(5):
                timed_out.set()
            return original(*args)

        with redirect_stderr(stream), patch.object(stream, method, side_effect=stall):
            async with client_for(create_app()) as client:
                try:
                    first = await client.get("/health")
                    self.assertTrue(await asyncio.to_thread(entered.wait, 2))
                    replies = await asyncio.gather(*(client.get("/health") for _ in range(40)))
                    self.assertTrue(all(r.status_code == 200 for r in replies))
                    self.assertFalse(timed_out.is_set())
                    self.assertNotIn(loop_thread, callers)
                    self.assertEqual(len(callers), 1)
                finally:
                    release.set()
        ids = [json.loads(line)["request_id"] for line in stream.getvalue().splitlines()]
        self.assertEqual(ids[0], first.headers["x-request-id"])
        self.assertEqual(len(ids), 33)
        self.assertEqual(len(set(ids)), 33)
        self.assertTrue(set(ids[1:]) <= {r.headers["x-request-id"] for r in replies})

    async def test_shutdown_does_not_wait_for_blocked_output(self):
        entered = Event()
        release = Event()
        finished = Event()
        timed_out = Event()

        def stall():
            entered.set()
            if not release.wait(5):
                timed_out.set()
            finished.set()

        with redirect_stderr(io.StringIO()) as stream, patch.object(stream, "flush", side_effect=stall):
            try:
                async with client_for(create_app()) as client:
                    response = await client.get("/health")
                    self.assertTrue(await asyncio.to_thread(entered.wait, 2))
                self.assertEqual(response.status_code, 200)
                self.assertFalse(finished.is_set())
                self.assertFalse(timed_out.is_set())
            finally:
                release.set()
                await asyncio.to_thread(finished.wait, 2)

    async def test_absent_stderr_does_not_redirect(self):
        with redirect_stdout(io.StringIO()) as output, redirect_stderr(None):
            response = await self.request()
        self.assertEqual(output.getvalue(), "")
        self.assertEqual(response.status_code, 200)

    @patch.dict("os.environ", {"ANN_E_LOG_LEVEL": "WARNING"}, clear=True)
    @patch("anne.__main__.uvicorn.run")
    @patch("anne.__main__.create_app")
    def test_launcher_respects_level(self, create, run):
        main()
        create.assert_called_once_with(log_level="WARNING")
        self.assertFalse(run.call_args.kwargs["access_log"])
