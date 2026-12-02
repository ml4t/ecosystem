# Decision 0020: Renew the Live 0.2 Python 3.15 qualification deferral

**Status**: Accepted through maintainer-directed compatibility review
**Date**: 2026-12-02
**Reviewer**: ML4T development coordinator under delegated maintenance authority

## Evidence

[Decision 0018](0018-live-020-python315-calendar-wait.md) expired on November 26. The shared
validator builds the Live 0.2.0 wheel and rejects the expired record, including for the
[README update](https://github.com/ml4t/live/pull/154).

Exchange-calendars [4.13.4](https://github.com/gerrymanoim/exchange_calendars/releases/tag/4.13.4)
fixed the generic NumPy timedelta deprecation in XHKG. Live's
[December 2 canary](https://github.com/ml4t/live/actions/runs/46832047946) passed the strict public
HKEX schedule probe on Linux, macOS, and Windows on CPython 3.15.2 with exchange-calendars 4.13.4,
NumPy 2.5.5, pandas 3.0.5, and pandas-market-calendars 5.7.0.

The Linux and macOS probes also passed 85 source tests each under the declared dependency bounds.
The [Windows dependency job](https://github.com/ml4t/live/actions/runs/46832047946/job/143291289940)
hit its five-minute limit while building NumPy 2.4.6 from source. The published Live 0.2.0 metadata
still requires Python `<3.15` and NumPy `<2.5`. The HKEX probe used a separate dependency environment
and did not exercise the complete installed Live artifact.

## Decision

Renew `python-315-live-calendar-020` through December 31, 2026, for Live alone and the existing
`>=0.2.0.dev0,<0.3` scope. The supported operating-system matrix, artifact and provider gates,
strict warnings, and visible monthly canary still apply.

Live should qualify a candidate with the fixed calendar stack and Python 3.15-compatible numerical
dependencies. Check the supported Python 3.12–3.14 lanes as well as actual full source and
installed-wheel qualification on Python 3.15 across all three systems. Review the wait again on
completion or on another calendar or NumPy release. Remove the upper bound and the exception after
full qualification. Any renewal after December 31 requires fresh evidence.

Track the qualification in [issue 2](https://github.com/ml4t/ecosystem/issues/2). This decision
applies to Live 0.2 qualification only.
