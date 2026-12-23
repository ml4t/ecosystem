# Decision 0021. Existing dependency findings without a patch

Reviewed December 23, 2026 by the ML4T development coordinator under maintainer direction.

An unconditional scanner exit blocked updates that remove two Docutils advisories.
Apply the [dependency policy](../docs/standards/dependencies-and-security.md) to CI.
Compare optional findings against the same base profile. An unchanged optional finding
remains visible without holding up unrelated PRs. A new finding blocks. Require independent
default-install and build checks. The reviewed exception register for required dependencies is
empty. Consume it and the evaluator together at an immutable revision.

## Initial review

Strict PyPI audits of the following default branch locks found the same unpatched
packages listed below. Scope names identify separate dependency exports.

- [Engineer](https://github.com/ml4t/engineer/commit/bf86b56195dfa0d5c1d717e37325d71ff9820330)
  contributor and [Diagnostic](https://github.com/ml4t/diagnostic/commit/9e94401a8df000c4a6385bd7c794a5f6651f226b)
  release and contributor include LightGBM 4.7.0 and Pillow 13.0.0.
- [Backtest](https://github.com/ml4t/backtest/commit/5b796f69eaf4e04164afa8e97ef04b558d7b0052)
  contributor includes Pillow 13.0.0.

[LightGBM](https://github.com/advisories/GHSA-fhjh-xqqj-cjf5) affects SHAP prediction on
untrusted text models. [Pillow](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) affects
integer ImageMath operations. Both advisories listed no fix at review. Use trusted models
and repository-controlled images only in these workflows. Review changes to those input
boundaries separately. Update immediately when a fix appears. Separate default-install scans found no advisories in Engineer (16 packages),
Diagnostic (35) or Backtest (15) on Linux Python 3.13. Neither advisory needs a default-install
exception. Existing release qualification requirements continue to apply.
