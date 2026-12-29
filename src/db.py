"""Shared helpers: read .env and connect to MySQL."""
from pathlib import Path

import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / ".env"


def read_env() -> dict[str, str]:
    """Return the KEY=value pairs in .env."""
    if not ENV_FILE.exists():
        raise SystemExit("No .env file. Run: python -m src.setup_mysql")
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines()
    pairs = (line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))
    return {key.strip(): value.strip() for key, value in pairs}


def connect(use_database: bool = True):
    """Open a connection. Set use_database=False before the database exists."""
    env = read_env()
    options = {
        "host": env["DB_HOST"],
        "port": int(env["DB_PORT"]),
        "user": env["DB_USER"],
        "password": env["DB_PASSWORD"],
        "allow_local_infile": True,
        "autocommit": True,
    }
    if use_database:
        options["database"] = env["DB_NAME"]
    return mysql.connector.connect(**options)


def split_statements(sql: str) -> list[str]:
    """Split a .sql file into statements. Comments must be on their own line."""
    code = "\n".join(line for line in sql.splitlines() if not line.lstrip().startswith("--"))
    return [part.strip() for part in code.split(";") if part.strip()]
