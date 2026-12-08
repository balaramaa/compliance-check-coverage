# III. Methodology

## A. Subject system and version

All measurements were taken against ComplianceAsCode/content, the upstream
project that Red Hat packages and distributes as `scap-security-guide`. A
single checkout was used throughout, at commit
`63db46f86de52486c7ca2cd430d478ce9c17e918`. The instrument records the commit
SHA of the content root in each run's provenance header, so every result
reported here is traceable to that revision.

Four products were measured: `fedora`, `rhel9`, `rhel10` (built 2026-12-01)
and `ubuntu2404` (built 2026-12-03). All four were built from the same
checkout. `ubuntu2404` was measured a second time on 2026-12-04 at
`d8ea2dafcfd02961e0d509608974ed0602eaf3e4`, after a defect the first
measurement exposed had been fixed upstream; that re-measurement is reported in
Section III-J.

## B. Why measurement reads build artifacts rather than source

Test scenarios in ComplianceAsCode reach a product by two distinct paths, and
only one of them is visible in the source tree.

A rule may carry *local* scenarios, held in `tests/` beneath its own rule
directory. It may additionally, or instead, inherit *templated* scenarios from
a shared template under `shared/templates/<template>/tests/`. Templated
scenarios are not materialised anywhere in source for a given rule: they are
rendered at build time from the template, with the rule's parameters
substituted.

Both kinds are then subject to applicability filtering. Each scenario may
declare a `# platform` line, which `ssg.utils.is_applicable_for_product()`
resolves against the product being built; scenarios that do not apply are not
written to the output tree. Templated scenarios are additionally subject to
per-rule selection through `tests/test_config.yml`.

The consequence is that the set of scenarios that will actually execute for a
given product exists only after a build. Measuring the source tree would miss
templated scenarios entirely and would ignore platform filtering, overstating
coverage in the first case and in the second. We therefore measure
`build/<product>/{profiles,rules,tests}` — the rendered artifacts — rather than
the source tree or the published datastream.

The datastream is not a viable measurement target for a separate reason,
developed in Section II-C: it carries no representation of test coverage at all.

## C. Build configuration and its constraints

Scenario rendering is not part of a default build. `CMakeLists.txt:70` declares

```cmake
option(SSG_BUILT_TESTS_ENABLED "If enabled, Automatus tests will be built" FALSE)
```

so measurement requires an explicit opt-in:

```
./build_product <product> --render-test-scenarios
```

This has a direct bearing on interpretation. The artifact we measure is not the
artifact a default build produces, and is not what downstream consumers of
`scap-security-guide` receive. The coverage information exists only in a
configuration that must be deliberately requested.

Two further properties of the build constrained the measurement procedure.

First, `build_product:472` executes `rm -rf build/*`. Each product build
therefore destroys the previous product's artifacts. Measurement must be run
immediately after each build, before the next begins; the four products could
not be built and then measured as a batch. This is why results carry per-product
build dates.

Second, `build_tests.py` emits applicability decisions through the standard
logging module at warning level, but its `--log-level` argument defaults to
`ERROR`, and the invocation at `cmake/SSGCommon.cmake:797` does not override it.
Scenarios dropped by platform filtering are therefore discarded silently in a
normal build. No diagnostic distinguishes a rule for which no scenario was ever
written from a rule whose scenarios were written and then filtered out. This
absence is itself part of what the instrument must reconstruct.

## D. The denominator: rules under test

A coverage figure requires a defensible denominator. We define it as *the rules
selected by at least one profile shipped for that product* — the union over
profiles, counted once per rule.

The instrument reads every `build/<product>/profiles/*.profile`, which the build
emits as JSON, and collects each entry of `selections`. Two cases are handled
explicitly:

- entries containing `=` are variable assignments, not rule selections, and are
  skipped;
- entries beginning with `!` are negated selections. None were encountered in
  any product measured. Rather than silently tolerating them, the instrument
  aborts if one appears, since a negation would change the meaning of the
  denominator and should not be absorbed by a default.

We chose the profile union rather than the full rule inventory because a rule no
profile selects is never evaluated on any system, and its test coverage is
therefore not a property of the shipped product. We chose it rather than a
single profile because coverage would then be a statement about that profile and
not about the product.

The denominator was verified independently. For `rhel10` the instrument reports
1,076 selected rules; counting `Rule` elements in the product's XCCDF Benchmark
yields the same figure, confirming that the profile union and the benchmark's
rule inventory agree.

## E. Identifying rendered scenarios

Scenario files are identified by suffix. We take the definition from the build
system itself rather than adopting a convention of our own —
`build-scripts/build_tests.py:56`:

```python
def _is_test_file(filename: str) -> bool:
    return filename.endswith(('.pass.sh', '.fail.sh', '.notapplicable.sh'))
```

For each selected rule the instrument counts files in
`build/<product>/tests/<rule_id>/` by suffix, yielding `n_pass`, `n_fail`,
`n_notapplicable` and `n_other_files`. Counting is non-recursive.

