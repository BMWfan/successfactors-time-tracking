#!/usr/bin/env python3
"""Read-only, offline static consumer gate. Not a substitute for acceptance or CI."""
from pathlib import Path
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def confined(relative):
    path = ROOT / relative
    if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(ROOT):
        raise SystemExit(f"BLOCKED: missing or unsafe fixture: {relative}")
    return path


def read_json(relative):
    try:
        return json.loads(confined(relative).read_text(encoding="utf-8"))
    except (ValueError, UnicodeError):
        raise SystemExit(f"FAIL: invalid JSON: {relative}") from None


def node_check(relative, source=None, module=False):
    # Syntax check only. Do not execute extension scripts or print raw source.
    argv = ["node", "--check"]
    if source is None:
        argv.append(str(confined(relative)))
    else:
        if module:
            argv.append("--input-type=module")
        argv.append("-")
    # Do not let inherited Node startup flags execute preloads or write caches.
    # A trusted PATH/toolchain and isolated fixture are still required.
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("NODE_")}
    try:
        result = subprocess.run(argv, input=source, text=True, cwd=ROOT, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise SystemExit("BLOCKED: Node unavailable or check timed out") from None
    if result.returncode:
        raise SystemExit(f"FAIL: JavaScript syntax: {relative}")


import re


def main():
    manifest = read_json("manifest.json")
    if manifest.get("manifest_version") != 3 or not manifest.get("version"):
        raise SystemExit("FAIL: invalid MV3 manifest")
    try:
        required = [manifest["background"]["service_worker"], *manifest["icons"].values()]
    except (KeyError, TypeError, AttributeError):
        raise SystemExit("FAIL: invalid manifest resource references") from None
    for path in required:
        confined(path)
    scripts = sorted((ROOT / "src").glob("*.js"))
    if not scripts:
        raise SystemExit("BLOCKED: no extension scripts")
    for path in scripts:
        node_check(str(path.relative_to(ROOT)))
    # CI's two tenant-specific value controls, restricted here to tracked files.
    # Never print a matching line or value. Existing CI remains authoritative.
    try:
        tracked = subprocess.check_output(
            ["git", "ls-files", "-z", "--", "*.js", "*.html", "*.json"], cwd=ROOT,
            timeout=30, stderr=subprocess.DEVNULL
        ).decode().split("\x00")
    except (OSError, UnicodeError, subprocess.SubprocessError):
        raise SystemExit("BLOCKED: tracked source inventory unavailable") from None
    tenant = re.compile(r"(DEU|AUT|CHE)_(Start|End|Office|A)_?[A-Za-z]*")
    assignment = re.compile(r'"assignmentId"\s*:\s*"[0-9]+"|person\.[a-z]+"')
    for relative in filter(None, tracked):
        if relative.startswith((".specify/", ".git/")):
            continue
        for line in confined(relative).read_text(encoding="utf-8").splitlines():
            if ("XXX_" not in line and tenant.search(line)) or (
                relative.endswith((".js", ".json")) and assignment.search(line)
            ):
                raise SystemExit(f"FAIL: tenant-specific value detected: {relative}")
    print("PASS: MV3 manifest, referenced files, JS syntax and tracked tenant controls")


if __name__ == "__main__":
    main()
