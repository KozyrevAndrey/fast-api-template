import subprocess
from pathlib import Path

from fastapi import FastAPI

from src.core import settings


def run_migrations() -> None:
    alembic_ini = Path(__file__).parent.parent.parent / "alembic.ini"

    if not alembic_ini.exists():
        raise FileNotFoundError(f"Alembic config not found at {alembic_ini}")

    subprocess.run(
        ["alembic", "--config", str(alembic_ini), "upgrade", "head"],
        check=True,
        capture_output=True,
        text=True,
        cwd=str(alembic_ini.parent),
    )


def setup_migrations(app: FastAPI) -> None:
    if settings.AUTO_APPLY_MIGRATIONS:

        @app.on_event("startup")
        def apply_migrations():
            run_migrations()
