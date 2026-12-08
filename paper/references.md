# References

Verified 8 December 2026 against publisher or arXiv records. Entries marked
**[UNVERIFIED]** still need checking before submission — do not cite them from
this file as they stand.

---

## Prior work cited in Sections I, II and V

**[1] Eom, Suk & Hwang 2026** — *An Empirical Study and Benchmark of Kubernetes
Misconfiguration Scanners*
Haeun Eom (Sungkyunkwan University), Bohyun Suk (Republic of Korea Army),
Sungjae Hwang (Sungkyunkwan University).
*Proceedings of the ACM on Software Engineering* **3**(ISSTA), Article ISSTA206,
pp. 4720–4741. Published 1 October 2026.
DOI: `10.1145/3832297`
Artifact: `10.5281/zenodo.21288745`
Benchmark repository: `github.com/e0mh4/Kubernetes-Misconfiguration-Benchmark`
*Zero forward citations as of 8 December 2026.*

**[2] Krieger, Gierlinger, Shaikh & Kahlhofer 2026** — *A Comparison of
Kubernetes Compliance Standards and Configuration Scanners*
Michael Krieger, Farooq Shaikh, Mario Kahlhofer (Dynatrace Research, Linz);
Markus Gierlinger (independent, Linz).
arXiv:`2606.24438`
Benchmark: `github.com/dynatrace-oss/Kalm-Benchmark`
Eight hardening guidelines distilled to 79 configuration recommendations; ten
static scanners evaluated on coverage and scoring consistency.

**[3] Ruohonen, Tuli & Morita 2026** — *Compliance as Code: A Study of Linux
Distributions and Beyond*
Jukka Ruohonen, Esmot Ara Tuli, Hiraku Morita (University of Southern Denmark,
Sønderborg).
arXiv:`2603.01520` [cs.SE], submitted 2 March 2026.
~1,500 unique rules across 14 Linux releases from five vendors. Four RQs: rule
and guide counts across vendors and release histories; statistical similarity of
rules; which security controls the rules and guides cover; mapping to the Cyber
Resilience Act's essential requirements.
Dataset retrieved 20 November 2025 from the project's online guides index,
`complianceascode.github.io/content-pages/guides/index.html`.
*The closest prior work. Checked in full: no mention of test scenarios, the test
suite, Automatus, or validation of rules by tests.*

