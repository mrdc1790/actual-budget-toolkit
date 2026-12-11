"""Stream a consistent cold snapshot into an age-encrypted, dated recovery point."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile
from uuid import uuid4


def sha256(file):
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_closed():
    output = subprocess.check_output(["tasklist.exe", "/FO", "CSV", "/NH"], text=True)
    if re.search(r'^"actual(?: budget)?\.exe"', output, re.M | re.I):
        raise RuntimeError("Close Actual Desktop before backing up")


def inventory(sources):
    result = {}
    for label, root in sources.items():
        entries = [root] if root.is_file() else sorted(root.rglob("*"))
        if not entries or root.is_symlink() or root.is_junction():
            raise ValueError(f"Empty or linked source: {label}")
        for file in entries:
            if file.is_symlink() or file.is_junction():
                raise ValueError(f"Linked entry in source: {label}")
            if file.is_file():
                parts = file.relative_to(root).parts
                if any(part in {".git", ".dekko", "node_modules", "__pycache__"} for part in parts):
                    continue
                name = label if file == root else f"{label}/{file.relative_to(root).as_posix()}"
                result[name] = (file, sha256(file))
    return result


def backup(config):
    destination = Path(config["destination"]).resolve(strict=True)
    sources = {}
    for name, source in config["sources"].items():
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 _-]*", name):
            raise ValueError("Unsafe archive label")
        source = Path(source).resolve(strict=True)
        if destination == source or destination.is_relative_to(source):
            raise ValueError("Backup destination must be outside the sources")
        sources[name] = source
    if not sources:
        raise ValueError("Every backup needs sources")
    if config.get("requireClosed", True):
        check_closed()
    files = inventory(sources)
    if not files:
        raise ValueError("Every backup needs files")
    name = datetime.now(timezone.utc).strftime("recovery-%Y%m%d-%H%M%SZ-") + uuid4().hex[:12] + ".tar.gz.age"
    archive = destination / name
    pending = destination / (name + ".partial")
    checksum = destination / (name + ".sha256")
    try:
        with tempfile.TemporaryDirectory(prefix="encrypted-backup-") as tmp:
            encrypted = Path(tmp) / name
            with subprocess.Popen([config.get("ageExecutable", "age"), "--encrypt", "--recipient", config["recipient"],
                                   "--output", str(encrypted)], stdin=subprocess.PIPE) as age:
                with tarfile.open(fileobj=age.stdin, mode="w|gz") as bundle:
                    for member, (file, _) in files.items():
                        bundle.add(file, arcname=member, recursive=False)
                age.stdin.close()
                if age.wait():
                    raise RuntimeError("age encryption failed")
            if config.get("requireClosed", True):
                check_closed()
            if inventory(sources) != files:
                raise RuntimeError("Source changed while being archived")
            digest = sha256(encrypted)
            with pending.open("xb") as output, encrypted.open("rb") as stream:
                shutil.copyfileobj(stream, output)
            if sha256(pending) != digest:
                raise RuntimeError("Destination checksum mismatch")
            pending.rename(archive)
            with checksum.open("x", encoding="ascii") as output:
                output.write(f"{digest}  {name}\n")
            print(f"Verified mounted copy: {archive}")
            return archive
    finally:
        pending.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    backup(json.loads(args.config.read_text(encoding="utf-8-sig")))
