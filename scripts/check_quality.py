"""Run the default Python quality checks and keep their exit status visible."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tomllib
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "cache" / "quality" / "summary.json"
TOKEN_PATTERNS = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
SECRET_KEY_WORDS = ("token", "password", "secret", "api_key")
SKIP_DIRECTORIES = {".venv", "venv", ".git", "cache", "__pycache__", ".ruff_cache", ".pytest_cache"}


def overall_status(results: list[dict[str, object]]) -> str:
    if results and all(item["status"] == "PASS" for item in results):
        return "PASS"
    return "FAIL"


def run_check(check_id: str, args: list[str], timeout: int) -> dict[str, object]:
    started = datetime.now(UTC).isoformat()
    try:
        completed = subprocess.run(
            args,
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        output = f"{error.stdout or ''}{error.stderr or ''}"
        return _result(check_id, args, started, "BLOCKED", None, "timeout", output)
    output = f"{completed.stdout or ''}{completed.stderr or ''}"
    status = "PASS" if completed.returncode == 0 else "FAIL"
    return _result(check_id, args, started, status, completed.returncode, None, output)


def _result(
    check_id: str,
    args: list[str],
    started: str,
    status: str,
    exit_code: int | None,
    reason: str | None,
    output: str,
) -> dict[str, object]:
    return {
        "id": check_id,
        "command": args,
        "started": started,
        "status": status,
        "exit_code": exit_code,
        "reason": reason,
        "output": output[-4000:],
    }


def module_available(name: str) -> bool:
    if name != "pytest_cov":
        raise ValueError(name)
    completed = subprocess.run(
        [sys.executable, "-c", "import pytest_cov"],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    return completed.returncode == 0


def exposes_secret(text: str, secrets: set[str]) -> bool:
    if any(secret in text for secret in secrets):
        return True
    return TOKEN_PATTERNS.search(text) is not None


def read_configured_secrets(root: Path) -> tuple[set[str], list[str]]:
    secrets: set[str] = set()
    errors: list[str] = []

    def collect(value: object) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                if any(word in str(key).lower() for word in SECRET_KEY_WORDS):
                    if isinstance(item, str) and len(item) >= 12:
                        secrets.add(item)
                collect(item)

    for pattern in ("*.local.toml", "*.secret.toml"):
        for path in root.rglob(pattern):
            if any(part in SKIP_DIRECTORIES for part in path.parts):
                continue
            try:
                collect(tomllib.loads(path.read_text(encoding="utf-8")))
            except (tomllib.TOMLDecodeError, UnicodeError, OSError) as error:
                errors.append(f"{path.relative_to(root)}: {error.__class__.__name__}")
    return secrets, errors


def _git(
    root: Path, args: list[str], stdin: bytes | None = None
) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        args,
        cwd=root,
        input=stdin,
        capture_output=True,
        check=False,
    )


def staged_secret_paths(root: Path, secrets: set[str]) -> tuple[list[str], str | None]:
    listed = _git(root, ["git", "ls-files", "--stage", "-z"])
    if listed.returncode != 0:
        detail = listed.stderr.decode("utf-8", errors="replace").strip()
        return [], detail or "git ls-files --stage failed."
    entries: list[tuple[str, str]] = []
    for raw in listed.stdout.split(b"\0"):
        if not raw or b"\t" not in raw:
            continue
        meta, name_bytes = raw.split(b"\t", 1)
        parts = meta.split()
        if len(parts) < 2:
            continue
        entries.append((parts[1].decode(), name_bytes.decode("utf-8", errors="replace")))
    if not entries:
        return [], None
    payload = "".join(f"{sha}\n" for sha, _name in entries).encode()
    batch = _git(root, ["git", "cat-file", "--batch"], payload)
    if batch.returncode != 0:
        detail = batch.stderr.decode("utf-8", errors="replace").strip()
        return [], detail or "git cat-file --batch failed."
    violations: list[str] = []
    data = batch.stdout
    cursor = 0
    for _sha, name in entries:
        newline = data.find(b"\n", cursor)
        if newline < 0:
            return violations, "incomplete git cat-file response."
        header = data[cursor:newline].decode("utf-8", errors="replace")
        cursor = newline + 1
        pieces = header.split()
        if len(pieces) < 3 or pieces[1] != "blob":
            continue
        try:
            size = int(pieces[2])
        except ValueError:
            return violations, f"unreadable blob header for {name}."
        blob = data[cursor : cursor + size]
        cursor += size + 1
        if b"\0" in blob:
            continue
        if exposes_secret(blob.decode("utf-8", errors="replace"), secrets):
            violations.append(f"index:{name}")
    return violations, None


def scan_secrets(root: Path = ROOT) -> dict[str, object]:
    started = datetime.now(UTC).isoformat()
    command = ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"]
    try:
        listed = _git(root, command)
    except FileNotFoundError:
        return _result(
            "secrets",
            command,
            started,
            "BLOCKED",
            None,
            "git-not-found",
            "git is not on PATH.",
        )
    if listed.returncode != 0:
        detail = listed.stderr.decode("utf-8", errors="replace").strip()
        return _result(
            "secrets",
            command,
            started,
            "BLOCKED",
            listed.returncode,
            "git-list-unavailable",
            detail or "git ls-files failed.",
        )
    secrets, config_errors = read_configured_secrets(root)
    violations: list[str] = []
    count = 0
    for name in listed.stdout.decode("utf-8", errors="replace").split("\0"):
        path = root / name
        if not name or not path.is_file():
            continue
        content = path.read_bytes()
        if b"\0" in content:
            continue
        count += 1
        if exposes_secret(content.decode("utf-8", errors="replace"), secrets):
            violations.append(name)
    staged, staged_error = staged_secret_paths(root, secrets)
    violations.extend(staged)
    output = f"Scanned {count} Git-visible worktree text files; matched files: {len(violations)}\n"
    if config_errors:
        output += "Unreadable local configuration:\n" + "\n".join(config_errors) + "\n"
    if staged_error:
        output += staged_error + "\n"
    output += "\n".join(sorted(set(violations)))
    if staged_error:
        status = "BLOCKED"
        exit_code = None
    elif violations or config_errors:
        status = "FAIL"
        exit_code = 1
    else:
        status = "PASS"
        exit_code = 0
    reason = "unreadable-index" if staged_error else None
    return _result("secrets", command, started, status, exit_code, reason, output)


def print_result(result: dict[str, object]) -> None:
    exit_code = result["exit_code"]
    print(f"{result['status']} {result['id']} (exit {exit_code})")
    if result["status"] != "PASS" and result["output"]:
        print(result["output"], file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Ruff and pytest for this project.")
    parser.add_argument(
        "--coverage",
        action="store_true",
        help="Run pytest-cov as a diagnostic. This is not a coverage threshold.",
    )
    parser.add_argument(
        "--secrets",
        action="store_true",
        help="Scan Git worktree and staged blobs for secrets. Broken local config fails this check.",
    )
    parser.add_argument("--timeout", type=int, default=300)
    options = parser.parse_args(argv)

    python = sys.executable
    results = [
        run_check("ruff-check", [python, "-m", "ruff", "check", "."], options.timeout),
        run_check(
            "ruff-format",
            [python, "-m", "ruff", "format", "--check", "."],
            options.timeout,
        ),
    ]
    pytest_args = [python, "-m", "pytest"]
    if options.coverage:
        if module_available("pytest_cov"):
            pytest_args.extend(["--cov=src", "--cov-report=term-missing"])
            results.append(run_check("pytest", pytest_args, options.timeout))
        else:
            results.append(
                _result(
                    "pytest",
                    pytest_args,
                    datetime.now(UTC).isoformat(),
                    "BLOCKED",
                    None,
                    "pytest-cov is optional and is not installed",
                    "",
                )
            )
    else:
        results.append(run_check("pytest", pytest_args, options.timeout))
    if options.secrets:
        results.append(scan_secrets(ROOT))

    for result in results:
        print_result(result)
    status = overall_status(results)
    summary = {"status": status, "results": results}
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OVERALL {status}")
    print(f"summary {SUMMARY}")
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
