"""Shared MySQL configuration. Importing this module never opens a connection."""

import os

from dotenv import dotenv_values
import mysql.connector

from app_paths import RUNTIME


def database_config():
    local = dotenv_values(RUNTIME / ".env", interpolate=False)

    def setting(key):
        return os.environ.get(key, local.get(key) or "")

    required = ("DB_HOST", "DB_NAME", "DB_USER", "DB_PASSWORD")
    missing = [key for key in required if not setting(key).strip()]
    if missing:
        raise ValueError("Missing database settings: " + ", ".join(missing))

    port = setting("DB_PORT").strip() or "3306"
    if not port.isascii() or not port.isdigit() or len(port) > 5 or not 1 <= int(port) <= 65535:
        raise ValueError("DB_PORT must be an integer from 1 to 65535")

    return {
        "host": setting("DB_HOST").strip(),
        "database": setting("DB_NAME").strip(),
        "user": setting("DB_USER").strip(),
        "password": setting("DB_PASSWORD"),
        "port": int(port),
    }


def connect_db():
    return mysql.connector.connect(**database_config())
