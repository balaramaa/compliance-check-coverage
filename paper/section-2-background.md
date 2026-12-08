# II. Background and Related Work

All structural figures in this section are taken at content revision
`63db46f8`, the revision measured throughout.

## A. Automated compliance assessment

Regulatory and contractual regimes — HIPAA, PCI-DSS, the US Defense
Department's STIGs, the CIS Benchmarks, ANSSI's hardening guides — specify
configuration requirements for operating systems. Demonstrating conformance by
inspection does not scale, so the requirements are expressed in machine-readable
form and evaluated by a scanner.

The Security Content Automation Protocol (SCAP) is the NIST specification suite
that standardises this. The project under study emits SCAP 1.3 datastreams,
specified in NIST SP 800-126 Rev. 3 and its annex SP 800-126A; the build
validates its output against that version (`cmake/SSGCommon.cmake:1051`). SCAP
1.4 was published in June 2026, but 1.3 remains the effective version.

Two SCAP components matter here. XCCDF 1.2 [NISTIR 7275r4] expresses a
*benchmark*: a set of `Rule` elements, each with a title, rationale, severity
and references, grouped into *profiles* that select a subset for a particular
regime. OVAL expresses the *check* a rule performs — the machine state to
interrogate and the condition that constitutes compliance. A scanner such as
OpenSCAP reads a *datastream* bundling both, evaluates each selected rule
against the running system, and emits a per-rule verdict of pass, fail,
notapplicable or error.

The verdict is the artifact that carries authority. It is filed with auditors,
drives remediation and, on large estates, is the only representation of the
underlying check that anyone sees.

## B. ComplianceAsCode

ComplianceAsCode/content is the open-source project that produces this content
for Linux. Red Hat packages and distributes it as `scap-security-guide`, and it
is the reference implementation in its domain. At `63db46f8` it holds 2,554
rules under `linux_os/` and `applications/`, and builds 42 products.

Four concepts structure the content.

**Rules.** A rule is a directory containing `rule.yml` — title, description,
rationale, severity, identifiers and references — alongside the check logic and
any remediation. A rule is a reusable definition, not a product-specific one;
the same rule may be built into many products.

**Profiles.** A profile selects rules for a regime. The project ships 337
profile definitions under `products/`. A product typically ships between a
handful and two dozen: `rhel10`, for example, ships 21, including `cis`,
`cis_server_l1`, `stig`, `hipaa`, `pci-dss`, `ospp` and four ANSSI levels.
Profiles overlap heavily, and a rule may be selected by many or by one.

**Controls.** For regimes whose published structure is itself normative, the
project records the mapping separately under `controls/`, in 57 files such as
`cis_rhel9.yml` and `cis_debian12.yml`. A control entry names the regime's own
identifier, its applicable levels, and the project rules that implement it. The
distinction between a control's `rules:` key and its `related_rules:` key is
load-bearing: only the former causes a rule to be selected into the compiled
profile.

**Templates.** Where many rules differ only in parameters — a package name, a
mount option, a sysctl setting — the project generates them from one of 65
templates under `shared/templates/`. A template supplies the check logic, the
remediation and, where the template provides them, the test scenarios, with the
rule's parameters substituted at build time.

A build (`./build_product <product>`) resolves profiles, instantiates templates,
filters by product applicability, and emits a datastream together with
intermediate artifacts under `build/<product>/`.

## C. Test scenarios and the test harness

The project validates its checks with executable *test scenarios*: shell scripts
that place a system into a known state and assert the verdict the check should
return. The suffix carries the assertion, and the build system takes this
definition from `build-scripts/build_tests.py`:

```python
def _is_test_file(filename: str) -> bool:
    return filename.endswith(('.pass.sh', '.fail.sh', '.notapplicable.sh'))
```

A `.pass.sh` configures compliance and asserts a pass. A `.fail.sh` configures
the violation and asserts a fail. A `.notapplicable.sh` asserts correct
behaviour where the rule does not apply. Scenarios are executed by Automatus
(`tests/automatus.py`), which provisions a container or virtual machine, applies
each scenario, runs the scanner and compares the verdict to the one the
scenario's suffix asserts.

At `63db46f8` the source tree holds 1,751 `.pass.sh`, 2,260 `.fail.sh` and 7
`.notapplicable.sh` scenarios. Negative scenarios therefore outnumber positive
ones in the corpus as authored, which is worth stating because it forecloses the
simplest explanation of the gaps we report: the project does not
under-author negative scenarios as a general matter. 1,232 of the 2,554 rules —
48% — carry a local `tests/` directory at all; the remainder rely on templated
scenarios or have none.

Two properties of this infrastructure shape what can be measured, and both are
developed in Section III.

First, scenario rendering is not part of a default build. `CMakeLists.txt`
declares `SSG_BUILT_TESTS_ENABLED` as `FALSE`, so scenarios reach the output
tree only when a build is invoked with `--render-test-scenarios`. The
datastream a downstream consumer installs carries no representation of test
coverage, and cannot: XCCDF has no element for it.

Second, a scenario may carry a `# platform` declaration, resolved at build time
against the product. Scenarios that do not apply are not written. The applicable
set for a product therefore exists only after a build, and is not derivable from
the source tree.

