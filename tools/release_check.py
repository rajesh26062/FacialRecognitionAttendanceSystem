"""Verify the staged Git snapshot or an isolated source export without reading ignored data."""
import ast
from pathlib import Path
import re
import subprocess

from PIL import Image
from io import BytesIO


ROOT = Path(__file__).resolve().parents[1]
APP = frozenset(['.gitignore', '.env.example', 'requirements.txt', 'accounts.py', 'app_paths.py', 'camera.py', 'mac_camera.py', 'attendance.py', 'database.py', 'databaseTest.py', 'demo_setup.sql', 'face_recognition.py', 'local_mysql.py', 'login.py', 'main.py', 'prepare_protobuf.py', 'register.py', 'setup_demo.py', 'student.py', 'train.py', 'ui_helpers.py'])
QA = frozenset(['LICENSE', '.github/workflows/checks.yml', 'tests/__init__.py', 'tests/desktop_demo.py', 'tests/mac_window.py', 'tests/test_demo_safety.py', 'tests/test_flows.py', 'tests/test_release_check.py', 'tools/release_check.py', 'README.md', 'docs/validation.md', 'docs/manual-qa/test-cases.md', 'docs/manual-qa/execution-results.md', 'docs/manual-qa/defect-log.md', 'docs/manual-qa/regression-summary.md', 'docs/manual-qa/evidence/README.md', 'docs/screenshots/login.png', 'docs/screenshots/register.png', 'docs/screenshots/dashboard.png', 'docs/screenshots/student.png', 'docs/screenshots/attendance.png'])
GROUPS = {"app": APP, "qa": QA}
PRIVATE = (
    ".env", ".env.local", ".venv/bin/python", ".attendance-local/admin",
    ".attendance-local/mysql/mysql.ibd", ".attendance-local/protobuf37/test.dylib",
    "data_img/example.jpg", "dataset/example.jpg", "test.csv", "private.key",
    "test.log", "local.db", "local.sql", "sample.xml", "test.pem", "test.sql.gz",
)
SENSITIVE = re.compile(
    rb"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{24,}|"
    rb"github_pat_[A-Za-z0-9_]{30,}|(?:mysql|https?)://[^\s/:]+:[^\s/@]+@|"
    rb"(?im:^\s*(?:DB_PASSWORD|API_KEY|ACCESS_TOKEN|SECRET_KEY)\s*=\s*[^\s#])"
)
EMAIL = re.compile(rb"[\w.+-]+@([\w.-]+\.[a-zA-Z]{2,})")


def check_content(name, data):
    if name.endswith(".png"):
        with Image.open(BytesIO(data)) as image:
            exif = image.getexif()
            if (image.format != "PNG" or image.text or
                    set(exif) - {282, 283, 296, 34665} or
                    set(exif.get_ifd(34665)) - {40962, 40963}):
                raise ValueError("unreviewed image metadata")
        with Image.open(BytesIO(data)) as image:
            image.verify()
        return
    if name == "README.md":
        data = data.replace(b"Project email: rajeshtalks26" + b"@gmail.com", b"", 1)
    if SENSITIVE.search(data) or any(d.lower() != b"example.invalid" for d in EMAIL.findall(data)):
        raise ValueError("credential or contact pattern")
    if name.endswith(".py"):
        for node in ast.walk(ast.parse(data)):
            if isinstance(node, ast.Call) and ast.unparse(node.func).endswith(".connect"):
                for key in node.keywords:
                    if (key.arg in ("password", "passwd", "pwd") and
                            isinstance(key.value, ast.Constant) and key.value.value):
                        raise ValueError("literal database credential")
            if (isinstance(node, ast.Compare) and isinstance(node.left, ast.Call)
                    and "txtpwd" in ast.unparse(node.left).lower()
                    and any(isinstance(v, ast.Constant) and v.value for v in node.comparators)):
                raise ValueError("literal login credential")


def validate_paths(actual, expected):
    if actual != expected:
        raise SystemExit(f"Unexpected release set: {len(actual-expected)} extra, {len(expected-actual)} missing")


def index_entries(records):
    entries = {}
    for record in records.split(b"\0"):
        if not record:
            continue
        header, raw = record.split(b"\t", 1)
        mode, oid, stage = header.split()
        if mode != b"100644" or stage != b"0" or raw in entries:
            raise SystemExit("Unexpected file mode or unresolved index entry")
        entries[raw] = oid
    return {name.decode("utf-8"): oid.decode("ascii") for name, oid in entries.items()}


def check_index():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT)

    entries = index_entries(git("ls-files", "--stage", "-z"))
    # Reject unknown paths before reading any blobs, including historical artifacts.
    validate_paths(set(entries), APP | QA)
    for name, oid in entries.items():
        path = ROOT / name
        if path.resolve() != path or not path.is_file() or path.stat().st_nlink != 1:
            raise SystemExit("Unsafe or missing release file: " + name)
        data = git("cat-file", "blob", oid)
        if data != path.read_bytes():
            raise SystemExit("Unstaged or transformed release file: " + name)
        try:
            check_content(name, data)
        except Exception:
            raise SystemExit("Review required for " + name) from None
    print("Verified staged files:", len(entries))


def main():
    if (ROOT / ".git").exists():
        return check_index()
    found = set()
    for p in ROOT.rglob("*"):
        if p.is_symlink():
            raise SystemExit("Review blocked by a symbolic link")
        if p.is_dir():
            if p.name in {".git", ".venv", ".attendance-local", "__pycache__"}:
                raise SystemExit("Review a clean source folder without runtime or Git data")
            continue
        if not p.is_file() or p.stat().st_nlink != 1:
            raise SystemExit("Unexpected file type")
        found.add(p.relative_to(ROOT).as_posix())
    validate_paths(found, APP | QA)
    for name in sorted(found):
        try:
            check_content(name, (ROOT/name).read_bytes())
        except Exception:
            raise SystemExit("Review required for " + name) from None
    print("Allowlisted source and evidence files:", len(found))


if __name__ == "__main__":
    main()