Two entries in the tests directory are excluded from the rule set, by predicate
rather than by name list: any entry that is not a directory, and the `shared`
directory, which holds helper functions rather than a rule's scenarios. Both
exclusions are reported in each run's output so that the denominator can be
audited.

Available-but-unrendered scenarios are counted from two sources, to support the
cause attribution in Section III-H. Local scenarios are counted in the rule's
source `tests/` directory, located through the `definition_location` field of
`build/<product>/rules/<rule_id>.json`. Templated scenarios are counted once per
template in `shared/templates/<template>/tests/`. Only directories under
`shared/templates` are treated as templates: that directory also holds loose
files, such as `extra_ovals.yml`, which are not templates and must not be
counted as shipping zero scenarios.

## F. The coverage predicate

We treat a rule as covered on a product if at least one `.fail.sh` scenario was
rendered for it.

The asymmetry is deliberate. A `.pass.sh` scenario configures a system into a
compliant state and asserts that the check passes. It establishes that the check
does not fire spuriously. It cannot establish that the check detects a
violation, because no violation is ever created. A check that unconditionally
returns `pass` satisfies every `.pass.sh` scenario ever written for it.

Only a `.fail.sh` scenario configures the non-compliant state and asserts that
the check reports it. Negative evidence is therefore the minimum that
distinguishes a check which detects what it claims to detect from one that has
merely never been contradicted. `.notapplicable.sh` scenarios assert correct
behaviour where the rule does not apply, and likewise establish no detection
property.

This predicate measures the *presence* of negative evidence, not its adequacy.
A rule with one `.fail.sh` is counted as covered even if that scenario exercises
only one of several non-compliant states. The figures we report are therefore an
upper bound on coverage.

## G. Classification

Every selected rule receives exactly one of seven statuses. The branch order is
significant and is given here in the order evaluated:

| Status | Condition |
| --- | --- |
| `tested_with_negative` | at least one `.fail.sh` rendered |
| `positive_only` | no `.fail.sh`, at least one `.pass.sh` |
| `notapplicable_only` | neither, at least one `.notapplicable.sh` |
| `scenarios_disabled_by_config` | no scenarios rendered; template scenarios exist and `test_config.yml` restricts |
| `scenarios_all_filtered` | no scenarios rendered; scenarios exist in source or template |
| `no_scenarios_anywhere` | no scenarios rendered, none exist, no rendered directory |
| `anomaly_unexplained` | no scenarios rendered, none exist, but a rendered directory does |

The ordering of the last three branches carries the one subtlety worth stating.
Availability (`n_source`, `n_template`) is tested *before* the existence of a
rendered directory. A rule can have a rendered directory that contains only a
non-scenario helper file; were the directory checked first, such a rule would be
classified as an anomaly, masking the fact that its scenarios exist elsewhere
and none applied to this product.

`anomaly_unexplained` is a deliberate residual category. It is not an expected
outcome: it denotes a rule for which the build produced an output directory
although the instrument can account for no scenario that should have been
written there. Across `fedora`, `rhel9` and `rhel10` the category was empty. On
`ubuntu2404` it contained exactly one rule, and that rule is the subject of
Section III-J.

## H. Cause attribution

Where a rule lacks negative evidence, the instrument assigns one of five causes,
distinguishing *why* it is absent:

| Cause | Condition |
| --- | --- |
| `has_negative_evidence` | at least one `.fail.sh` |
| `never_authored` | no scenario exists in source or template |
| `config_restricted` | fewer scenarios rendered than available, and `test_config.yml` restricts |
| `platform_filtered` | fewer scenarios rendered than available, no configuration restriction |
| `no_negative_authored` | all available scenarios rendered; none is a `.fail.sh` |

Let `available = n_source + n_template` and
`rendered = n_pass + n_fail + n_notapplicable`. Where `available > rendered`,
something removed scenarios between authoring and output, and the two
mechanisms are distinguished by whether the rule's `test_config.yml` restricts
selection.

Restriction semantics are taken from `ssg.utils.select_templated_tests()`
(`ssg/utils.py:963`), which applies `deny_templated_scenarios` first and then,
if `allow_templated_scenarios` is non-empty, keeps only scenarios named in it.
A consequence worth making explicit: an allow-list naming anything that matches
no scenario disables *every* templated scenario for that rule. The idiom
`allow_templated_scenarios: [none]` appears in the corpus and has exactly this
effect.

The distinction matters because the two causes have different remedies and
different severities. `platform_filtered` means scenarios exist but were judged
inapplicable to this product — which may be correct, or may be an unmaintained
platform line. `config_restricted` means a per-rule decision removed them, which
is a deliberate act by a contributor and recoverable by revisiting that
decision.

## I. Cross-product analysis

Per-product results were joined on `rule_id` to distinguish rules that lack
negative evidence everywhere from rules covered on one product and not on
another. The second class is the more informative: it identifies cases where a
`.fail.sh` exists and executes somewhere, but does not reach a product on which
the rule is nonetheless selected and shipped.

A rule in this class is not untested in the abstract. It is untested on a system
whose compliance report will nevertheless assert its result.

## J. Instrument self-checks and external validation

The instrument asserts four invariants at runtime rather than relying on
inspection of its output:

