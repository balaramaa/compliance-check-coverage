# References

All entries verified 8 December 2026 against publisher, NIST or arXiv records
rather than recalled. Two corrections were made in the course of checking: the
ReFrame work is CUG 2025, not ACM 2026, and the project emits SCAP 1.3, not the
1.2 that Section II-A originally cited.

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

**[6] Stöckle, Sammereier, Grobauer & Pretschner 2023** — *Better Safe Than
Sorry! Automated Identification of Functionality-Breaking Security-Configuration
Rules*
Patrick Stöckle (TU Munich / Siemens AG), Michael Sammereier (TU Munich),
Bernd Grobauer (Siemens AG), Alexander Pretschner (TU Munich).
*4th ACM/IEEE International Conference on Automation of Software Test
(AST 2023)*, 15–16 May 2023, Melbourne, Australia, co-located with ICSE 2023.
arXiv:`2303.05901` [cs.SE]
Artifact: `github.com/tum-i4/Better-Safe-Than-Sorry`
Combinatorial testing plus machine learning to identify *breaking rules* —
rules whose application breaks at least one system functionality — in CIS
security-configuration guides.
*Directly relevant to Section V-E, which adopts their term.*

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

**[10] Rahman, Parnin & Williams 2019** — *The Seven Sins: Security Smells in
Infrastructure as Code Scripts*
Akond Rahman, Chris Parnin, Laurie Williams.
*Proceedings of the 41st International Conference on Software Engineering
(ICSE 2019)*, IEEE/ACM, pp. 164–175.
DOI: `10.1109/ICSE.2019.00033` · ISBN 978-1-7281-0869-8
Qualitative analysis of 1,726 IaC scripts yielding seven security smells; SLIC
applied to 15,232 scripts from 293 repositories; 21,201 smell occurrences
including 1,326 hard-coded passwords.
*Relevant to Section V: they report smell lifetimes with a median of 20 months
and a maximum of 98. The defect in Section III-J persisted 66 months.*

**[10a] Rahman, Rahman, Parnin & Williams 2020** — *Security Smells in Ansible
and Chef Scripts: A Replication Study*
Akond Rahman (Tennessee Technological University), Md Rayhanur Rahman, Chris
Parnin, Laurie Williams (NC State University).
*ACM Transactions on Software Engineering and Methodology (TOSEM)*, 31 pages.
arXiv:`1907.07159`
Two further smells identified; SLAC applied, 46,600 occurrences including 7,849
hard-coded passwords. This is the "Ansible and Chef replication study" listed in
the Tier 2 reading plan.

---

## Standards and primary sources

**[11] NIST SP 800-126 Rev. 3 (2018)** — *The Technical Specification for the
Security Content Automation Protocol (SCAP): SCAP Version 1.3*
David Waltermire, Stephen Quinn, Harold Booth, Karen Scarfone, Dragos Prisaca.
National Institute of Standards and Technology, Gaithersburg MD, 64 pages,
February 2018. DOI: `10.6028/NIST.SP.800-126r3`
Annex: **SP 800-126A**, *SCAP 1.3 Component Specification Version Updates*,
Booth, Waltermire, Badger, Cook, Quinn, Scarfone. DOI: `10.6028/NIST.SP.800-126A`

*Corrected 8 December 2026.* Section II-A previously cited Rev. 2 (SCAP 1.2).
The project emits **SCAP 1.3**: `cmake/SSGCommon.cmake:1051` validates
`ssg-<product>-ds.xml` with `run_scapval.py --scap-version 1.3`. SCAP 1.4 was
published as SP 800-126 Rev. 4 in June 2026, but NIST states 1.3 remains the
effective version.

**[12] NISTIR 7275 Rev. 4 (2011)** — *Specification for the Extensible
Configuration Checklist Description Format (XCCDF) Version 1.2*
David Waltermire, Charles Schmidt, Karen Scarfone, Neal Ziring.
National Institute of Standards and Technology, 80 pages, September 2011.
*Verified correct.* SCAP 1.3 uses XCCDF 1.2, and `ssg/constants.py:149` maps
`"xccdf-1.2"` to the XCCDF 1.2 namespace.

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

All entries above are now verified. Remaining, and none of it blocking:

- **[3]** Ruohonen et al. — page and table numbers from the PDF, for the
  specific comparisons drawn in Section II-D.
- **[10], [10a]** — read in full rather than from abstracts, if the Section V
  lifetime comparison is kept.
All reference records are now complete.
