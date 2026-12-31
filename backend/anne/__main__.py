import uvicorn
from pydantic import ValidationError

from .app import Settings, create_app


def main():
    try:
        settings = Settings()
    except ValidationError as error:
        fields = {
            ".".join(map(str, item["loc"])) or "check ANN_E_ variable names"
            for item in error.errors(include_input=False)
        }
        raise SystemExit(f"Invalid Ann-E settings ({', '.join(sorted(fields))})") from None
    uvicorn.run(
        create_app(log_level=settings.log_level),
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
        access_log=False,
    )


if __name__ == "__main__":
    main()
