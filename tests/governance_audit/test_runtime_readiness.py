import socket
from pathlib import Path

import pytest

from tools.runtime_readiness import readiness


def test_prerequisites_report_facts_and_leave_files_unchanged(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_text("{}", encoding="utf-8")
    result = readiness(tmp_path, files=["missing.md", "manifest.json"], executables=[], ports=[])
    assert result["status"] == "FAIL"
    assert result["checks"] == [
        {"kind": "file", "target": "manifest.json", "ready": True},
        {"kind": "file", "target": "missing.md", "ready": False},
    ]
    assert list(tmp_path.iterdir()) == [manifest]
    assert result == readiness(
        tmp_path, files=["manifest.json", "missing.md", "manifest.json"], executables=[], ports=[],
    )


def test_loopback_tcp_reports_connectivity_only(tmp_path):
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]
        report = readiness(tmp_path, files=[], executables=[], ports=[port])
        assert report["status"] == "PASS"
        assert report["checks"] == [{"kind": "loopback_tcp", "target": port, "ready": True}]


@pytest.mark.parametrize(("files", "executables", "ports"), [
    ([], [], []),
    (["../manifest.json"], [], []),
    ([], ["../python"], []),
    ([], [], [0]),
])
def test_invalid_requests_fail_without_probing(tmp_path: Path, files, executables, ports):
    with pytest.raises(ValueError):
        readiness(tmp_path, files=files, executables=executables, ports=ports)


def test_reports_missing_executables_without_starting_them(tmp_path, monkeypatch):
    def which(executable):
        return "found" if executable == "installed-runner" else None

    monkeypatch.setattr("tools.runtime_readiness.shutil.which", which)
    result = readiness(tmp_path, files=[], executables=["missing-runner", "installed-runner"], ports=[])
    assert result["status"] == "FAIL"
    assert result["checks"] == [
        {"kind": "executable", "target": "installed-runner", "ready": True},
        {"kind": "executable", "target": "missing-runner", "ready": False},
    ]
