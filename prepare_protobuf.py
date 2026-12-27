"""Optional local workaround for the MySQL 8.4.13.1_1 bottle on macOS 27 arm64."""
import hashlib
import io
import os
from pathlib import Path
import platform
import subprocess
import tarfile

from app_paths import ROOT, RUNTIME

# Homebrew/homebrew-core Formula/p/protobuf.rb at 18c42e5f90a0 (arm64_golden_gate).
DIGEST = "f14884903d2bc45c9ed4597dd440450ed6a64cf5364d02125bb722522427cbad"
URL = "https://ghcr.io/v2/homebrew/core/protobuf/blobs/sha256:" + DIGEST
NAMES = ("libprotobuf-lite", "libprotobuf", "libutf8_validity")


def verified_libraries(payload):
    if hashlib.sha256(payload).hexdigest() != DIGEST:
        raise ValueError("Unexpected Homebrew bottle digest")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
        for name in NAMES:
            filename = name + ".37.0.0.dylib"
            entry = archive.getmember("protobuf/37.0/lib/" + filename)
            if not entry.isfile():
                raise ValueError("Expected a regular library file")
            files[filename] = archive.extractfile(entry).read()
    return files


def main():
    if platform.machine() != "arm64" or platform.mac_ver()[0].split(".")[0] != "27":
        raise SystemExit("Only supported on Apple Silicon macOS 27")
    if ROOT != Path.cwd() or RUNTIME != ROOT / ".attendance-local" or RUNTIME.is_symlink():
        raise SystemExit("Unsafe project runtime path")
    target = RUNTIME / "protobuf37"
    if target.exists() or target.is_symlink():
        raise SystemExit("Refusing to overwrite the local library directory")
    # QQ== is the registry's public anonymous access marker, not a user token.
    payload = subprocess.check_output([
        "/usr/bin/curl", "-q", "-fsSL", "--proto", "=https", "--max-time", "90",
        "--max-filesize", "5000000", "-H", "Authorization: Bearer QQ==", URL,
    ])
    files = verified_libraries(payload)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        os.mkdir(".attendance-local", 0o700)
    except FileExistsError:
        pass
    parent = os.open(".attendance-local", flags)
    try:
        info = os.fstat(parent)
        if info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise PermissionError("Unsafe runtime directory permissions")
        os.mkdir("protobuf37", 0o700, dir_fd=parent)
        dest = os.open("protobuf37", flags, dir_fd=parent)
        try:
            for filename, data in files.items():
                fd = os.open(filename, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=dest)
                with os.fdopen(fd, "wb") as output:
                    output.write(data)
        finally:
            os.close(dest)
    finally:
        os.close(parent)
    print("Verified Protobuf 37.0 libraries saved in the private runtime directory.")


if __name__ == "__main__":
    main()
