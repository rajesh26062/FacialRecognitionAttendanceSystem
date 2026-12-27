"""Check the configured database without listing its contents."""

from database import connect_db


def main():
    conn = connect_db()
    try:
        conn.ping()
        print("Database connection successful.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
