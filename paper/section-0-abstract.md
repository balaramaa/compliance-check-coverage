# Abstract

**Context.** Organisations demonstrate regulatory compliance by scanning systems
against published security content and filing the resulting per-rule verdicts.
Those verdicts carry audit authority. Whether the checks behind them detect the
conditions they describe is assumed rather than displayed: the content a
consumer installs carries no record of which checks have been validated, and
prior work has treated check correctness as settled by standardisation.

**Objective.** We measure test-scenario coverage of compliance content. For
every rule a product ships, we ask whether the project's own test suite contains
a scenario that places a system into the non-compliant state and asserts that
the check reports it. Positive scenarios cannot establish this: a check that
unconditionally returns `pass` satisfies every positive scenario ever written
for it.

**Method.** We define the denominator as the union of rules selected by a
product's shipped profiles, verified against an independent count of the
product's own XCCDF benchmark, and treat a rule as covered if at least one
`.fail.sh` scenario is rendered for it. Measurement reads build artifacts rather
than source, because scenarios reach a product through template instantiation
and platform filtering that the source tree does not express. Where coverage is
absent the instrument attributes it to one of four causes. We measured four
products of ComplianceAsCode/content — the upstream of Red Hat's
`scap-security-guide` — at a single revision.

**Results.** Of 4,373 profile-selected product-rule pairs, 418 (9.6%) ship
without negative test evidence, ranging from 4.9% to 13.6% by product. Seven in
ten have no scenario authored anywhere; the remainder have scenarios that exist
and do not reach the product. Thirty-nine arise from explicit per-rule
configuration, and in 23 of those — eight distinct rules, each deny-listed on
every product shipping it — the configuration names the `.fail.sh` files by
filename. These are scenarios that would put the system into a state a test
environment should not enter: for six of the eight, removing a package the
harness depends on, the scanner among them. Across products, 193 of 1,829
distinct rules are covered nowhere and 38 are covered on some products but not
others, the latter almost entirely platform filtering. Gaps concentrate by
subsystem: 43 of the 193 belong to the audit configuration family, all within
one source directory, though every one of them is also singly selected. The strongest
regularity is that coverage tracks how widely a rule is selected: 18.5% of
singly-selected rules lack negative evidence, falling monotonically to 2.7% for
rules selected by six or more profiles. A raw CIS-versus-rest comparison
appears to show a three- to ninefold advantage, but the two are confounded, and
holding breadth constant reduces it to 2.7×.

**Conclusion.** Roughly one rule in ten ships without evidence distinguishing a
check that works from one that has never been contradicted, the gap is
structured rather than random, and no artifact a consumer receives makes any of
it visible. The last of these is nearly free to fix. The instrument's residual
category, constructed to hold cases the classification could not account for,
held exactly one rule across four products: its two scenarios had been named
with an underscore where the convention requires a full stop, so the build had
never recognised them as tests and they had not executed in the five and a half
years since they were written. The correction was reported and merged upstream.

**Keywords.** security compliance, SCAP, test coverage, configuration
hardening, empirical software engineering, CIS Benchmarks
