import os
from typing import Literal

from fastapi import FastAPI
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


def create_app() -> FastAPI:
    app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    return app
