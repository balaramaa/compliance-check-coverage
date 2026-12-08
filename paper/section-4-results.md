# IV. Results

We organise results around four questions. RQ1 asks what proportion of the rules
a product ships carry negative test evidence. RQ2 asks, where such evidence is
absent, what accounts for its absence. RQ3 asks whether the same rule is covered
consistently across products that ship it. RQ4 asks whether coverage varies with
a rule's membership of a widely audited profile.

All figures in Sections IV-A to IV-D are taken at content revision `63db46f8`.
The `ubuntu2404` re-measurement at `d8ea2dafc` is reported in Section III-J and
is excluded here, so that all four products are read at a single revision.

## A. RQ1 — Coverage of shipped rules

Table 1 gives the headline measurement. The denominator for each product is the
union over its shipped profiles, as defined in Section III-D.

**Table 1. Negative test evidence for profile-selected rules, by product.**

| Product | Rules selected | With `.fail.sh` | Without | Without (%) |
| --- | ---: | ---: | ---: | ---: |
| `fedora` | 1,105 | 955 | 150 | 13.6% |
| `rhel9` | 1,544 | 1,389 | 155 | 10.0% |
| `rhel10` | 1,076 | 995 | 81 | 7.5% |
| `ubuntu2404` | 648 | 616 | 32 | 4.9% |
| **All four** | **4,373** | **3,955** | **418** | **9.6%** |

Between 4.9% and 13.6% of the rules a product selects into at least one shipped
profile have no scenario that places the system in a non-compliant state and
asserts that the check reports it. Across the four products, 418 of 4,373
product-rule pairs are in this condition.

The spread across products is the first result worth stating plainly. Coverage
is not a property of the project; it is a property of a product. A single
project-level figure would be a weighted average of four materially different
populations and would describe none of them. `fedora` carries nearly three times
the proportion of uncovered rules that `ubuntu2404` does.

The two products with the largest rule inventories are also the two with the
weakest coverage. `rhel9` selects 1,544 rules, more than twice `ubuntu2404`'s
648, and lacks negative evidence for twice the proportion. This is consistent
with accumulation: a long-lived product acquires rules faster than it acquires
scenarios for them.

Table 2 gives the full status distribution. `positive_only` — at least one
`.pass.sh` and no `.fail.sh` — accounts for 40 of the 418 uncovered pairs. These
are checks for which the project has asserted that the check does not fire on a
compliant system and has never asserted that it fires on a non-compliant one.
`notapplicable_only` was empty everywhere. `anomaly_unexplained` was empty on all
four products at this revision; the single occurrence that motivated Section
III-J arose on `ubuntu2404` and is treated there.

**Table 2. Status distribution.**

| Status | `fedora` | `rhel9` | `rhel10` | `ubuntu2404` | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| `tested_with_negative` | 955 | 1,389 | 995 | 616 | 3,955 |
| `positive_only` | 11 | 10 | 12 | 7 | 40 |
| `notapplicable_only` | 0 | 0 | 0 | 0 | 0 |
| `scenarios_disabled_by_config` | 4 | 5 | 3 | 2 | 14 |
| `scenarios_all_filtered` | 11 | 22 | 27 | 6 | 66 |
| `no_scenarios_anywhere` | 124 | 118 | 39 | 17 | 298 |
| `anomaly_unexplained` | 0 | 0 | 0 | 0 | 0 |

## B. RQ2 — Why negative evidence is absent

Table 3 attributes each of the 418 uncovered product-rule pairs to one of the
four non-covering causes of Section III-H.

**Table 3. Cause attribution for uncovered rules, by product.**

| Cause | `fedora` | `rhel9` | `rhel10` | `ubuntu2404` | Total | Share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `never_authored` | 124 | 118 | 39 | 17 | 298 | 71.3% |
| `platform_filtered` | 14 | 22 | 29 | 7 | 72 | 17.2% |
| `config_restricted` | 10 | 13 | 10 | 6 | 39 | 9.3% |
| `no_negative_authored` | 2 | 2 | 3 | 2 | 9 | 2.2% |
| **Total** | **150** | **155** | **81** | **32** | **418** | |

Seven in ten uncovered rules have no scenario anywhere — not in the rule's own
`tests/` directory and not in any template it instantiates. Nothing was written
and nothing was removed. The dominant mechanism is absence of authorship, not
loss in the build pipeline.

The remaining 120 pairs are cases where scenarios were authored and did not
reach the product as negative evidence. Status and cause are not independent,
and their joint distribution (Table 4) is more informative than either margin.
Only six of the 28 possible combinations are non-empty.

**Table 4. Joint distribution of status and cause, uncovered pairs only.**

