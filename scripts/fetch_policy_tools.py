#!/usr/bin/env python3
"""Fetch pinned public binaries for CI lab; no execution during download."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 200_000_000

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    lock = json.loads((ROOT / "policies/tools-lock.json").read_text(encoding="utf-8"))
    if lock["platform"] != "linux-x86_64" or {x["id"] for x in lock["tools"]} != {"opa","cedar"} or len(lock["tools"]) != 2:
        raise ValueError("unexpected tool lock")
    args.directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.directory) as stage:
        for item in lock["tools"]:
            name, version, url, expected = (item[k] for k in ("id","version","url","sha256"))
            if not re.fullmatch(r"\d+\.\d+\.\d+", version) or not re.fullmatch(r"[a-f0-9]{64}", expected):
                raise ValueError("invalid lock")
            exact = (f"https://github.com/open-policy-agent/opa/releases/download/v{version}/opa_linux_amd64_static"
                     if name == "opa" else f"https://github.com/cedar-policy/cedar/releases/download/cedar-policy-cli-v{version}/cedar-policy-cli-x86_64-unknown-linux-gnu.tar.xz")
            if url != exact:
                raise ValueError("unexpected source")
            path = Path(stage) / (name + ".download")
            subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location",
                            "--proto", "=https", "--proto-redir", "=https", "--max-filesize", str(LIMIT),
                            "--max-time", "120", "--output", str(path), url], check=True)
            if path.stat().st_size > LIMIT:
                raise ValueError("oversized source")
            with path.open("rb") as handle:
                if hashlib.file_digest(handle,"sha256").hexdigest() != expected:
                    raise ValueError("checksum mismatch: " + name)
            output = Path(stage) / name
            if name == "opa":
                shutil.copyfile(path, output)
            else:
                # No tar extraction of arbitrary paths, symlinks or other members.
                with tarfile.open(path, "r:xz") as archive:
                    candidates = [m for m in archive if m.isfile() and Path(m.name).name == "cedar"]
                    if len(candidates) != 1 or not 0 < candidates[0].size <= LIMIT:
                        raise ValueError("unexpected Cedar archive")
                    with archive.extractfile(candidates[0]) as source, output.open("wb") as dest:
                        shutil.copyfileobj(source, dest)
            output.chmod(0o755)
        for name in ("opa","cedar"):
            (Path(stage) / name).replace(args.directory / name)
    print("Pinned lab tools verified and staged; no binary was executed.")

if __name__ == "__main__":
    main()
