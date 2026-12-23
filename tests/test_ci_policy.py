import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/ci_policy.py"


def test_real_checkout_classification(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=tmp_path, text=True).strip()

    def classify(base, head, event="pull_request"):
        payload = {
            "pull_request": {"base": {"sha": base}, "head": {"sha": head}},
            "before": base,
            "after": head,
        }
        data = tmp_path / "event"
        data.write_text(json.dumps(payload))
        output = tmp_path / "out"
        subprocess.run(
            [sys.executable, str(SCRIPT), "classify"],
            cwd=tmp_path,
            check=True,
            env=dict(
                os.environ,
                GITHUB_EVENT_NAME=event,
                GITHUB_EVENT_PATH=str(data),
                GITHUB_OUTPUT=str(output),
            ),
        )
        return output.read_text().splitlines()[-1]

    git("init", "-b", "main")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.org")
    (tmp_path / "runtime.py").write_text("print(1)")
    git("add", "runtime.py")
    git("commit", "-m", "base")
    base = git("rev-parse", "HEAD")
    git("switch", "-c", "docs")
    (tmp_path / "README.md").write_text("Guide")
    git("add", "README.md")
    git("commit", "-m", "guide")
    head = git("rev-parse", "HEAD")
    assert classify(base, head) == "docs_only=true"
    assert classify(base, head, "push") == "docs_only=true"
    assert classify("0" * 40, head, "push") == "docs_only=false"
    assert classify("f" * 40, head) == "docs_only=false"
    assert classify(base, head, "workflow_dispatch") == "docs_only=false"
    git("switch", "main")
    git("merge", "--no-ff", "docs", "-m", "test merge")
    assert classify(base, head) == "docs_only=true"
    git("mv", "runtime.py", "SECURITY.md")
    git("commit", "-m", "move code to prose")
    assert classify(base, git("rev-parse", "HEAD")) == "docs_only=false"
    assert classify(base, head) == "docs_only=false"


@pytest.mark.parametrize(
    "result,exit_code",
    [("success", 0), ("skipped", 1), ("cancelled", 1), ("failure", 1), (None, 1)],
)
def test_gate_requires_documentation_and_only_skips_selected_jobs(result, exit_code):
    needs = {"classify": {"result": "success"}, "tests": {"result": "skipped"}}
    if result:
        needs["docs"] = {"result": result}
    cmd = [
        sys.executable,
        str(SCRIPT),
        "gate",
        "--required",
        "classify",
        "docs",
        "--skipped",
        "tests",
    ]
    assert (
        subprocess.run(cmd, env=dict(os.environ, NEEDS_JSON=json.dumps(needs))).returncode
        == exit_code
    )


def test_code_cannot_skip_tests_or_omit_a_failed_dependency():
    needs = {"classify": {"result": "success"}, "tests": {"result": "skipped"}}
    cmd = [sys.executable, str(SCRIPT), "gate", "--required", "classify", "tests"]

    def check():
        return subprocess.run(cmd, env=dict(os.environ, NEEDS_JSON=json.dumps(needs))).returncode

    assert check() == 1
    needs["tests"]["result"] = "success"
    assert check() == 0
    needs["audit"] = {"result": "failure"}
    assert check() == 1
