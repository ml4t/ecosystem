"""Compare two strict, unfiltered pip-audit JSON reports from the same profile."""

import argparse
import json
import re
import sys
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

Finding = tuple[str, str, str]


def _text(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected nonempty text in scan")
    return value


def read_report(path: Path) -> dict[Finding, list[str]]:
    report = json.loads(path.read_bytes())
    if not isinstance(report, dict) or report.get("fixes") != []:
        raise ValueError(f"{path}: expected unmodified pip-audit JSON")
    dependencies = report["dependencies"]
    if not isinstance(dependencies, list) or not dependencies:
        raise ValueError(f"{path}: missing dependency inventory")
    results = {}
    seen = set()
    for dep in dependencies:
        name = re.sub(r"[-_.]+", "-", _text(dep["name"]).lower())
        version = _text(dep["version"])
        if name in seen or "skip_reason" in dep or not isinstance(dep["vulns"], list):
            raise ValueError(f"{path}: duplicate, skipped or incomplete package {name}")
        seen.add(name)
        for advisory in dep["vulns"]:
            key = (name, version, _text(advisory["id"]))
            fixes = advisory["fix_versions"]
            if not isinstance(fixes, list):
                raise ValueError(f"{path}: ambiguous finding {key}")
            versions = sorted({_text(v) for v in fixes})
            if results.setdefault(key, versions) != versions:
                raise ValueError(f"{path}: ambiguous finding {key}")
    return results


# These combined exports require an independent default-install and build audit.
OPTIONAL_PROFILES = {
    "engineer/contributor",
    "diagnostic/release",
    "diagnostic/contributor",
    "backtest/contributor",
    "data/contributor",
    "models/contributor",
    "specs/contributor",
    "live/contributor",
}


@dataclass(frozen=True)
class ExceptionRecord:
    reviewer: str
    mitigation: str
    reviewed: date
    expires: date

    def active(self, today: date) -> bool:
        return bool(
            self.reviewer.strip()
            and self.mitigation.strip()
            and self.reviewed <= today < self.expires
            and (self.expires - self.reviewed).days <= 30
        )


# Add entries only via reviewed policy PRs, never from the candidate checkout.
EXCEPTIONS: dict[tuple[str, Finding], ExceptionRecord] = {}


def decide(scope: str, candidate: Path, baseline: Path, today: date) -> int:
    findings = read_report(candidate)
    previous = read_report(baseline)
    blocked = False
    for key, fixes in findings.items():
        package, version, advisory = key
        allow = False
        if key not in previous:
            reason = "block: new finding"
        elif scope in OPTIONAL_PROFILES:
            allow = True
            reason = "report: existing optional finding"
        elif fixes or previous[key]:
            reason = "block: fix available"
        elif (record := EXCEPTIONS.get((scope, key))) and record.active(today):
            allow = True
            reason = (
                f"report: reviewed by {record.reviewer} until {record.expires}: {record.mitigation}"
            )
        else:
            reason = "block: no active exception"
        blocked |= not allow
        print(
            json.dumps(
                dict(
                    scope=scope,
                    package=package,
                    version=version,
                    advisory=advisory,
                    fix_versions=fixes,
                    decision=reason,
                )
            )
        )
    return int(blocked)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    args = parser.parse_args()
    try:
        return decide(args.scope, args.candidate, args.baseline, datetime.now(UTC).date())
    except (KeyError, ValueError, TypeError, OSError) as exc:
        print(f"Invalid dependency audit: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
