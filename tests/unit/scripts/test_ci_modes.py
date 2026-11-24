"""Execute the real CI dispatcher with fake boundaries, never a live service."""

import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]


def drive(
    tmp_path: Path, *args: str, fail: str = ""
) -> tuple[subprocess.CompletedProcess[str], str]:
    trace = tmp_path / "trace"
    executable = tmp_path / "stub"
    executable.write_text(
        '#!/bin/bash\nprintf "%s\\n" "$*" >> "$TRACE"\n'
        'printf "gate output: %s\\n" "$*"\n'
        'printf "gate diagnostics\\n" >&2\n'
        'if [[ -n "$FAIL_GATE" && "$*" == *"$FAIL_GATE"* ]]; then\n'
        '  for ((line=1; line<=20; line++)); do printf "failure detail %s\\n" "$line"; done\n'
        "  exit 1\n"
        "fi\n"
    )
    executable.chmod(0o755)
    for name in ("npm", "npx", "nc"):
        (tmp_path / name).symlink_to(executable)
    result = subprocess.run(
        ["bash", "scripts/ci.sh", *args],
        cwd=ROOT,
        env={
            **os.environ,
            "PATH": f"{tmp_path}:{os.environ['PATH']}",
            "CI_PYTHON": str(executable),
            "TRACE": str(trace),
            "FAIL_GATE": fail,
            "CI_LOG_DIR": str(tmp_path / "logs"),
        },
        capture_output=True,
        text=True,
        check=False,
    )
    return result, trace.read_text() if trace.exists() else ""


@pytest.mark.parametrize("args", [(), ("--real",)])
def test_core_never_invokes_ollama_chat(tmp_path: Path, args: tuple[str, ...]) -> None:
    result, trace = drive(tmp_path, *args, fail="mcp_verify_chat.py")
    assert result.returncode == 0, result.stdout
    assert "mcp_verify_chat.py" not in trace
    assert "-m pytest" in trace
    assert "scripts/check_container_narrowing.py src api scripts" in trace
    if args:
        assert "mcp_verify_real.py" in trace
        assert "design_pipeline_current.json" in trace
    else:
        assert not (tmp_path / "logs").exists()


def test_chat_is_independent_and_failure_is_fatal(tmp_path: Path) -> None:
    result, trace = drive(tmp_path, "--chat", fail="mcp_verify_chat.py")
    assert result.returncode == 1
    assert "mcp_verify_chat.py" in trace
    assert "design_pipeline_current.json" not in trace
    assert "-m pytest" not in trace
    assert "CI PASSED" not in result.stdout


def test_all_runs_core_before_chat(tmp_path: Path) -> None:
    result, trace = drive(tmp_path, "--all")
    assert result.returncode == 0, result.stdout
    assert trace.index("design_pipeline_current.json") < trace.index("mcp_verify_chat.py")
    assert trace.count("mcp_verify_chat.py") == 1


@pytest.mark.parametrize("fail", ["", "mcp_verify_real.py"])
def test_real_gate_announces_and_retains_its_output(tmp_path: Path, fail: str) -> None:
    result, _ = drive(tmp_path, "--real", fail=fail)
    logs = list((tmp_path / "logs").rglob("*.log"))
    logs = [log for log in logs if "mcp-protocol-nonce-independent-oracle" in log.as_posix()]
    assert len(logs) == 1
    log = logs[0]
    contents = log.read_text()
    assert "gate output: scripts/verify/mcp_verify_real.py" in contents
    assert "gate diagnostics" in contents
    start = next(line for line in result.stdout.splitlines() if "START MCP protocol" in line)
    assert str(log) in start
    outcome = "FAIL" if fail else "PASS"
    end = next(
        line for line in result.stdout.splitlines() if outcome in line and "MCP protocol" in line
    )
    assert result.stdout.index(start) < result.stdout.index(end)
    if fail:
        assert str(log) in end


def test_unknown_option_fails_before_running_checks(tmp_path: Path) -> None:
    result, trace = drive(tmp_path, "--typo")
    assert result.returncode == 2
    assert trace == ""


def test_chat_requires_blender_instead_of_vacuous_success(tmp_path: Path) -> None:
    result, trace = drive(tmp_path, "--chat", fail="-z localhost")
    assert result.returncode != 0
    assert "mcp_verify_chat.py" not in trace
    assert "CI PASSED" not in result.stdout


def test_core_failure_prevents_chat_from_mutating_shared_scene(tmp_path: Path) -> None:
    result, trace = drive(tmp_path, "--all", fail="mcp_verify_real.py")
    assert result.returncode == 1
    assert "print_readiness_verify_real.py" not in trace
    assert "mcp_verify_chat.py" not in trace


def test_chat_can_pass_without_running_model_or_slicing_gates(tmp_path: Path) -> None:
    result, trace = drive(tmp_path, "--chat")
    assert result.returncode == 0, result.stdout
    assert "mcp_verify_chat.py" in trace
    assert "design_pipeline_current.json" not in trace
    assert "-m pytest" not in trace


@pytest.mark.parametrize("mode", ["--real", "--all"])
@pytest.mark.parametrize("failure", ["scripts/check_container_narrowing.py", "-m pytest"])
def test_static_failure_aggregates_checks_but_never_starts_real_suites(
    tmp_path: Path, mode: str, failure: str
) -> None:
    result, trace = drive(tmp_path, mode, fail=failure)
    assert result.returncode == 1
    assert "-m pytest" in trace
    assert "vitest run" in trace
    assert "check_installed_plists.py" not in trace
    assert "mcp_verify_rest.py" not in trace
    assert "mcp_verify_chat.py" not in trace
    assert "CI PASSED" not in result.stdout
    logs = list((tmp_path / "logs").glob("*.log"))
    assert len(logs) == 1
    assert str(logs[0]) in result.stdout
    log_contents = logs[0].read_text()
    assert f"gate output: {failure}" in log_contents
    assert "failure detail 20" in log_contents
    assert f"gate output: {failure}" not in result.stdout


@pytest.mark.parametrize("mode", ["--real", "--all"])
def test_inherited_real_fail_fast_cannot_change_static_aggregation(tmp_path, monkeypatch, mode):
    monkeypatch.setenv("REAL_FAIL_FAST", "1")
    result, trace = drive(tmp_path, mode, fail="-m ruff check")
    assert result.returncode == 1
    assert "-m pytest" in trace and "vitest run" in trace
    assert "check_installed_plists.py" not in trace
