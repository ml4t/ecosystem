"""Exercise decisions using reduced pip-audit records from the December 23 lock scans."""

import importlib.util
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/dependency_audit.py"
spec = importlib.util.spec_from_file_location("dependency_audit", SCRIPT)
assert spec and spec.loader
audit = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = audit
spec.loader.exec_module(audit)

TODAY = date(2026, 12, 23)
PILLOW = ("pillow", "13.0.0", "CVE-2026-137940")
DOCUTILS = ("docutils", "0.23", "CVE-2026-144963")


def scan(path, *findings):
    dependencies = [{"name": "arch", "version": "8.0.0", "vulns": []}]
    for (name, version, advisory), fixes in findings:
        dependencies.append(
            {"name": name, "version": version, "vulns": [{"id": advisory, "fix_versions": fixes}]}
        )
    path.write_text(json.dumps({"dependencies": dependencies, "fixes": []}))
    return path


def test_unrelated_optional_finding_does_not_prevent_security_update(tmp_path, capsys):
    base = scan(tmp_path / "base", (PILLOW, []), (DOCUTILS, ["0.23.1"]))
    candidate = scan(tmp_path / "pr", (PILLOW, []))
    assert audit.decide("engineer/contributor", candidate, base, TODAY) == 0
    assert PILLOW[2] in capsys.readouterr().out
    assert audit.decide("engineer/core", candidate, base, TODAY) == 1


def test_new_finding_cannot_hide_existing_output(tmp_path, capsys):
    base = scan(tmp_path / "base", (PILLOW, []))
    candidate = scan(tmp_path / "pr", (DOCUTILS, ["0.23.1"]), (PILLOW, []))
    assert audit.decide("engineer/contributor", candidate, base, TODAY) == 1
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [row["advisory"] for row in lines] == [DOCUTILS[2], PILLOW[2]]


def test_exception_cannot_cover_other_scope_new_finding_or_patch(tmp_path, monkeypatch):
    scope = "engineer/core"
    record = audit.ExceptionRecord("reviewer", "trusted inputs", TODAY, TODAY + timedelta(days=30))
    monkeypatch.setitem(audit.EXCEPTIONS, (scope, PILLOW), record)
    base = scan(tmp_path / "base", (PILLOW, []))
    candidate = scan(tmp_path / "pr", (PILLOW, []))
    assert audit.decide(scope, candidate, base, TODAY) == 0
    assert audit.decide("backtest/core", candidate, base, TODAY) == 1
    assert audit.decide(scope, candidate, scan(tmp_path / "clean"), TODAY) == 1
    assert audit.decide(scope, candidate, base, record.expires) == 1
    assert audit.decide(scope, candidate, base, TODAY - timedelta(days=1)) == 1
    assert audit.decide(scope, scan(candidate, (PILLOW, ["13.0.1"])), base, TODAY) == 1


@pytest.mark.parametrize(
    "invalid", [{}, {"skip_reason": "no version"}, {"vulns": [{"id": "missing-fixes"}]}]
)
def test_incomplete_scans_do_not_look_clean(tmp_path, invalid, monkeypatch):
    path = tmp_path / "report"
    path.write_text(
        json.dumps({"dependencies": [{"name": "pkg", "version": "1", **invalid}], "fixes": []})
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(SCRIPT),
            "--scope",
            "engineer/core",
            "--candidate",
            str(path),
            "--baseline",
            str(scan(tmp_path / "base")),
        ],
    )
    assert audit.main() == 2


def test_changed_optional_version_is_a_new_exposure(tmp_path):
    base = scan(tmp_path / "base", (PILLOW, []))
    changed = ("pillow", "12.0.0", PILLOW[2])
    candidate = scan(tmp_path / "pr", (changed, []))
    assert audit.decide("backtest/contributor", candidate, base, TODAY) == 1


def test_unchanged_fixable_finding_blocks_required_profile(tmp_path):
    base = scan(tmp_path / "base", (DOCUTILS, ["0.23.1"]))
    candidate = scan(tmp_path / "pr", (DOCUTILS, ["0.23.1"]))
    assert audit.decide("specs/core", candidate, base, TODAY) == 1
    assert audit.decide("specs/contributor", candidate, base, TODAY) == 0


def test_repeated_live_advisory_cannot_mask_remediation(tmp_path):
    path = scan(tmp_path / "report", (("orjson", "3.11.9", "PYSEC-2026-4403"), []))
    report = json.loads(path.read_bytes())
    findings = report["dependencies"][-1]["vulns"]
    findings.append(dict(findings[0]))
    path.write_text(json.dumps(report))
    assert audit.read_report(path) == {("orjson", "3.11.9", "PYSEC-2026-4403"): []}
    findings[-1]["fix_versions"] = ["3.12.0"]
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="ambiguous"):
        audit.read_report(path)
