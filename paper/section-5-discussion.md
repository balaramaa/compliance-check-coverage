# V. Discussion

## A. What a compliance report warrants

A scan result asserts a verdict for each selected rule. Our measurement
establishes that, for between 4.9% and 13.6% of the rules a product ships,
nothing in the project's own test corpus demonstrates that the check behind that
verdict can report a violation. For those rules a `pass` is consistent with two
distinct states of the world: the system is compliant, or the check does not
detect non-compliance. Nothing the consumer receives distinguishes them.

This does not mean those checks are wrong. Most are presumably correct; they
were written by domain experts and reviewed. The claim is narrower and, we
think, more useful: for those rules the project has not *demonstrated*
correctness by the mechanism it uses everywhere else, and the consumer cannot
tell which rules those are.

The practical consequence falls unevenly, and Section IV-D says where. A rule
selected by six or more of a product's profiles lacks negative evidence 2.7% of
the time; a rule selected by exactly one lacks it 18.5% of the time. An
organisation scanning against a widely shared profile therefore draws on a
substantially better validated population than one scanning against a narrow or
bespoke profile, even on the same systems. Profile choice is usually made on
regulatory grounds, with no reason to suspect it also selects a different
standard of validation. It does.

## B. Where remediation effort is cheapest

The cause attribution in Section IV-B is actionable, because the three
mechanisms differ by an order of magnitude in what they cost to address.

**The 38 cross-product inconsistencies are the cheapest fix in the corpus.** For
each, a `.fail.sh` scenario already exists and already executes on at least one
product. Nothing needs to be written. What is required is a judgement about one
`# platform` line: whether the product that currently receives no scenario
should. Forty-two of the 44 occurrences are platform filtering, and they cluster
— PAM rules filtered on `rhel10` but covered on `fedora` and `rhel9`, audit
dispatch rules filtered variously. A maintainer working through the PAM cluster
alone would resolve a substantial fraction.

**The audit cluster is the largest single untested area.** Forty-three of the
193 rules covered on no product belong to it, all under one source directory and
all selected by a single profile. These require scenarios to be written, which
is real effort, but the concentration means the effort is targetable: one
contributor familiar with `auditd` configuration could address the largest
coverage gap in the project, and because the 43 are near-variants of one
requirement, a scenario written for one is close to a scenario for several.

**The 39 configuration-restricted rules need a design answer rather than
effort.** We return to them in Section V-E.

## C. The visibility gap, and what would close it

The deeper finding is not the size of the gap but its invisibility. Three
distinct mechanisms remove negative evidence, and none of them produces any
record that survives into an artifact a consumer sees.

Closing this does not require new infrastructure, and two of the three steps are
small.

**Surface platform filtering.** `build_tests.py` already emits applicability
decisions through the logging module at warning level. The information exists at
build time and is discarded, because the script's `--log-level` argument
defaults to `ERROR` and the invocation at `cmake/SSGCommon.cmake:797` does not
override it. A rule whose scenarios were all written and all filtered out
currently looks, in the build output, exactly like a rule for which nothing was
ever written. Passing a lower level at the call site distinguishes them.

**Record configuration restrictions where they are visible.** A deny-list naming
`package-removed.fail.sh` is a per-rule decision recorded in a file few people
read, with a consequence — this rule ships with positive evidence only — that no
artifact states. Emitting it as rule metadata would make the trade-off explicit
at the point where it matters.