## D. Related work

**Scanner evaluation.** The closest prior work evaluates whether configuration
scanners detect misconfigurations. Eom et al. construct a Kubernetes benchmark
of 4,109 manifests and 144 shell scripts covering 281 unique misconfigurations,
and measure the recall of ten scanners [ISSTA 2026]. Krieger et al. compare
eight Kubernetes hardening guidelines, distil 79 recommendations, and evaluate
ten static scanners on detection coverage and score consistency using 241
manifests, each carrying one injected violation [arXiv 2026].

Both construct external ground truth and test tools against it. The unit of
analysis is the scanner. Our unit is the rule, and our question is whether the
*content* carries evidence that its own checks detect violations — a property of
the artifact being consumed rather than of the tool consuming it.

The approaches are also differently bounded. Hand-built ground truth costs one
artifact per misconfiguration: 4,109 manifests for 281 conditions. The corpus
studied here selects between 648 and 1,544 rules per product, with 1,829
distinct rules across four products. Reading the evidence the build already
produces scales where constructing ground truth does not, at the cost of
measuring whether validating evidence exists rather than whether the check is
correct. The two are complementary: ours identifies where correctness has never
been demonstrated, and theirs could then be applied to those rules specifically.

**Security configuration automation.** Stöckle et al. automate the
implementation of Windows security-configuration guides, reporting 83% of rules
implemented without manual effort and at least 97% implementation accuracy
across 12 guides and 2,014 rules [ASE 2020]. Their unit is also the rule, but
for remediation rather than checking, and they state the boundary explicitly:
"the checking functionality is not in the focus of this paper, since SCAP
already covers it."

That sentence is the assumption this paper examines. SCAP standardises how a
check is expressed and evaluated. It does not establish that any particular
check detects the condition it describes, and it provides no mechanism by which
a consumer could tell.

**Empirical study of the same project.** Ruohonen, Tuli and Morita present the
closest prior work: an exploratory case study of ComplianceAsCode examining a
little over 1,500 unique rules across 14 Linux releases from five vendors [arXiv
2603.01520, 2026]. They ask whether rule and guide counts differ statistically
across vendors and release histories, how similar rules are to one another,
which security controls the rules reference, and how well the rules map to the
essential cybersecurity requirements of the EU Cyber Resilience Act.

Two differences separate that study from this one, and both are worth stating
because a reader could otherwise take the papers to be measuring the same thing.

The first is the meaning of *coverage*. In their study it denotes counts:
guides and unique rules per release, and, for controls, how many rules
reference each control and how many products and vendors use it. In ours it
denotes whether a shipped rule has been exercised against the condition it
detects. The two are orthogonal. A product with a broad rule inventory may have
thin test coverage, and Section IV-D shows the latter varying by profile within
a single product.

The second is methodological, and it bears on why this measurement had not been
made. Ruohonen et al. retrieve their dataset from the project's published guides
index — the rendered HTML documentation of each release. As Section II-C
establishes, no published artifact of this project carries test information:
scenario rendering is disabled by default, XCCDF has no element for test
coverage, and the applicable scenario set for a product exists only after a
build invoked with `--render-test-scenarios`. A study drawing on published
output is therefore structurally unable to reach the question we ask, however
broad its scope. Answering it requires building the products.

**Reuse of the content as a test corpus.** A separate line of work consumes
ComplianceAsCode rather than studying it. Holanda Rusu et al., at the Swiss
National Supercomputing Centre, port the project's checks into ReFrame, a
regression-testing framework already adopted there, producing over 1,200
security compliance checks covering DISA STIG, ANSSI BP-28-enhanced and CSCS
internal policy, together with a custom OSCAP-like report generator [CUG 2025].
Their direction is the inverse of ours: they treat the content as a source of
tests for systems, where we ask what tests the content carries for itself.

**Testing security-configuration guides.** Stöckle et al. address guide testing
directly in an industrial setting. Their Scapolite work describes centrally
maintained security-configuration guides at Siemens carrying machine-readable
information for both implementation and validation of each configuration step,
and argues that "rigorous testing of security-configuration guides and automated
mechanisms for their implementation and validation are necessary since erroneous
implementations or checks of hardening guides may severely impact systems'
security and functionality" [arXiv 2209.08824]. A later paper identifies
configuration rules that break system functionality [AST 2023].

That work establishes the need and builds organisational process around it. It
does not measure, for an existing public corpus, how much of it has in fact been
validated — which is the gap this paper addresses. Ruohonen et al. make a
related observation about the field: academic hardening research "seems to be
about using existing hardening benchmarks, standards, and guidelines instead of
the benchmarks, standards, and guidelines themselves."

**Infrastructure-as-code quality.** A broader literature examines defects and
security smells in infrastructure-as-code artifacts [Rahman et al.; GLITCH].
That work treats configuration code as the object of study and asks whether it
is well-formed. We take compliance content as the object and ask whether its
validating evidence exists and is visible — a question about the project's test
corpus rather than about the quality of the configuration it describes.

To our knowledge no prior work measures test coverage of compliance content, in
this project or any comparable one.
