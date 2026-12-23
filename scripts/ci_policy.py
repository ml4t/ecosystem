"""Classify the checked-out change and enforce an explicit GitHub Actions needs partition."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def prose(path: bytes) -> bool:
    if path in {b"README.md", b"README.rst", b"CONTRIBUTING.md", b"SECURITY.md", b"CHANGELOG.md"}:
        return True
    return path.startswith(b"docs/") and path.endswith((b".md", b".rst"))


def docs_only() -> bool:
    event = os.environ["GITHUB_EVENT_NAME"]
    if event not in {"push", "pull_request"}:
        return False
    payload = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    if event == "pull_request":
        base = payload["pull_request"]["base"]["sha"]
        head = payload["pull_request"]["head"]["sha"]
    else:
        base, head = payload["before"], payload["after"]
    if not all(re.fullmatch("[0-9a-f]{40}", sha) and int(sha, 16) for sha in (base, head)):
        return False
    # Compare against the actual checkout, including a PR's synthetic merge. Also inspect
    # the contributor diff so an unexpected checkout cannot turn a mixed change into prose.
    checkout = subprocess.check_output(["git", "rev-parse", "HEAD"]).strip().decode()
    if checkout != head:
        if event != "pull_request":
            return False
        parents = (
            subprocess.check_output(["git", "show", "-s", "--format=%P", "HEAD"]).decode().split()
        )
        if parents != [base, head]:
            return False
    revisions = [f"{base}...{head}"] if event == "pull_request" else [f"{base}..{head}"]
    if checkout != head:
        revisions.append(f"{base}..{checkout}")
    for revision in revisions:
        paths = subprocess.check_output(
            ["git", "diff", "--no-renames", "--name-only", "-z", revision, "--"]
        ).split(b"\0")[:-1]
        if not paths or not all(map(prose, paths)):
            return False
    return True


def gate(required: list[str], skipped: list[str]) -> None:
    needs = json.loads(os.environ["NEEDS_JSON"])
    expected = dict.fromkeys(required, "success") | dict.fromkeys(skipped, "skipped")
    if not required or len(expected) != len(required) + len(skipped):
        raise ValueError("missing required checks or duplicate job ID")
    if not isinstance(needs, dict) or set(needs) != set(expected):
        raise ValueError("declared jobs and direct dependencies differ")
    errors = []
    for job, result in expected.items():
        actual = needs[job]["result"]
        print(f"{job}: {actual} (expected {result})")
        if actual != result:
            errors.append(job)
    if errors:
        raise ValueError(f"unexpected job results: {', '.join(errors)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("classify")
    decision = commands.add_parser("gate")
    decision.add_argument("--required", nargs="+", required=True)
    decision.add_argument("--skipped", nargs="+", default=[])
    args = parser.parse_args()
    try:
        if args.command == "gate":
            gate(args.required, args.skipped)
        else:
            try:
                docs = docs_only()
            except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as exc:
                print(f"Uncertain diff, require code checks: {exc}", file=sys.stderr)
                docs = False
            with Path(os.environ["GITHUB_OUTPUT"]).open("a") as output:
                print(f"docs_only={str(docs).lower()}", file=output)
    except (KeyError, TypeError, ValueError, OSError) as exc:
        print(f"CI policy error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
