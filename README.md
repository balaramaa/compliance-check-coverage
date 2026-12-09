# compliance-check-coverage

Measuring whether compliance content carries evidence that its own checks
detect the conditions they describe.

A compliance scan emits a verdict for each rule, and auditors accept those
verdicts. Whether the check behind a verdict can report a violation is a
property of the content, not of the scanner. This project measures it.

The distinction is an asymmetry in what a test establishes. A `.pass.sh`
scenario configures a compliant system and asserts a pass; a check that
unconditionally returns `pass` satisfies every such scenario ever written for
it. Only a `.fail.sh` scenario configures the violation and asserts that the
check reports it. A rule counts as covered here if the build rendered at least
one `.fail.sh` for it.

## Paper

The measurement is written up and submitted to *Empirical Software
Engineering* (December 2026): "Negative Test Evidence in Compliance Content: A
Measurement of ComplianceAsCode." Sources are under `paper/`; `paper/tex/`
builds the manuscript.

## Results

Per-product test-scenario coverage in ComplianceAsCode/content at commit
`63db46f8`.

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
that explicitly requests it, and no artifact a downstream consumer installs
carries it at all.

## Scope

Four products of one project at one revision, plus `sle15` measured across two
revisions to confirm the fix below. Coverage is a property of a product at a
point in time; these figures should not be read as characterising the project
generally or at other revisions. The procedure is revision-independent — the
instrument takes a content root and a product identifier and reproduces on any
checkout.

## Files

| | |
| --- | --- |
| `phase-a/measure_coverage.py` | the instrument |
| `phase-a/coverage-<product>-<date>.csv` | per-rule results, one row per selected rule |
| `phase-a/summary-<product>-<date>.txt` | run output: per-profile and cause breakdowns |
| `paper/analysis/*.py` | scripts reproducing every figure and table in the paper |
| `paper/section-3-methodology.md` | methodology in full |
| `phase0-2026-11-27/` | proof of concept |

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

All four merged to the project's main branch and assigned to the 0.1.84 milestone.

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