| Status | Cause | Count |
| --- | --- | ---: |
| `no_scenarios_anywhere` | `never_authored` | 298 |
| `scenarios_all_filtered` | `platform_filtered` | 66 |
| `positive_only` | `config_restricted` | 25 |
| `scenarios_disabled_by_config` | `config_restricted` | 14 |
| `positive_only` | `no_negative_authored` | 9 |
| `positive_only` | `platform_filtered` | 6 |
| | **Total** | **418** |

Two of these rows deserve separate treatment, because together they describe 39
rules whose negative evidence was removed not by platform applicability but by
an explicit per-rule decision.

**Wholesale disabling.** The 14 `scenarios_disabled_by_config` pairs all use the
same idiom: `allow_templated_scenarios: [none]`, which by the semantics
established in Section III-H disables every templated scenario for the rule. The
population is narrow — twelve are `mount_option_*` rules
(`mount_option_var_nodev`, `mount_option_var_noexec`, `mount_option_var_nosuid`
and `mount_option_boot_noauto`), with `sebool_secure_mode_policyload` accounting
for the remainder. Each has five templated scenarios available and renders none.

**Targeted removal of negative scenarios.** The 25 `positive_only` /
`config_restricted` pairs are the more striking case. In 23 of the 25, the
rule's `test_config.yml` deny-list names one or more `.fail.sh` scenarios
explicitly. Four deny-lists account for all 23:

| Deny-list | Occurrences |
| --- | ---: |
| `package-removed.fail.sh; package-installed-removed.fail.sh` | 14 |
| `service_enabled.fail.sh` | 4 |
| `package-installed-removed.fail.sh; package-removed.fail.sh` | 3 |
| `package-installed.fail.sh` | 2 |

The pattern is consistent across products. A rule such as
`package_audit-libs_installed` instantiates a template offering three scenarios;
the configuration denies the two negative ones by name, and the single `.pass.sh`
renders. The rule ships with a test that confirms the check does not fire when
the package is present, and no test that confirms it fires when the package is
absent.

We do not read this as oversight. The denied scenarios are precisely those that
would remove a package from the system under test, and the affected rules
include `package_openscap-scanner_installed`,
`package_policycoreutils_installed` and `package_openssh-server_installed` —
packages whose removal would plausibly disable the scanner, the policy
infrastructure or the harness's own access to the machine. The restriction
appears to resolve a genuine conflict between exercising a check and keeping the
test environment viable.

The conflict is nonetheless resolved silently and in one direction. No artifact
records that these rules carry positive evidence only, and the resolution is
recorded per rule in a configuration file rather than surfaced as a property of
the shipped content. A check that is never exercised against the condition it
exists to detect is indistinguishable, in every artifact a consumer receives,
from one that is.

The remaining six `positive_only` pairs arise through platform filtering rather
than configuration: `grub2_nosmap_argument_absent`,
`grub2_nosmep_argument_absent` and `grub2_systemd_debug-shell_argument_absent`
on `fedora` each render two of ten available templated scenarios, both positive;
`display_login_attempts` and `enable_authselect` on `rhel10` and
`service_sshd_enabled` on `ubuntu2404` show the same shape from local scenarios.

Among all uncovered rules, between 21% and 34% instantiate a template (32 of 150
on `fedora`, 40 of 155 on `rhel9`, 25 of 81 on `rhel10`, 11 of 32 on
`ubuntu2404`). Templated rules are therefore not systematically better covered
than hand-written ones, although 44 of the project's 65 templates ship at least
one scenario.

## C. RQ3 — Consistency across products

Joining the four per-product results on `rule_id` yields 1,829 distinct rules
selected by at least one profile on at least one product. Table 5 partitions
them.

**Table 5. Cross-product coverage of 1,829 distinct rules.**

| Class | Rules | Share |
| --- | ---: | ---: |
| Covered on every product that selects it | 1,598 | 87.4% |
| Covered on no product that selects it | 193 | 10.6% |
| Covered on some products and not others | 38 | 2.1% |

The 1,829 rules are unevenly shared: 560 are selected by one product only, 416
by two, 431 by three and 422 by all four.

The 193 rules in the second class are the cross-product expression of
`never_authored`. Every `never_authored` occurrence in Table 3 belongs to a rule
in this class, which follows necessarily — a rule for which no scenario exists
anywhere cannot be covered on any product. Ten of the 193 are selected by all
four products, 24 by three, 103 by two and 56 by one.

