"""Build only OpenCanopy X64 RELEASE on Linux, in an isolated working tree."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
TARGET = Path("OpenCorePkg/Platform/OpenCanopy/OcBootstrap.c")


def fetch_sources(work, cache, test_only):
    for line in (HERE / "sources.lock").read_text(encoding="ascii").splitlines():
        expected, repo, commit, dest, name = line.split()
        if test_only and repo != "acidanthera/OpenCorePkg":
            continue
        if cache is None:
            archive = work / name
            subprocess.run([
                "curl", "-fsSL", "--proto", "=https", "--retry", "3", "--max-time", "300",
                "-o", archive, f"https://codeload.github.com/{repo}/tar.gz/{commit}",
            ], check=True)
        else:
            archive = cache / name
        if sha256(archive.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"SHA-256 mismatch: {name}")
        print(f"Verified {repo} @ {commit}", flush=True)
        directory = work / dest
        directory.mkdir(parents=True, exist_ok=True)
        subprocess.run([
            "tar", "-xzf", archive, "-C", directory, "--strip-components=1",
            "--no-same-owner", "--exclude=*/EmulatorPkg/*", "--exclude=*/test/recipes/*",
        ], check=True)


def verify_driver(data):
    pe = struct.unpack_from("<I", data, 60)[0]
    if (data[:2] != b"MZ" or data[pe:pe + 4] != b"PE\0\0"
            or struct.unpack_from("<H", data, pe + 4)[0] != 0x8664
            or struct.unpack_from("<H", data, pe + 24)[0] != 0x20B
            or struct.unpack_from("<H", data, pe + 24 + 68)[0] != 11):
        raise SystemExit("Expected an x64 EFI boot services driver")
    for marker in ("B760LastOS", "Linux.efi", "OCBtNext"):
        if marker.encode("utf-16le") not in data:
            raise SystemExit(f"Missing driver marker: {marker}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="run only the mock firmware tests")
    parser.add_argument("--cache", type=Path, help="use only local source archives from this directory")
    args = parser.parse_args()
    output = Path.cwd() / "OpenCanopy.efi"
    if not args.test and output.exists():
        parser.error("OpenCanopy.efi already exists in the working directory")
    if any(c.isspace() for c in str(Path.cwd())):
        parser.error("Use a working directory with no whitespace in its path for EDK II")

    with TemporaryDirectory(prefix=".canopy-", dir=Path.cwd()) as tmp:
        work = Path(tmp)
        env = dict(os.environ, TMPDIR=tmp, PYTHONDONTWRITEBYTECODE="1", PYTHON_COMMAND="python3")
        fetch_sources(work, args.cache, args.test)
        udk = work / "UDK"
        subprocess.run([
            "patch", "--batch", "--forward", "--fuzz=0", "-p1",
            "-i", HERE / "OpenCanopy-last-os.patch",
        ], cwd=udk, check=True, env=env)
        subprocess.run([sys.executable, HERE / "check-policy.py", udk / TARGET],
                       cwd=work, check=True, env=env)
        if args.test:
            return
        subprocess.run(["bash", HERE / "build.sh"], cwd=udk, check=True, env=env)
        data = (udk / "Build/OpenCorePkg/RELEASE_GCC/X64/OpenCanopy.efi").read_bytes()
        verify_driver(data)
        with output.open("xb") as out:
            out.write(data)
        print(f"{sha256(data).hexdigest()}  {output.name}")


if __name__ == "__main__":
    main()
