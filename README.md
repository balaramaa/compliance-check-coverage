# compliance-check-coverage

Measuring how much of a CIS Benchmark a compliance scanner actually
evaluates.

When a scanner reports a result for a control, operators assume a check
ran. This project tests that assumption systematically across tools,
distributions and benchmark versions.

Work in progress. Started November 2026.

## Status

- [x] Phase 0 — proof of concept (27 Nov 2026)
- [ ] Phase A — measurement harness
- [ ] Phase B — multiple tools and distributions
- [ ] Phase C — taxonomy of causes
- [ ] Phase D — write-up

## Subject tools

ComplianceAsCode / scap-security-guide (OpenSCAP), ansible-lockdown,
CIS-CAT, cloud vendor hardened images.