**[4] Stöckle, Grobauer & Pretschner 2020** — *Automated Implementation of
Windows-related Security-Configuration Guides*
Patrick Stöckle (TU Munich), Bernd Grobauer (Siemens AG), Alexander Pretschner
(TU Munich).
*35th IEEE/ACM International Conference on Automated Software Engineering
(ASE '20)*, 21–25 September 2020, Virtual Event, Australia. ACM, 13 pages.
DOI: `10.1145/3324884.3416540`
Artifact: `github.com/tum-i4/CIS-Benchmark-Evaluation`
*Source of the sentence quoted in Sections I and II: "the checking functionality
is not in the focus of this paper, since SCAP already covers it."*

**[5] Stöckle, Pruteanu, Grobauer & Pretschner 2022** — *Hardening with
Scapolite: a DevOps-based Approach for Improved Authoring and Testing of
Security-Configuration Guides in Large-Scale Organizations*
arXiv:`2209.08824`
Siemens' centrally maintained guides carry machine-readable information for both
implementation and validation of each configuration step.

**[6] Stöckle et al. 2023** — *Better Safe Than Sorry! Automated Identification
of Functionality-Breaking Security-Configuration Rules*
*ACM/IEEE International Conference on Automation of Software Test (AST '23)*,
2023.
Relevant to Section V-E: configuration rules whose enforcement breaks
functionality, adjacent to scenarios whose execution breaks the test harness.

**[7] Holanda Rusu, Basso, Gamboni, Zambrino & Benini 2025** — *Experimenting
With Security Compliance Checking Using ReFrame*
Victor Holanda Rusu, Matteo Basso, Chris Gamboni, Fabio Zambrino, Massimo Benini
(ETH Zurich / Swiss National Supercomputing Centre, Lugano).
*Cray User Group (CUG 2025)*, 6 May 2025, pp. 19–26.
DOI: `10.1145/3757348.3757351`
Ported ComplianceAsCode checks into ReFrame; >1,200 compliance checks covering
DISA STIG, ANSSI-BP-28 enhanced and CSCS internal policy, with a custom
OSCAP-like report generator.

**[8] Saavedra & Ferreira 2022** — *GLITCH: Automated Polyglot Security Smell
Detection in Infrastructure as Code*
Nuno Saavedra, João F. Ferreira (INESC-ID and IST, University of Lisbon).
*37th IEEE/ACM International Conference on Automated Software Engineering
(ASE '22)*, 10–14 October 2022, Rochester, MI, USA.
DOI: `10.1145/3551349.3556945` · ISBN 978-1-4503-9475-8/22/10
arXiv:`2205.14371`
Nine security smells across Ansible, Chef and Puppet via an intermediate
representation.

**[9] Saavedra, Gonçalves, Henriques, Ferreira & Mendes 2023** — *Polyglot Code
Smell Detection for Infrastructure as Code with GLITCH*
arXiv:`2308.09458`
Tool paper; extends to nine security and nine design/implementation smells
across Ansible, Chef, Docker, Puppet and Terraform.

**[10] Rahman et al.** — security smells in infrastructure-as-code scripts
**[UNVERIFIED]** — cited by GLITCH as (Rahman and Williams, 2018; Rahman et al.,
2019b). The canonical reference is believed to be *Security Smells in
Infrastructure as Code Scripts*, ICSE 2019, but authors, venue, pages and DOI
have **not** been checked. Verify before citing.

---

## Standards and primary sources

**[11] NIST SP 800-126 Rev. 2** — *The Technical Specification for the Security
Content Automation Protocol (SCAP): SCAP Version 1.2*
**[UNVERIFIED]** — title and revision used from memory in Section II-A. Confirm
the current revision; SCAP 1.3 is specified in SP 800-126 Rev. 3 and may be the
correct citation.

**[12] NISTIR 7275 Rev. 4** — *Specification for the Extensible Configuration
Checklist Description Format (XCCDF) Version 1.2*
**[UNVERIFIED]** — confirm revision and date.

**[13] ComplianceAsCode/content**
`github.com/ComplianceAsCode/content`
Measured at commit `63db46f86de52486c7ca2cd430d478ce9c17e918`.
Distributed by Red Hat as `scap-security-guide`.

**[14] ComplianceAsCode test documentation** — `tests/README.md`
States the scenario naming convention relied on in Section III-J: *"The format
of the file name is `scenario_name.expected_scan_result.sh`."*
Cite as the project's own statement of the convention the defective files
violated.

**[15] ComplianceAsCode/content PR #15441**
The defect found by the instrument's residual category, reported and merged
4 December 2026. Commit `d8ea2dafcfd02961e0d509608974ed0602eaf3e4`.

**[16] ComplianceAsCode/content issue #15437**
Proposal that the build report silently excluded test scenarios. Open; cited in
Section V-C.

**[17] This paper's instrument and data**
`github.com/balaramaa/compliance-check-coverage`

---

## Still to obtain

- **[10]** Rahman et al. — full bibliographic record.
- **[11], [12]** — confirm the correct SCAP and XCCDF specification revisions.
  Section II-A currently cites SCAP 1.2 and XCCDF 1.2; if the content builds
  SCAP 1.3 datastreams, the citations should match what the project emits.
- **[3]** Ruohonen et al. — page and table numbers from the PDF, for the
  specific comparisons drawn in Section II-D.
- The Ansible/Chef replication study listed in the Tier 2 reading plan, if it is
  to be cited at all.
