# compliance-check-coverage

Measuring how much of a CIS Benchmark a compliance scanner actually
evaluates.

When a scanner reports a result for a control, operators assume a check
ran. This project tests that assumption systematically across tools,
distributions and benchmark versions.

Work in progress. Started November 2026.

## Status

- [x] Phase 0 — proof of concept (27 Nov 2026)
- [x] Phase A — measurement harness (4 Dec 2026)
- [ ] Phase B — multiple tools and distributions
- [ ] Phase C — taxonomy of causes
- [ ] Phase D — write-up (methodology drafted)

## Phase A results

Per-product test-scenario coverage in ComplianceAsCode/content, measured at
commit `63db46f8`. A rule counts as covered if the build rendered at least one
`.fail.sh` scenario for it — a `.pass.sh` alone shows only that the check does
not fire on a compliant system, which a check that always returns `pass` would
also satisfy.

| Product | Rules selected | With negative evidence | Without | |
| --- | ---: | ---: | ---: | ---: |
| fedora | 1,105 | 955 | 150 | 13.6% |
| rhel9 | 1,544 | 1,389 | 155 | 10.0% |
| rhel10 | 1,076 | 995 | 81 | 7.5% |
| ubuntu2404 | 648 | 616 | 32 | 4.9% |

The denominator is the union of rules selected by at least one profile shipped
for that product. For `rhel10` it was verified independently against the count
of `Rule` elements in the product's XCCDF Benchmark.

Measurement reads build artifacts rather than source, because templated
scenarios do not exist per-rule in source: they are rendered at build time and
then filtered by product applicability. Scenario rendering is off by default
(`SSG_BUILT_TESTS_ENABLED`), so the coverage information exists only in a build
that explicitly requests it.

Full per-rule results are in `phase-a/coverage-<product>-<date>.csv`; run
output, including per-profile and cause breakdowns, is in the matching
`summary-` file. Methodology is written up in
`paper/section-3-methodology.md`.

## Upstream contributions

Found by this measurement:

| | | |
| --- | --- | --- |
| [#15441](https://github.com/ComplianceAsCode/content/pull/15441) | merged `d8ea2da` | Two test scenarios named with an underscore rather than a dot, so `_is_test_file()` never recognised them and they had never executed. The only rule in the repository with this problem. |
| [#15437](https://github.com/ComplianceAsCode/content/issues/15437) | open | Platform-filtered scenarios are discarded without a diagnostic, because `build_tests.py` logs at warning level while its default log level is `ERROR`. A maintainer extended the proposal to the `# profiles` tag. |

Other contributions to the same project during this work:

| | | |
| --- | --- | --- |
| [#15358](https://github.com/ComplianceAsCode/content/pull/15358) | merged `f792fae` | `package_chrony_installed` listed under `related_rules` rather than `rules` for CIS RHEL 10 control 2.3.1, so no profile selected it |
| [#15368](https://github.com/ComplianceAsCode/content/pull/15368) | merged `b2a9f47` | Same pattern in CIS AL2023 2.1.1 and CIS Fedora 2.3.1 |
| [#15392](https://github.com/ComplianceAsCode/content/pull/15392) | merged `0bee746` | NIS rules for CIS Fedora controls 2.1.10 and 2.2.3 |

All four merged into release 0.1.84.

## Reproducing

Requires a ComplianceAsCode/content checkout and its build dependencies.

```bash
cd /path/to/content
./build_product <product> --render-test-scenarios

python3 phase-a/measure_coverage.py /path/to/content <product> \
  --csv coverage-<product>-$(date +%F).csv \
  | tee summary-<product>-$(date +%F).txt
```

Each run prints a provenance header — date, content root, content SHA, product
and the exact build command — and asserts that its histograms sum to the row
count and that the CSV line count matches.

Note that `build_product` begins with `rm -rf build/*`, so each product build
destroys the previous one. Measure immediately after each build; products
cannot be built as a batch and measured afterwards.

## Subject tools

ComplianceAsCode / scap-security-guide (OpenSCAP), ansible-lockdown,
CIS-CAT, cloud vendor hardened images.
