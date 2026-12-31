import asyncio
import json
import os
import sys
from contextlib import asynccontextmanager
from queue import Empty, Full, Queue
from threading import Event, Thread
from typing import Literal, TextIO
from uuid import uuid4

from fastapi import FastAPI, Response
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ANN_E_", hide_input_in_errors=True)
    env: Literal["development", "test"] = "development"
    host: Literal["127.0.0.1"] = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    log_level: Literal["INFO", "WARNING", "ERROR"] = "INFO"

    @model_validator(mode="before")
    @classmethod
    def check_environment(cls, values):
        allowed = {"ANN_E_" + field.upper() for field in cls.model_fields}
        seen = set()
        for key in os.environ:
            name = key.upper()
            if name.startswith("ANN_E_"):
                if name not in allowed or name in seen:
                    raise ValueError("Unknown or duplicate Ann-E environment setting")
                seen.add(name)
        return values


class _HealthWriter:
    """One best-effort writer per application, isolated from the request loop."""

    def __init__(self, sink: TextIO):
        self.sink = sink
        self.pending = Queue[str | None](maxsize=32)
        self.closing = Event()
        self.thread = Thread(target=self._run, name="health-diagnostic", daemon=True)

    def offer(self, token: str | None) -> None:
        try:
            self.pending.put_nowait(token)
        except Full:
            # Only diagnostics may be dropped. Never use this queue for audit.
            pass

    def _run(self) -> None:
        while True:
            try:
                token = self.pending.get(block=not self.closing.is_set())
            except Empty:
                return
            try:
                if token is None:
                    return
                event = {"version": 1, "event": "health.ok", "level": "INFO", "request_id": token}
                self.sink.write(json.dumps(event, separators=(",", ":")) + "\n")
                self.sink.flush()
            except Exception:
                # Do not echo sink errors, retry partial writes or stop the worker.
                continue
            finally:
                self.pending.task_done()

    async def close(self) -> None:
        self.closing.set()
        self.offer(None)
        await asyncio.to_thread(self.thread.join, 0.25)


def create_app(*, log_level: Literal["INFO", "WARNING", "ERROR"] = "INFO") -> FastAPI:
    writer = None

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        nonlocal writer
        if log_level == "INFO" and sys.stderr is not None and writer is None:
            candidate = _HealthWriter(sys.stderr)
            try:
                candidate.thread.start()
            except RuntimeError:
                pass
            else:
                writer = candidate
        try:
            yield
        finally:
            if writer is not None:
                await writer.close()
                if not writer.thread.is_alive():
                    writer = None

    app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None, lifespan=lifespan)

    @app.get("/health")
    async def health(response: Response):
        request_id = uuid4().hex
        response.headers["X-Request-ID"] = request_id
        if writer is not None and not writer.closing.is_set():
            writer.offer(request_id)
        return {"status": "ok"}

    return app
