"""Local demo teacher accounts. Legacy plaintext values are never accepted."""
from hashlib import pbkdf2_hmac
from hmac import compare_digest
from secrets import token_hex

from database import connect_db


def encode_secret(value):
    salt = token_hex(16)
    digest = pbkdf2_hmac("sha256", value.encode(), bytes.fromhex(salt), 600_000)
    return f"pbkdf2_sha256$600000${salt}${digest.hex()}"


def matches(value, record):
    try:
        algorithm, rounds, salt, digest = (record or "").split("$")
        if algorithm != "pbkdf2_sha256" or rounds != "600000":
            return False
        result = pbkdf2_hmac("sha256", value.encode(), bytes.fromhex(salt), int(rounds))
        return compare_digest(result, bytes.fromhex(digest))
    except ValueError:
        return False


def authenticate(email, password):
    with connect_db() as db, db.cursor() as cur:
        cur.execute("SELECT pwd FROM regteach WHERE email=%s", (email,))
        row = cur.fetchone()
        return bool(row and matches(password, row[0]))


def reset_password(email, question, answer, password):
    with connect_db() as db, db.cursor() as cur:
        cur.execute("SELECT s_ans FROM regteach WHERE email=%s AND ss_que=%s", (email, question))
        row = cur.fetchone()
        if not row or not matches(answer, row[0]):
            return False
        cur.execute("UPDATE regteach SET pwd=%s WHERE email=%s", (encode_secret(password), email))
        db.commit()
        return True