**Report coverage as a build output.** The instrument described here takes a
content root and a product identifier and reproduces on any checkout. Running it
as part of the build would make coverage a tracked property rather than a
research finding, and would turn the regression case into a test: a rule newly
selected into a profile without negative evidence is currently indistinguishable
from any other addition. We have proposed a step in this direction upstream
(ComplianceAsCode/content issue #15437).

None of this changes what the content does. It changes what the project and its
consumers can see about it.

The cost of that invisibility is measurable in the one case we can date. The
defect of Section III-J was introduced on 10 June 2021 and corrected on
4 December 2026: 66 months, during which 28 commits touched the affected rule.
For comparison, Rahman et al. report a median lifetime of 20 months for security
smells in infrastructure-as-code scripts, with a maximum of 98 [ICSE 2019]. A
defect in the validating infrastructure survived more than three times their
median — and the comparison understates the difference in kind, because a
security smell is at least visible to a linter. Nothing in this project's build,
output or documentation would have reported the defect in question. It was found
only because something was built to look for it.

## D. Why coverage tracks profile breadth

The gradient in Table 8 is monotonic across six levels and holds pooled across
products. We offer an interpretation, while noting it is an interpretation
rather than a measurement.

A rule selected by many profiles is reached by many consumers, exercised in many
configurations, and implicated in many reports. A defect in it is more likely to
be noticed by somebody, and a contributor adding a scenario for it serves more
of the corpus for the same effort. A rule selected by one profile has none of
that. If its check silently fails to detect a violation, the result is a passing
scan, a satisfied auditor and no complaint. The signal that would prompt a
scenario to be written never arrives.

This account predicts what we observe without requiring CIS membership to do any
work: validation effort concentrates where the content is reached. CIS
membership is then a visible marker of breadth rather than a cause in itself,
which is consistent with the stratified comparison in Section IV-D, where the
CIS association shrinks but does not vanish.

What remains unexplained is that residual. Three candidate mechanisms would
produce it, and this design cannot separate them: CIS Benchmarks are externally
published and independently audited, so defects in content serving them have a
reporting path that other profiles lack; CIS rules may be older, having had
longer to accumulate scenarios; or CIS controls may simply be easier to test,
being weighted towards package presence and service state rather than
configuration semantics. Distinguishing these requires rule age and a
difficulty measure, neither of which we have.

If the breadth account is right, the mechanism is general rather than specific
to this project, and the prediction is that validation effort in any compliance
corpus will concentrate in its most widely shared content. That is testable
elsewhere, and we think it is the most portable finding here.

It also suggests the asymmetry persists rather than correcting itself. Attention
follows reach: the content selected most widely attracts the most scrutiny, and
the content selected least attracts least. Consumers cannot break that cycle by
preferring better-validated content, because, as Section V-A notes, profile
choice follows regulatory obligation rather than evidence quality. An
organisation assessed against a narrow national or sectoral profile is assessed
against it. If the gradient is to flatten, it flattens from the project's side.

## E. An open problem: checks whose violation breaks the harness

The eight rules whose `test_config.yml` names `.fail.sh` scenarios by filename —
23 product-rule pairs, since each is deny-listed on every product that ships it
— deserve to be read as an engineering problem rather than an omission.

In each case the negative scenario requires putting the system into the insecure
state the rule exists to prevent, and in these eight that state is one a test
environment should not enter.

For six of them the scenario would remove a package the harness depends on:
`package_openscap-scanner_installed`, `package_policycoreutils_installed`,
`package_openssh-server_installed`, `package_openssh-clients_installed`,
`package_audit-libs_installed` and `package_crypto-policies_installed`, each
denying `package-removed.fail.sh` and `package-installed-removed.fail.sh`.
Exercising the negative case for "is the scanner installed?" requires removing
the scanner. The scenario that would validate the check destroys the means of
running it.

The remaining two are a different difficulty with the same shape.
`package_talk-server_removed` denies `package-installed.fail.sh`: validating it
means installing an obsolete network service on the machine under test.
`service_bluetooth_disabled` denies `service_enabled.fail.sh`: validating it
means enabling a radio. Neither disables the harness, but both require
deliberately creating a condition that is undesirable in a shared test
environment for its own sake.

The project's resolution — render the positive scenario, deny the negative ones
— is defensible and may be the only practical choice within the current harness.
But it means the rules verifying that the compliance infrastructure itself is
present are precisely the rules whose checks are never exercised against their
failure condition.

The problem has a close relative in the literature. Stöckle et al. identify
*breaking rules* — rules in CIS security-configuration guides whose application
breaks at least one system functionality — and use combinatorial testing and
machine learning to find them automatically [AST 2023]. The conflict there is
between hardening a system and keeping it usable; the conflict here is between
validating a check and keeping the test environment usable. The eight rules of
this section are not breaking rules in their sense — applying them is harmless,
and it is the *scenario demonstrating the violation* that cannot safely be run.
The same structure appears at a different point in the lifecycle, and it is
suggestive that both arise in content serving the same benchmarks.

We are not aware of a general solution to the testing form of it. Possibilities
include evaluating the check from outside the system under test, snapshotting
and restoring around the destructive step, or ordering such scenarios last in a
disposable environment. Each carries costs the current harness does not pay. We
raise it because the measurement makes the problem visible and bounded: eight
rules, two kinds of difficulty, one underlying conflict.

## F. Generalisability and limits

The measurement covers four products of one project at one revision, and
Section V-G states the threats in full. Three points bear on how far the
findings travel.

The *procedure* is revision-independent and product-independent: it takes a
content root and a product identifier. The *figures* are not. Coverage is a
property of a product at a revision, and should not be read as characterising
the project generally or at other times.

We do not execute scenarios. A rule counted as covered has a `.fail.sh` that was
rendered; whether that scenario passes when run, and whether it exercises the
non-compliant states that matter, are separate questions. Reported coverage is
therefore an upper bound, and the gap between "negative evidence exists" and
"the check is correct" is exactly where the scanner-evaluation methods of Eom et
al. and Krieger et al. apply. The natural next step is to run those methods
against the rules this measurement identifies, rather than against a sample.

Finally, the structural findings — gaps concentrating by subsystem, coverage
tracking profile breadth, validation removed by configuration where the
scenario would break the harness — are mechanisms rather than magnitudes. They
are what we would expect to recur in other compliance corpora, and testing
whether they do is the obvious continuation.

## G. Threats to validity

We follow the categories conventional in this literature, pairing each threat
with what we did about it.

**Construct.** Our coverage predicate is the presence of at least one `.fail.sh`
scenario. This measures whether negative evidence exists, not whether it is
sufficient, nor whether the scenario passes when executed. We do not execute
scenarios. A rule counted as covered may have inadequate negative evidence, so
reported coverage is an upper bound. *Mitigation:* the predicate is taken from
the build system's own definition of a scenario file rather than a convention of
ours (Section III-E), and Section III-F states what the asymmetry between
positive and negative scenarios can and cannot establish.

**Conclusion.** Our figures are a census rather than a sample. The instrument
reads every rule selected by every profile each product ships, so there is no
sampling error and no inference from a subset to a population, and confidence
intervals would be meaningless. Two consequences follow. Differences between
products are differences in fact, not estimates. But the design is observational
and cannot support causal claims: Section IV-D establishes that profile breadth
and CIS membership are confounded in this corpus, and we report that rather than
attributing the association to either. *Mitigation:* interpretations are labelled
as interpretations throughout Section V, and the mechanisms we cannot separate
are named in Section V-D.

**Internal.** Availability counts rely on `definition_location` in the rendered
rule JSON to locate a rule's source directory. Where that field is absent the
instrument records zero local scenarios, which could misattribute a cause as
`never_authored`. Template scenario counts are per template, not per rule
instance, and the applicability filter may reduce the effective count for a
particular rule; this affects cause attribution, not the headline coverage
figure, which is derived from rendered output alone. *Mitigation:* the
instrument asserts four invariants at runtime (Section III-J), and headline
coverage is computed from rendered output alone so that it does not inherit this
risk.

The instrument is a counter rather than a detector, so precision and recall do
not characterise it in the way they characterise a smell or misconfiguration
analyser. It classifies files by the suffix predicate the build itself applies;
a false positive would require the build and the instrument to disagree about
what a scenario file is, which Section III-E forecloses by taking the predicate
from the build. The residual risk is the attribution error above, which affects
cause rather than coverage.

**External.** Four products at one revision. Coverage is a property of a product
at a point in time, and the figures reported should not be read as
characterising the project generally or at other revisions. *Mitigation:* the
measurement procedure is revision-independent — the instrument takes a content
root and a product identifier and reproduces on any checkout — and the four
products were chosen to span distributions with different lineages, release
cadences and profile sets.

**Reproducibility.** The instrument, the four per-product CSVs and the
corresponding summary outputs are available at
`github.com/balaramaa/compliance-check-coverage`.

# VI. Conclusion

Automated compliance assessment rests on checks whose detection behaviour is
assumed rather than displayed. We defined test-scenario coverage for compliance
content, built an instrument that computes it from the artifacts a build already
produces, and measured four products of ComplianceAsCode at a single revision.

Across 4,373 profile-selected product-rule pairs, 418 — 9.6% — ship without any
scenario that places the system in a non-compliant state and asserts that the
check reports it, ranging from 4.9% to 13.6% by product. Seven in ten of those
rules have no scenario authored anywhere; the remainder have scenarios that
exist and do not reach the product, through platform filtering or explicit
per-rule configuration. Of 1,829 distinct rules, 193 are covered on no product
that selects them and 38 on some products but not others. Gaps concentrate by
subsystem, with 43 of the 193 in one audit-rules directory, and by profile
breadth — the two not independently, since all 43 are singly selected: 18.5% of singly-selected rules lack negative evidence against 2.7% of
those selected by six profiles or more, a gradient monotonic across six levels.
A raw comparison of CIS against non-CIS rules appears to show a three- to
ninefold advantage; the two are confounded, and holding breadth constant leaves
2.7×.

The instrument's residual category, built to hold cases the classification could
not account for, held exactly one rule across four products. Its two scenarios
had been named with an underscore where the convention requires a full stop, so
the build had never recognised them as tests and they had never executed on any
product in the five and a half years since they were written. The correction was
accepted upstream.

None of this is a claim that the content is wrong. It is a claim that the
evidence distinguishing a check that works from one that has never been
contradicted is absent for roughly one rule in ten, that its absence has
structure, and that no artifact a consumer receives makes any of it visible.
Each of those is addressable, and the last is nearly free.

# VII. Declarations

**Data availability.** All data and code supporting this study are publicly
available at

`https://github.com/balaramaa/compliance-check-coverage`

The repository
contains the measurement instrument, the four per-product result files in CSV,
the corresponding summary outputs, and the analysis scripts that reproduce every
figure and table reported here. Measurements were taken against
ComplianceAsCode/content at commit `63db46f8`, with the `ubuntu2404`
re-measurement of Section III-J at commit `d8ea2daf`. Both revisions are public,
so every result is reproducible from a clean checkout. No restrictions apply.

**Generative AI use.** The author used a large language model (Anthropic Claude)
during this work: to assist in writing the measurement instrument and the
analysis scripts, to draft and revise manuscript text, and to critique claims and
surface errors in earlier drafts. The research question, the study design, the
coverage definition and the interpretation of results are the author's. All
measurements were executed by the author against the public revisions named
above; every count, table and figure in this manuscript was verified against the
instrument's output, and the author takes full responsibility for the content.

**Competing interests.** The author declares no competing interests. The author
has contributed patches to ComplianceAsCode/content, the project studied,
including the correction arising from this work (pull request #15441), and has an
open proposal to the project (issue #15437) that Section V-C cites. The author
has no financial or employment relationship with the project, with Red Hat, or
with the Center for Internet Security.

**Funding.** No funding was received for this work.

**Ethics approval.** Not applicable. This study analyses publicly available
software artifacts and involves no human participants, animals, or personal data.