These rules cluster by subsystem rather than spreading evenly across the
inventory. Of the 193, 43 belong to the audit configuration family, 10 to
`zipl`, 8 to `dconf` and 7 to `ftp`. The audit family is the largest single
untested area in the corpus and accounts for the same 43 rules on both `fedora`
and `rhel9`.

The 38 rules in the third class are the more informative, for the reason given
in Section III-I: a `.fail.sh` exists for each of them and executes on at least
one product, while the rule is nonetheless selected and shipped on a product
where that scenario never runs. The compliance report for such a product asserts
a result for a check whose detection behaviour has not been demonstrated there.

The cause attribution for this class is almost pure. Across the products on
which these 38 rules lack coverage, 42 of 44 occurrences are `platform_filtered`
and 2 are `config_restricted`. No occurrence is `never_authored`, which again
follows by construction.

The cases are not scattered. A substantial group comprises PAM-related rules
covered on `fedora` and `rhel9` and platform-filtered on `rhel10` —
`accounts_password_pam_pwquality_password_auth`,
`accounts_password_pam_pwquality_system_auth`,
`accounts_password_pam_unix_remember` and
`accounts_password_pam_unix_rounds_password_auth` among them. A second group
runs the other way: `accounts_password_pam_pwhistory_use_authtok` and
`accounts_password_pam_unix_authtok` are covered on `rhel10` and `ubuntu2404`
and filtered on `fedora`. A third concerns audit dispatch —
`auditd_audispd_configure_remote_server`, `auditd_audispd_encrypt_sent_records`
and `auditd_audispd_syslog_plugin_activated` — covered on some products and
filtered on others.

The pattern is consistent with platform lines that were correct when written and
were not revisited as products were added. A scenario authored for the PAM
configuration of one release carries a platform line enumerating the products
then current; a later product selects the same rule but is not named in the
line, and the scenario is silently withheld. Section III-C established that no
diagnostic is emitted when this occurs under a default build, so the condition
is not observable without measurement of the kind reported here.

## D. RQ4 — Coverage and profile membership

Table 6 partitions each product's rules by whether any CIS profile selects them.

**Table 6. Rules lacking negative evidence, by CIS membership.**

| Product | CIS rules | Without (%) | Non-CIS rules | Without (%) | Ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| `fedora` | 441 | 2.3% | 664 | 21.1% | 9.3× |
| `rhel9` | 401 | 2.0% | 1,143 | 12.9% | 6.5× |
| `rhel10` | 440 | 2.5% | 636 | 11.0% | 4.4× |
| `ubuntu2404` | 510 | 3.5% | 138 | 10.1% | 2.9× |

The effect is large and holds in all four products. A rule selected by a CIS
profile is between three and nine times less likely to lack negative evidence
than a rule no CIS profile selects. CIS coverage ranges from 2.0% to 3.5%;
non-CIS coverage ranges from 10.1% to 21.1%.

The direction is unsurprising and the magnitude is not. CIS Benchmarks are
externally published, independently audited and widely adopted, and it is
reasonable that content serving them receives the most attention. What the
measurement adds is that the differential is not marginal: outside the CIS
profiles, roughly one rule in five on `fedora` and one in eight on `rhel9` ships
without negative evidence.

The `ubuntu2404` figures should be read with its composition in mind: 510 of its
648 selected rules are CIS rules, so the non-CIS population is small and its
percentage correspondingly less stable. The ratio is lowest there for that
reason rather than because the effect is weaker.

This result bears on how a coverage figure should be interpreted downstream. An
organisation scanning against a CIS profile draws on the best-tested part of the
corpus. An organisation scanning against STIG, ANSSI or a bespoke profile draws
on a population with materially weaker negative-test coverage, and nothing in
the published datastream distinguishes the two.

## E. Summary of findings

1. Between 4.9% and 13.6% of profile-selected rules ship without negative test
   evidence, varying by product; 9.6% across the four products measured.
2. Seven in ten such rules have no scenario authored anywhere. Status and cause
   are tightly coupled: six combinations account for all 418 cases.
3. Thirty-nine uncovered pairs result from explicit per-rule configuration
   rather than platform applicability, and in 23 of them the configuration names
   the negative scenarios by filename. The restriction has a plausible
   justification — the denied scenarios would remove packages the test harness
   depends on — but it is recorded nowhere in the shipped artifacts.
4. Of 1,829 distinct rules, 193 are covered on no product that selects them and
   38 are covered on some products but not others. The latter class is almost
   entirely platform filtering and concentrates in PAM and audit-dispatch rules.
5. Coverage gaps concentrate by subsystem: 43 of the 193 uncovered-everywhere
   rules belong to the audit configuration family.
6. Rules selected by CIS profiles are three to nine times better covered than
   rules outside them, in every product measured.
