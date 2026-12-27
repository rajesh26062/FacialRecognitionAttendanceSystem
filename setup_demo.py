"""Create a fresh schema on a dedicated loopback MySQL instance.

Configure a new local demo account with CREATE and DML grants limited to
attendance_demo, using a non-default port and an isolated .env. Never use
an existing application account. A repeated run stops at CREATE DATABASE.
"""

import mysql.connector

from app_paths import ROOT
from database import connect_db, database_config

DEMO_NAME = "attendance_demo"
EXPECTED = {"regteach": 1, "student": 2, "stdattendance": 2}


def demo_settings():
    settings = database_config()
    if (settings["host"] != "127.0.0.1" or settings["port"] == 3306
            or settings["database"] != DEMO_NAME or settings["user"] != "attendance_demo_app"):
        raise ValueError("Use 127.0.0.1, a dedicated non-default port, "
                         "attendance_demo and attendance_demo_app only.")
    return settings


def main():
    settings = demo_settings()
    settings.pop("database")
    sql = (ROOT / "demo_setup.sql").read_text(encoding="utf-8")
    with mysql.connector.connect(**settings) as conn:
        with conn.cursor() as cursor:
            # A name collision must fail before selecting any schema.
            cursor.execute("CREATE DATABASE attendance_demo CHARACTER SET utf8mb4")
            cursor.execute("USE attendance_demo")
            for statement in sql.split(";"):
                if statement.strip():
                    cursor.execute(statement)
        conn.commit()

    # Reconnect using the same path as the GUI.
    with connect_db() as conn:
        conn.ping()
        with conn.cursor() as cursor:
            cursor.execute("SELECT DATABASE()")
            if cursor.fetchone()[0] != DEMO_NAME:
                raise RuntimeError("Unexpected schema")
            for table, count in EXPECTED.items():
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                if cursor.fetchone()[0] != count:
                    raise RuntimeError(f"Unexpected demo count in {table}")
    print("Demo connection and synthetic record counts verified.")


if __name__ == "__main__":
    main()
