"""Start a private MySQL server for this project.

    python -m src.setup_mysql          create it if needed, then start it
    python -m src.setup_mysql stop     stop it

It uses the MySQL 8 programs already installed, but keeps its own data in
.local/mysql and listens on 127.0.0.1:3307, so the MySQL80 service on port 3306
is not touched. A random password is written to .env.
"""
import os
import secrets
import subprocess
import sys
import time

import mysql.connector

from src.db import ENV_FILE, ROOT, connect

MYSQLD = os.environ.get("MYSQLD", r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe")
DATA_DIR = ROOT / ".local" / "mysql"
LOG_FILE = ROOT / ".local" / "mysql.log"
PORT = 3307


def start_server() -> None:
    subprocess.Popen(
        [
            MYSQLD,
            "--no-defaults",
            f"--datadir={DATA_DIR}",
            f"--port={PORT}",
            "--bind-address=127.0.0.1",
            "--mysqlx=0",
            "--local-infile=1",
            "--skip-log-bin",
            "--innodb-buffer-pool-size=512M",
            # Keep the large intermediate tables of the window queries in memory.
            "--tmp-table-size=256M",
            "--sort-buffer-size=16M",
            f"--log-error={LOG_FILE}",
        ],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )


def wait_until_ready(open_connection, seconds: int = 40):
    for _ in range(seconds * 2):
        try:
            return open_connection()
        except mysql.connector.Error:
            time.sleep(0.5)
    raise SystemExit(f"MySQL did not start. See {LOG_FILE}")


def create_server() -> None:
    """Create an empty data folder, then replace the blank root password."""
    DATA_DIR.parent.mkdir(exist_ok=True)
    subprocess.run(
        [MYSQLD, "--no-defaults", "--initialize-insecure", f"--datadir={DATA_DIR}", f"--log-error={LOG_FILE}"],
        check=True,
    )
    start_server()
    connection = wait_until_ready(
        lambda: mysql.connector.connect(host="127.0.0.1", port=PORT, user="root", password="")
    )
    password = secrets.token_urlsafe(24)
    connection.cursor().execute(f"ALTER USER 'root'@'localhost' IDENTIFIED BY '{password}'")
    connection.close()
    ENV_FILE.write_text(
        f"DB_HOST=127.0.0.1\nDB_PORT={PORT}\nDB_USER=root\nDB_PASSWORD={password}\nDB_NAME=stokpintar\n",
        encoding="utf-8",
    )


def main() -> None:
    if sys.argv[1:] == ["stop"]:
        connection = connect(use_database=False)
        connection.cursor().execute("SHUTDOWN")
        print("MySQL stopped.")
        return
    if not DATA_DIR.exists():
        if ENV_FILE.exists():
            raise SystemExit(".env already exists. Move it away first, or use the server it describes.")
        create_server()
    else:
        try:
            connect(use_database=False).close()
        except mysql.connector.Error:
            start_server()
            wait_until_ready(lambda: connect(use_database=False)).close()
    print(f"MySQL is ready on 127.0.0.1:{PORT}.")


if __name__ == "__main__":
    main()