1. the status histogram sums to the row count;
2. the cause histogram sums to the row count;
3. every observed status and cause value is a member of its declared set, so a
   typo cannot create a silent new category;
4. the written CSV contains exactly one header line plus one line per row.

Each run prints a provenance header — date, content root, content SHA, product,
and the exact build command — so that a result cannot be separated from the
revision and configuration that produced it.

The instrument was additionally validated externally. On `ubuntu2404` it
produced the single `anomaly_unexplained` row observed across all four products.
Investigation showed the rule's two scenarios were named with an underscore
rather than the dot the convention requires, so `_is_test_file()` did not
recognise them and they had never executed on any product. The defect was
confirmed by building `sle15`, where the rule is selected through
`products/sle15/controls/stig_sle15.yml`, before and after renaming the files,
and was reported upstream and accepted (ComplianceAsCode/content PR #15441). That a residual category constructed to
hold unexplained cases in fact held a real and previously unreported defect is
evidence that the classification is discriminating rather than merely
exhaustive.

Re-measuring `ubuntu2404` after the fix was merged closes the loop. Between
`63db46f8` and `d8ea2dafc` exactly one rule changes classification and no other
row moves:

| | `63db46f8` | `d8ea2dafc` |
| --- | --- | --- |
| rules selected | 648 | 648 |
| rendered test directories | 627 | 626 |
| `n_other_files` | 90 | 88 |
| `tested_with_negative` | 616 | 616 |
| `scenarios_all_filtered` | 5 | 6 |
| `anomaly_unexplained` | 1 | 0 |
| cause `platform_filtered` | 6 | 7 |

The direction of the change is worth stating precisely, because it is not an
increase in coverage on this product. The rule declares
`# platform = SUSE Linux Enterprise 12,SUSE Linux Enterprise 15`. Before the
fix its two files were not recognised as scenarios, and `_process_local_tests`
writes non-scenario files to the output tree *before* evaluating applicability,
so both were delivered to `ubuntu2404` despite a platform line that excludes it.
After the rename they are recognised as scenarios, the applicability check
therefore applies, and they are correctly withheld — hence one fewer rendered
directory and two fewer stray files. The scenarios that begin executing as a
result do so on `sle12` and `sle15`, where the rule is selected and the platform
line admits it.

Measuring `sle15` across the same two revisions shows the other half. There the
rule is selected and the platform line admits the product, so the fix does not
withhold the scenarios but causes them to execute for the first time:

| | `63db46f8` | `d8ea2dafc` |
| --- | --- | --- |
| rules selected | 930 | 930 |
| `n_pass` | 2,596 | 2,597 |
| `n_fail` | 3,056 | 3,057 |
| `n_other_files` | 182 | 180 |
| `tested_with_negative` | 813 | 814 |
| `anomaly_unexplained` | 1 | 0 |
| cause `never_authored` | 60 | 59 |

A single defect thus produced two distinct faults: two scenarios that never
executed on the products they were written for, and two files delivered to a
product whose platform line excluded it. That 647 of 648 rows on `ubuntu2404`,
and 929 of 930 on `sle15`, are identical across the two revisions is itself
evidence that the instrument isolates the change rather than responding to
incidental build variation.

The mechanism by which the defect became visible is worth stating, because it
is a property of the classification rather than of the residual category. Before
the fix, the rule was assigned status `anomaly_unexplained` and cause
`never_authored`. These are produced by independent procedures (Sections III-G
and III-H) and they contradicted each other. The cause was correct: under the
project's own definition of a scenario file, none existed, because
`_is_test_file()` did not recognise either name. The status was also correct: the
build had nevertheless produced an output directory for the rule. No consistent
state of the repository satisfies both. The contradiction is therefore not a gap
in the taxonomy but a signature — it can arise only where a file is a test
scenario in intent and not in form, which is precisely the defect.

A classification that merely terminated in a catch-all would have recorded the
rule as unexplained and said nothing further. That two independently computed
labels disagreed is what localised the fault to the filename.

## K. Threats to validity

**Construct.** Our coverage predicate is the presence of at least one `.fail.sh`
scenario. This measures whether negative evidence exists, not whether it is
sufficient, nor whether the scenario passes when executed. We do not execute
scenarios. A rule counted as covered may have inadequate negative evidence, so
reported coverage is an upper bound.

**Internal.** Availability counts rely on `definition_location` in the rendered
rule JSON to locate a rule's source directory. Where that field is absent the
instrument records zero local scenarios, which could misattribute a cause as
`never_authored`. Template scenario counts are per template, not per rule
instance, and the applicability filter may reduce the effective count for a
particular rule; this affects cause attribution, not the headline coverage
figure, which is derived from rendered output alone.

**External.** Four products at one revision. Coverage is a property of a product
at a point in time, and the figures reported should not be read as
characterising the project generally or at other revisions. The measurement
procedure, however, is revision-independent: the instrument takes a content root
and a product identifier, and reproduces on any checkout.

**Reproducibility.** The instrument, the four per-product CSVs and the
corresponding summary outputs are available at
`github.com/balaramaa/compliance-check-coverage`.
