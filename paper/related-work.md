# Related work — notes

Read 3 December 2026.

## Papers read

### Eom et al., "An Empirical Study and Benchmark of Kubernetes Misconfiguration Scanners", ISSTA 2026

**What they measured.** Detection targets across ten Kubernetes scanners. Built a
benchmark of 4,109 manifests and 144 shell scripts covering 281 unique
misconfigurations. Measured scanner recall (static and dynamic) and
coverage/consistency gaps.

**Unit of analysis.** The scanner.

**Overlap with this work.** Partly. Both concern whether checks detect violations.
They construct external ground truth and test tools against it; this work reads the
project's own build artifacts to measure whether validating evidence exists and
whether a consumer can see it. Different domain (Kubernetes manifests, not OS-level
SCAP content). Their method does not scale to this question: 281 misconfigurations
required 4,109 hand-built manifests, against 1,076-1,544 controls per product across
three products here.

### Krieger et al., "A Comparison of Kubernetes Compliance Standards and Configuration Scanners", arXiv 2026

**What they measured.** Compared eight Kubernetes hardening guidelines, distilling 79
benchmark recommendations. Evaluated ten static scanners on detection coverage,
precision/recall/F1, and severity/risk score consistency. 241 manifests, each with one
injected violation.

**Unit of analysis.** The scanner, plus cross-guideline consistency.

**Overlap with this work.** Partly, for the same reason as Eom et al. The
guideline-consistency contribution is separate and does not touch this work.

### Stockle et al., "Automated Implementation of Windows-related Security-Configuration Guides", ASE 2020

**What they measured.** Automated rule extraction and implementation rates (83% without
manual effort, 96% with minimal manual effort) using NLP and ADMX/L templates, plus
implementation accuracy of at least 97% across 12 guides and 2,014 rules.

**Unit of analysis.** The rule, for implementation (remediation).

**Overlap with this work.** No. It measures implementation, not checking, and says so
explicitly: "the checking functionality is not in the focus of this paper, since SCAP
already covers it." That sentence is evidence that the field treats check correctness
as settled, which is the assumption this work examines.

## Positioning

Prior work evaluates whether configuration scanners detect misconfigurations, by
constructing ground truth and testing tools against it. Eom et al. build 4,109
manifests covering 281 misconfigurations; Krieger et al. build 241 for 79
recommendations. Both measure scanner accuracy, and both operate on Kubernetes
manifests. Neither measures whether the compliance content a scanner consumes carries
evidence that its own checks detect violations. Work on automating
security-configuration guides treats this as settled: Stockle et al. state that "the
checking functionality is not in the focus of this paper, since SCAP already covers
it." This work measures the question that assumption leaves open, at a scale
hand-built ground truth cannot reach, by reading the artifacts the build already
produces.

## Still to do

- Chase forward citations of Eom et al. on Google Scholar; anything newer that measures
  test coverage of compliance content is the paper most needed.
- Tier 2 reading for vocabulary: Rahman et al. on security smells in IaC; the Ansible
  and Chef replication study; GLITCH (ASE 2022); the IaC security-smell taxonomy.
- Tier 3 to cite without full review: NIST SP 800-126r2 (SCAP 1.2), NISTIR 7275r4
  (XCCDF 1.2).

## Venue notes

- ISSTA 2027: abstract 8 January 2027, paper 11 January 2027; September 2027, Singapore.
  CCF-A. Where Eom et al. published. Collides with the I-140 refiling.
- ICSE 2027 SEIP: deadline was 23 October 2026, closed.
- Empirical Software Engineering (Springer): rolling submission, no deadline. Current
  preferred target.

---

## Added 8 December 2026 — forward-citation chase

### Ruohonen, Tuli & Morita, "Compliance as Code: A Study of Linux Distributions and Beyond", arXiv:2603.01520 [cs.SE], 2 March 2026

University of Southern Denmark. **The closest prior work: same project.**

