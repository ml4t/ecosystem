# Decision 0022. Select CI work by change and event

Approved by the maintainer on December 23, 2026.

Repeated platform matrices delayed even README changes. Eight README-only revisions across
four Reloaded repositories requested 38 macOS jobs on first attempts. Nineteen were cancelled.
The new CI cadence in [release qualification](../docs/standards/release-qualification.md)
applies to ML4T and Reloaded maintenance. Each project retains its supported version range.

Use the shared classifier and decision script at an immutable revision. The classifier emits
`docs_only` for a narrow allowlist. Changed examples and project-specific platform risks can
require additional checks. The aggregate declares the exact required and intentionally skipped
job IDs. Keep branch protection strictness, application bindings, administrator enforcement and
independent checks. Preserve the old configuration for rollback. Test the replacement on a PR
before migrating, then verify the new required contexts against the same commit.

The shared workflow defaults to `full`. Its `weekly` profile runs Linux across supported
versions and one macOS and Windows version. The `native-release` profile verifies candidate
identity only. Use it exclusively with a blocking native matrix that already covers each
supported platform. Existing exception validation, hardware and publication requirements remain.
