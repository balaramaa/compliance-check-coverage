# I. Introduction

An organisation subject to HIPAA, PCI-DSS or a government hardening mandate
demonstrates compliance by scanning its systems and filing the result. The scan
is automated: a scanner reads a published content bundle, evaluates several
hundred checks against the machine, and emits a per-rule verdict. Auditors
accept those verdicts. Remediation is driven from them. On large estates nobody
reads the underlying checks; the report is the artifact that carries authority.

That authority rests on a chain of assumptions, and one link in it has not been
examined. The scanner must evaluate the check correctly, and prior work has
studied that question. But the check must also *detect what it claims to
detect*, and whether the content project has ever demonstrated that is a
separate matter — one that belongs to the content, not the scanner.

The distinction turns on an asymmetry in what a test can establish. Compliance
content in ComplianceAsCode, the upstream project Red Hat distributes as
`scap-security-guide`, ships with executable test scenarios of three kinds. A
`.pass.sh` scenario configures a system into a compliant state and asserts that
the check passes. A `.fail.sh` scenario configures the violation and asserts
that the check reports it. A `.notapplicable.sh` asserts correct behaviour where
the rule does not apply.

Only the second kind establishes detection. A check that unconditionally returns
`pass` satisfies every `.pass.sh` scenario ever written for it, and would be
indistinguishable, under positive testing alone, from a check that works. A rule
with passing tests and no failing test has been shown not to fire spuriously. It
has not been shown to fire at all.

No published artifact records which rules have been exercised this way. The SCAP
datastream a consumer receives carries no representation of test coverage. The
scenarios themselves are not part of a default build: rendering them requires an
explicit flag that downstream consumers do not set. An organisation filing a
compliance report cannot determine, from anything it has been given, whether the
checks behind it have ever been run against the conditions they exist to detect.

The research literature has largely treated the question as closed. Work on
automating security-configuration guides states the assumption directly:
Stöckle et al. write that "the checking functionality is not in the focus of
this paper, since SCAP already covers it" [ASE 2020]. Studies of configuration
scanners — Eom et al. on Kubernetes misconfiguration detection [ISSTA 2026], Krieger
et al. on scanner comparison [arXiv 2026] — construct external ground truth and measure
scanner recall against it. That approach answers a different question and does
not scale to this one: 281 misconfigurations required 4,109 hand-built
manifests, against 1,076 to 1,544 rules per product in the corpus studied here.

**This paper measures the question that assumption leaves open.** We define
test-scenario coverage for compliance content, build an instrument that computes
it from the artifacts the project's own build already produces, and report the
first such measurement across four products of ComplianceAsCode at a single
revision.

Measuring build artifacts rather than source is essential and not incidental.
Scenarios reach a product by two paths — local scenarios under the rule, and
templated scenarios rendered at build time — and both are then subject to
applicability filtering that the source tree does not express. The set of
scenarios that will actually execute for a product exists only after a build.

## Research questions

We ask four questions of the four products measured.

**RQ1.** What proportion of the rules a product ships carry negative test
evidence?

**RQ2.** Where such evidence is absent, what accounts for its absence?

**RQ3.** Is the same rule covered consistently across the products that ship
it?

**RQ4.** Does coverage vary with how widely a rule is selected, or with its
membership of a widely audited profile?

RQ1 establishes the magnitude. RQ2 distinguishes rules for which no scenario
was ever written from rules whose scenarios exist and do not reach the product,
which differ in what it would cost to address them. RQ3 isolates the cases where
a scenario demonstrably runs somewhere and does not run on a product that ships
the same rule. RQ4 asks whether the gaps fall evenly across the corpus. We
posed it expecting to contrast CIS content against the rest; the two candidate
explanations turned out to be confounded, and separating what could be
separated is the part of this work we did not anticipate.

## Findings

