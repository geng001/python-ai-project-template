import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest


def load_quality_script():
    path = Path(__file__).resolve().parents[1] / "scripts" / "check_quality.py"
    spec = importlib.util.spec_from_file_location("check_quality", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_overall_status_requires_every_check_to_pass() -> None:
    quality = load_quality_script()
    assert quality.overall_status([{"status": "PASS"}]) == "PASS"
    assert quality.overall_status([{"status": "PASS"}, {"status": "FAIL"}]) == "FAIL"
    assert quality.overall_status([{"status": "BLOCKED"}]) == "FAIL"
    assert quality.overall_status([]) == "FAIL"


def test_broken_local_toml_is_reported(tmp_path: Path) -> None:
    quality = load_quality_script()
    (tmp_path / "settings.local.toml").write_text("token = [", encoding="utf-8")
    secrets, errors = quality.read_configured_secrets(tmp_path)
    assert secrets == set()
    assert errors
    assert "TOMLDecodeError" in errors[0]


def test_local_toml_secret_value_is_collected(tmp_path: Path) -> None:
    quality = load_quality_script()
    (tmp_path / "settings.local.toml").write_text(
        'api_key = "local-secret-value"\n',
        encoding="utf-8",
    )
    secrets, errors = quality.read_configured_secrets(tmp_path)
    assert "local-secret-value" in secrets
    assert errors == []


@pytest.mark.skipif(shutil.which("git") is None, reason="Git executable is not available")
def test_staged_blob_is_scanned_after_worktree_file_is_removed(tmp_path: Path) -> None:
    quality = load_quality_script()
    subprocess.run(["git", "init"], cwd=tmp_path, check=True, capture_output=True)
    leaked = tmp_path / "leak.txt"
    leaked.write_text("ghp_" + ("a" * 30), encoding="utf-8")
    subprocess.run(["git", "add", "leak.txt"], cwd=tmp_path, check=True, capture_output=True)
    leaked.unlink()
    result = quality.scan_secrets(tmp_path)
    assert result["status"] == "FAIL"
    assert "index:leak.txt" in str(result["output"])
    assert "ghp_" not in str(result["output"])


def test_secrets_scan_is_blocked_when_git_executable_is_missing(
    tmp_path: Path, monkeypatch
) -> None:
    quality = load_quality_script()

    def missing_git(*_args, **_kwargs):
        raise FileNotFoundError("git")

    monkeypatch.setattr(quality, "_git", missing_git)
    result = quality.scan_secrets(tmp_path)
    assert result["status"] == "BLOCKED"
    assert result["reason"] == "git-not-found"
