"""Foreground-only demo server for an existing Homebrew MySQL 8.4 install."""
import argparse
import contextlib
import os
from pathlib import Path
import secrets
import socket
import subprocess
import time

import mysql.connector

from app_paths import ROOT, RUNTIME, runtime_dir
from database import connect_db
import setup_demo

SERVER = Path("/opt/homebrew/opt/mysql@8.4/bin/mysqld")
DATA = RUNTIME / "mysql"
SOCKET = RUNTIME / "mysql.sock"
ADMIN = RUNTIME / "admin"
ENV = RUNTIME / ".env"
PORT = 3307
ACCOUNT = "'attendance_demo_app'@'127.0.0.1'"
SCHEMA = r"`attendance\_demo`.*"


def secret_file(path, text):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        f.write(text)


def server_args():
    return [str(SERVER), "--no-defaults", f"--basedir={SERVER.parent.parent}",
            f"--datadir={DATA}", f"--socket={SOCKET}", f"--tmpdir={RUNTIME}",
            f"--log-error={RUNTIME / 'mysql.log'}", f"--pid-file={RUNTIME / 'mysql.pid'}",
            "--secure-file-priv=NULL", "--skip-log-bin", "--mysqlx=OFF",
            "--skip-name-resolve", "--bind-address=127.0.0.1", f"--port={PORT}",
            "--local-infile=OFF", "--performance-schema=OFF"]


def server_env():
    env = {"HOME": str(RUNTIME), "TMPDIR": str(RUNTIME), "PATH": "/usr/bin:/bin"}
    libs = ROOT / ".attendance-local" / "protobuf37"
    if libs.is_dir() and not libs.is_symlink():
        env["DYLD_LIBRARY_PATH"] = f"{libs}:/opt/homebrew/opt/abseil/lib"
    return env


@contextlib.contextmanager
def running(bootstrap=False):
    runtime_dir()
    if not ADMIN.is_file() or not DATA.is_dir():
        raise SystemExit("Missing local demo. Initialize it first.")
    if any(p.is_symlink() for p in (ENV, ADMIN, DATA, SOCKET, RUNTIME/"mysql.log", RUNTIME/"mysql.pid")):
        raise SystemExit("Unsafe runtime path")
    if SOCKET.exists() or (RUNTIME/"mysql.pid").exists():
        raise SystemExit("Stop the existing demo first")
    args = server_args() + (["--skip-networking"] if bootstrap else [])
    process = subprocess.Popen(args, cwd=RUNTIME, env=server_env(), start_new_session=True)
    try:
        for _ in range(300):
            if process.poll() is not None:
                raise RuntimeError("Server exited. Check private mysql.log.")
            if SOCKET.exists():
                try:
                    admin = mysql.connector.connect(unix_socket=str(SOCKET), user="root",
                        password="" if bootstrap else ADMIN.read_text(), connection_timeout=2)
                    break
                except mysql.connector.Error as exc:
                    if exc.errno not in (2002, 2003):
                        raise
            time.sleep(.1)
        else:
            raise TimeoutError("Demo socket unavailable")
        with admin, admin.cursor() as cursor:
            cursor.execute("SELECT @@datadir, @@port, @@bind_address, VERSION()")
            directory, port, address, version = cursor.fetchone()
            if Path(directory) != DATA or (not bootstrap and (port, address) != (PORT, "127.0.0.1")):
                raise RuntimeError("Wrong server identity")
            print("Private socket verified:", version, "bootstrap" if bootstrap else address, port, flush=True)
            yield cursor
    finally:
        if process.poll() is None:
            process.terminate()
        process.wait(timeout=45)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("init", "start", "check"))
    action = parser.parse_args().action
    os.umask(0o077)
    runtime_dir()
    if any(k in os.environ for k in ("DB_HOST","DB_PORT","DB_USER","DB_PASSWORD","DB_NAME")):
        raise SystemExit("Unset DB overrides before running the isolated demo.")
    if any(p.is_symlink() for p in (ENV, ADMIN, DATA, SOCKET, RUNTIME/"mysql.log", RUNTIME/"mysql.pid")):
        raise SystemExit("Unsafe path")
    if SOCKET.exists() or (RUNTIME/"mysql.pid").exists():
        raise SystemExit("Existing server files. Refusing to start a second instance.")
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", PORT))
    if action == "init":
        if any(p.exists() for p in (ENV, ADMIN, DATA)):
            raise SystemExit("Refusing to overwrite existing configuration or data")
        subprocess.run(server_args() + ["--initialize-insecure"], cwd=RUNTIME,
                       env=server_env(), check=True)
        root_pw, app_pw = secrets.token_hex(32), secrets.token_hex(32)
        secret_file(ADMIN, root_pw)
        secret_file(ENV, f"DB_HOST=127.0.0.1\nDB_PORT={PORT}\nDB_NAME=attendance_demo\n"
                         f"DB_USER=attendance_demo_app\nDB_PASSWORD={app_pw}\n")
        with running(bootstrap=True) as cur:
            cur.execute("ALTER USER 'root'@'localhost' IDENTIFIED BY %s", (root_pw,))
            cur.execute(f"CREATE USER {ACCOUNT} IDENTIFIED BY %s", (app_pw,))
            cur.execute(f"GRANT CREATE, SELECT, INSERT, UPDATE, DELETE ON {SCHEMA} TO {ACCOUNT}")
    if not ADMIN.is_file() or not ENV.is_file() or not DATA.is_dir():
        raise SystemExit("Initialize the private demo first.")
    if setup_demo.demo_settings()["port"] != PORT:
        raise SystemExit("Unexpected demo port")
    with running() as cur:
        if action == "init":
            try:
                setup_demo.main()
            finally:
                cur.execute(f"REVOKE CREATE ON {SCHEMA} FROM {ACCOUNT}")
        with connect_db() as db, db.cursor() as reader:
            reader.execute("SELECT VERSION(), DATABASE(), CURRENT_USER(), @@datadir")
            version, schema, account, directory = reader.fetchone()
            if (schema, account, Path(directory)) != ("attendance_demo", "attendance_demo_app@127.0.0.1", DATA):
                raise RuntimeError("Unexpected demo target")
            print("TCP verified:", version, schema, account, flush=True)
            for table in setup_demo.EXPECTED:
                reader.execute(f"SELECT COUNT(*) FROM {table}")
                print(table, reader.fetchone()[0], flush=True)
            reader.execute("SHOW GRANTS")
            for (grant,) in reader.fetchall():
                if not grant.startswith(("GRANT USAGE ON *.*", f"GRANT SELECT, INSERT, UPDATE, DELETE ON {SCHEMA} ")):
                    raise RuntimeError("Unexpected application grants")
        print("Restricted grants verified.", flush=True)
        if action == "start":
            print("Ready. Ctrl+C to shut down.", flush=True)
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    try:
        main()
    except mysql.connector.Error as exc:
        raise SystemExit(f"MySQL operation failed (error {exc.errno})") from None