Across `fedora`, `rhel9`, `rhel10` and `ubuntu2404`, 418 of 4,373
profile-selected product-rule pairs ship without any negative test evidence:
9.6% overall, ranging from 4.9% on `ubuntu2404` to 13.6% on `fedora`. Coverage
is a property of a product rather than of the project, and a single
project-level figure would describe none of the four.

Seven in ten of those rules have no scenario authored anywhere. The remainder
have scenarios that exist and do not reach the product. Thirty-nine arise from
explicit per-rule configuration, and in 23 of those — eight distinct rules, each
deny-listed on every product that ships it — the configuration names the
`.fail.sh` scenarios by filename. Those scenarios would put the system into the
insecure state the rule exists to prevent, and for six of the eight that means
removing a package the test harness depends on, the scanner among them. The
restriction resolves a real conflict between exercising a check and keeping the test environment viable. It resolves it silently, and no shipped
artifact records that those rules carry positive evidence only.

Joining across products, 1,598 of 1,829 distinct rules are covered everywhere
they are selected, 193 nowhere, and 38 on some products but not others. The last
class is the most consequential: a `.fail.sh` exists and runs somewhere, while
the rule is shipped on a product where it never runs. Forty-two of the 44 such
occurrences are platform filtering, concentrated in PAM and audit-dispatch
rules, and consistent with platform declarations that were correct when written
and not revisited as products were added. The build emits no diagnostic when
this occurs.

The strongest regularity is that coverage tracks how widely a rule is selected.
Pooled across products, 18.5% of rules selected by a single profile lack
negative evidence, falling monotonically to 2.7% for rules selected by six or
more. Singly-selected rules are 35% of the population and 68% of the gaps.

A raw comparison of CIS against non-CIS rules appears to show a three- to
ninefold advantage, but the two groups are confounded: CIS profiles are
numerous and overlapping, so a CIS rule is rarely singly selected while a
non-CIS rule usually is — on `fedora`, 622 of 664 non-CIS rules are selected by
one profile alone. Holding breadth at three profiles or more, the CIS advantage
falls to 2.7×. Something survives, and this design cannot say what. An
organisation scanning against a narrow or bespoke profile nonetheless draws on
a materially less validated population than one scanning against a widely
shared profile, and nothing distinguishes the two in anything it receives.

We emphasise what these figures do not say. ComplianceAsCode is the reference
implementation in its domain, and roughly ninety per cent of shipped rules do
carry negative evidence. The finding is not that the content is untested. It is
that the untested remainder is invisible to the people relying on it, and that
its distribution is structured — by subsystem, by product, and by whether a
profile is externally audited — rather than random.

## Contributions

1. **An operational definition** of test-scenario coverage for compliance
   content, with a denominator defensible against an independent count of the
   product's own benchmark, and a coverage predicate justified by what each
   scenario kind can establish (Sections III-D, III-F).
2. **An instrument** that computes coverage and attributes its absence to one of
   four causes, reading rendered build artifacts, asserting four invariants at
   runtime, and reproducing from a content root and a product identifier
   (Sections III-E to III-H).
3. **The first measurement** of negative-test coverage in ComplianceAsCode,
   across four products at one revision, with per-product, per-profile and
   cross-product results (Section IV).
4. **A finding that coverage tracks profile breadth**, monotonically from
   18.5% of singly-selected rules lacking negative evidence to 2.7% of rules
   selected by six or more profiles, together with evidence that the apparent
   CIS advantage is largely this effect under another name (Section IV-D).
5. **External validation by defect discovery.** The instrument's residual
   category, constructed to hold cases the classification could not explain,
   held exactly one rule across four products. That rule's two scenarios had
   been named with an underscore where the convention requires a full stop, so
   the build had never recognised them as tests and they had never executed on
   any product since the rule was created. The defect was reported upstream,
   accepted and merged (ComplianceAsCode/content PR #15441), and the fix was
   confirmed by re-measurement (Section III-J).

Section II gives background on SCAP content and the project's test
infrastructure. Section III develops the measurement. Section IV reports
results. Section V discusses implications and Section VI concludes.
