# Release qualification

A stable library release requires evidence for all applicable criteria:

- compatibility matrix;
- public imports and typed interfaces;
- unit, integration, regression, and contract tests appropriate to the library;
- package build and installation from artifacts;
- dependency and vulnerability review;
- strict documentation build and deployed identity;
- consistent source, wheel, PyPI, documentation, and release metadata;
- backward-compatibility assessment and release notes; and
- no unresolved critical or high-priority correctness finding affecting the release.

## Pull-request and default-branch gates

Keep the PR and default-branch decision workflow unconditional. Each repository requires a
stable aggregate check. Run it with `always()` and check every direct dependency. Only an
explicit classification can excuse an expected skip. A missing result, cancellation, failure,
unexpected skip or failed classifier blocks merging. Compare the actual Git trees with rename
detection off. Treat uncertain changes as code. Use a trusted revision of the classifier.

- Prose-only changes run documentation, rendering and link validation. Execute changed examples.
- Ordinary code changes run Linux on the oldest and newest supported versions. Run lint,
  formatting, typing, coverage, locked dependency checks, packaging and installation once where
  portable. Keep the enforced coverage threshold. Add a representative Windows or macOS job
  when platform behavior is affected, including native code, PDF lifecycle and hardware paths.
- Schedule the supported Python range on Linux plus one Windows and one macOS configuration
  weekly. Include relevant stress, compatibility and integration suites. Stagger schedules.
- Keep full supported platform coverage for release candidates. Use the shared full workflow
  or an equivalent full native release matrix with the shared candidate identity check. Require
  both the native result and identity check before publication in the latter case.

Install the replacement check in stages. Verify hosted results and negative controls, map old
required contexts to new checks, preserve independent requirements and application identities,
and verify protection after migration. Refresh open PRs missing the new check before merging.
Do not use a workflow path filter on required decisions.

Workflows cancel superseded branch runs without cancelling a release or production documentation
deployment. Required checks retain stable names so branch protection cannot silently stop enforcing
them. A green default branch is necessary but does not replace qualification of the release commit.

## Repository settings

Every stable library protects `main` with strict required status checks, linear history,
conversation resolution, and administrator enforcement. Force pushes and deletion of `main` are
disabled. Applying this baseline preserves the repository's complete required-check list, branch
restrictions, and any existing pull-request review rules. The shared baseline does not require a
human approval.

Repositories allow squash and rebase merges and disable merge commits. GitHub deletes a
pull-request branch after merge. GitHub Actions may use any action or reusable workflow, but the
repository requires every non-local reference to use a full commit SHA.

Dependabot alerts and security updates, secret scanning, and secret-scanning push protection are
enabled. Release-environment branch policies and reviewer requirements remain library-specific and
are not changed as part of repository-settings maintenance.

## Commit-bound release process

A release workflow accepts an explicit version and candidate commit, then verifies that the commit
is the intended `main` revision and that the version is absent from Git tags, GitHub releases, and
PyPI. It performs these steps in order:

1. run all release and ecosystem qualification against the candidate commit;
2. build the source distribution and wheel once;
3. install the wheel in a clean environment and verify its public import, version, README quick
   start, license, and canonical metadata;
4. record a manifest containing the version, candidate commit, artifact names, and SHA-256 digests;
5. deploy documentation built from that commit and verify its canonical route and displayed
   library, version, and revision;
6. publish the already verified artifacts to PyPI through trusted publishing;
7. create the Git tag and GitHub release for the same commit, attaching those artifacts and the
   manifest; and
8. verify the PyPI metadata, install the published wheel, check the GitHub release digests, and
   repeat the deployed-documentation identity check.

No later job rebuilds an artifact. A failure before publication creates no tag, GitHub release, or
PyPI version. A failure after an irreversible publication stops further publication and records a
recovery issue; it never reuses the version for different bytes.

Metadata qualification compares the values from the tagged source, built source distribution,
built wheel, PyPI JSON response, GitHub repository settings, and deployed documentation. A mismatch
fails qualification even when each value is individually plausible. The canonical identity,
required fields, and allowed contact domains come from `config/libraries.toml`.

Deprecated public identifiers are allowed only when the library inventory names them explicitly and
the release provides a tested replacement path, a runtime deprecation warning, and migration
documentation. No new example or primary documentation may recommend a deprecated identifier.

## Agent orientation

Every public release repository follows the root and nested `AGENTS.md` requirements in
[Agent guides](agent-guides.md). The workspace audit discovers tracked guides and reports structural
or placement failures. Each library's qualification also compares guide content with its current
package, documentation, and workflows.

## Development sidecars

Each library may name one private, independent `ml4t-{library}-dev` Git repository next to its public
release checkout. A configured sidecar contains agent instructions, research, issue drafts, and
local work state. It must have:

- a configured `origin` whose repository visibility has been verified as private;
- a clean worktree synchronized with its upstream before handoff;
- root `AGENTS.md` and no `CLAUDE.md`;
- `issues/` for local drafts that are not yet accepted work;
- `.workspace/work/` for active specifications and plans;
- `.workspace/transitions/` for session handoffs; and
- `.workspace/memory/MEMORY_INDEX.md` as the only automatically included memory file.

Sidecar contents are never copied into the public release repository or ecosystem evidence. Existing
untracked files, unpushed commits, and branches are user work: inspect and preserve them, then commit,
push, merge, or ask about genuinely ambiguous work instead of deleting or hiding it.

Run `uv run ml4t-ecosystem audit-workspaces` from the ecosystem checkout to report local topology,
instruction imports, origin configuration, cleanliness, and synchronization. The report records
paths and results only, never private file contents. Repository visibility is verified separately
with authenticated GitHub metadata because a local remote URL does not prove visibility.

An omitted `development_workspace` means the library is managed directly from the ecosystem and
release checkouts. The audit records that no sidecar is required and does not synthesize one. Specs
uses this exception because its runtime-neutral contract work is small and already writable from the
other library development sandboxes.

The library's default branch must pass the current ecosystem qualification before a tag can publish.
A local library check cannot substitute for a failed shared check.

A release exception or prerelease wait is valid only when it records:

- the exact criterion and affected library versions;
- evidence explaining why the exception is necessary;
- user impact and mitigation;
- the approving maintainer;
- an expiration date or objective review triggers; and
- the issue that removes the exception.

Expired or incomplete records fail qualification. A review trigger requires fresh evidence but does
not by itself fail a stable release. Validation occurs before publication, so a rejected release
does not create a tag, artifact, GitHub release, or PyPI upload.