**What they measured.** ~1,500 unique rules across 14 Linux releases from five
vendors. Four RQs: rule coverage by vendor, rationale/code-snippet similarity,
control coverage, and mapping to the EU Cyber Resilience Act's essential
requirements (with only modest inter-author agreement on individual mappings).
RHEL 10 accounts for ~66% of unique rules in their dataset; Debian and Ubuntu
carry consistently fewer than Oracle, Red Hat and SUSE.

**Unit of analysis.** The rule, for *inventory breadth*.

**Their "coverage" is not ours.** Theirs is which controls a vendor's guides
address. Ours is whether a shipped rule has been exercised against the condition
it detects. Orthogonal — and Section IV-D shows test coverage varies by profile
*within* a single product.

**Read in full 8 December 2026.** Confirmed: the full text never mentions test
scenarios, a test suite, Automatus, `.pass.sh`/`.fail.sh` files, or any check
that rules detect violations. "Testing" appears only inside the CRA requirement
list and in external references. Their "validation sample" is 500 rules used to
check the authors' own CRA mappings, not the rules themselves.

Their four RQs: (1) statistical differences between five distributions and their
release histories in rule and guide coverage; (2) how statistically similar the
rules are; (3) which security controls the rules and guides cover; (4) how well
the rules map to the CRA's essential requirements.

They never define "coverage". From their tables it means counts — guides and
unique rules per release, and for controls the number of rules referencing each
one and the number of products and vendors using it.

**The decisive methodological point.** Their dataset was retrieved on
20 November 2025 from the project's online *guides index*
(complianceascode.github.io/content-pages/guides/index.html) — the rendered HTML
documentation, a step further from the build than the datastream. That archive structurally cannot carry test coverage:
scenario rendering is off by default, XCCDF has no element for it, and the
applicable scenario set exists only after a build with
`--render-test-scenarios`. A study of published artifacts cannot reach our
question whatever its scope. This is worth stating in the paper because it
explains why the measurement had not been made.

**Status.** Zero citations as of 8 December 2026. Recent, uncited, same project,
empirical SE group. **The obvious collaboration target.**

### "Experimenting with Security Compliance Checking using ReFrame", ACM, doi:10.1145/3757348.3757351

Swiss National Supercomputing Centre (CSCS). ~1,200 portable compliance tests
generated from ComplianceAsCode's controls and rules YAML, executed through
ReFrame against STIG DoD, ANSSI BP-28-enhanced and a CSCS internal standard, in
privileged and non-privileged contexts.

**Direction is the inverse of ours.** They consume the content as a source of
tests for systems; we ask what tests the content carries for itself. Cite as
reuse of the corpus.

### Eom et al. — forward citations

Confirmed bibliographic record: Haeun Eom, Bohyun Suk, Sungjae Hwang,
*Proc. ACM Softw. Eng.* 3(ISSTA), Article ISSTA206, pp. 4720-4741,
doi:10.1145/3832297, published 1 October 2026. Artifact:
doi:10.5281/zenodo.21288745.

**No forward citations found.** Published two months ago and uncited. Nothing
newer measures test coverage of compliance content. The niche is open.

### Useful primary source found

`tests/README.md` in the project states the scenario naming convention
explicitly: *"The format of the file name is
`scenario_name.expected_scan_result.sh`"*. Cite this in Section III-J — it is
the project's own documentation of the convention that the defective files
violated.

## Still to do

- Tier 2 reading for vocabulary: Rahman et al. on security smells in IaC; the
  Ansible and Chef replication study; GLITCH (ASE 2022).
- Tier 3 to cite without full review: NIST SP 800-126r2 (SCAP 1.2), NISTIR
  7275r4 (XCCDF 1.2).
- Obtain the Ruohonen et al. PDF for exact table and page references before
  submission. The full text has been checked for test-related content (none) and
  for data source, RQs and the use of "coverage"; what remains is citation
  detail.
