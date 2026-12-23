# Dependencies and security

Dependencies must have a current, documented purpose and a supported release compatible with the
Python and operating-system matrix. Remove unused dependencies and avoid duplicating capabilities
already provided by a required dependency without a measured reason.

Release qualification checks:

- dependency resolution on every supported Python version;
- direct URL, prerelease, yanked, and unbounded dependency declarations;
- known vulnerabilities in runtime and build dependencies;
- license compatibility;
- optional dependency isolation; and
- reproducible source and wheel metadata.

Pull requests run dependency review and static security analysis with the repository's supported
languages. The default branch and release candidate run a vulnerability scan of the resolved runtime
and build dependencies. A release fails for an unapproved high or critical finding. Retain all
independent release, artifact, source analysis and dependency review requirements.

## Dependency audit decisions

Run separate checks for the default installation and required build dependencies. Keep both
blocking even when an optional export includes the same package. Report every finding. For
these required dependencies, block new findings and any finding with a
known fix, regardless of severity. A conflicting dependency constraint does not make an available
patch unavailable. Existing findings without a fix also block unless a reviewed, time-limited
exception matches the repository, dependency profile, package, version and advisory. Record the
reviewer, mitigation, review date and exclusive UTC expiry. Review again within 30 days or on
patch availability, whichever comes first. No automatic renewal.

Scan optional extras and contributor environments separately. In ordinary CI, block findings
introduced by the change, including a different vulnerable version. Report existing findings
in these additional profiles without requiring an exception. A combined export must never
replace the independent required checks. Classify a package by the resolved installation
profile, including transitive dependencies. An optional package entering the default installation
is a new required dependency.

Compare strict, unfiltered scanner reports for the candidate and the trusted PR base commit
(push predecessor for main) using the same export options, OS, Python and advisory source.
Never execute code from the baseline to export its lock. Require complete, successful scanning
and preserve both reports and the decision. Scanner or validation errors block the check. A
clean candidate needs no exception. Pin the shared evaluator and register together by immutable
commit. See decision 0021 in the ecosystem repository for reviewed scopes.

## Workflow access

Workflow permissions default to `contents: read` and are widened only on the job that needs them.
Every third-party action and reusable workflow is pinned to a full commit SHA, with the release
version recorded in a comment for review. Publication uses GitHub environments and PyPI trusted
publishing rather than a long-lived upload token. Secrets are available only to the protected job
that consumes them and never to pull-request code from an untrusted fork.

Each library enables GitHub private vulnerability reporting and documents it in `SECURITY.md`.
Security fixes use coordinated disclosure. Public issues must not contain unpublished exploit details
or credentials.
