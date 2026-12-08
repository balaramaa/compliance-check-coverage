# IV. Results

We organise results around four questions. RQ1 asks what proportion of the rules
a product ships carry negative test evidence. RQ2 asks, where such evidence is
absent, what accounts for its absence. RQ3 asks whether the same rule is covered
consistently across products that ship it. RQ4 asks whether coverage varies with
how widely a rule is selected, or with its membership of a widely audited
profile.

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

**Answer to RQ1.** Between 4.9% and 13.6% of the rules a product selects into a
shipped profile carry no negative test evidence, and 9.6% across the four
products jointly. Coverage is a property of a product rather than of the
project: a single project-level figure would describe none of the four.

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

The 23 pairs are **eight distinct rules**, each deny-listed on every product
that ships it: `package_openssh-server_installed` and
`service_bluetooth_disabled` on all four, `package_audit-libs_installed`,
`package_openscap-scanner_installed` and `package_policycoreutils_installed` on
three, and `package_crypto-policies_installed`,
`package_openssh-clients_installed` and `package_talk-server_removed` on two.
The repetition is not accidental duplication: the same editorial decision is
recorded separately for each product, which makes it a policy rather than an
oversight. Likewise the 14 `scenarios_disabled_by_config` pairs are five
distinct rules, four of them `mount_option_*`. Across both causes, 39 pairs
reduce to 13 distinct rules.

We do not read this as oversight. For six of the eight the denied scenarios are
those that would remove a package from the system under test, including
`package_openscap-scanner_installed`, `package_policycoreutils_installed` and
`package_openssh-server_installed` — packages whose removal would plausibly
disable the scanner, the policy infrastructure or the harness's own access to
the machine. The remaining two would install an obsolete network service or
enable a radio; Section V-E treats both. The restriction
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

**Answer to RQ2.** Seven in ten uncovered rules have no scenario authored
anywhere. The remainder have scenarios that exist and do not reach the product:
72 pairs through platform filtering and 39 — 13 distinct rules — through
explicit per-rule configuration. Status and cause are tightly coupled, with six
combinations accounting for all 418 cases.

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
`zipl`, 8 to `dconf` and 7 to `ftp`.

The audit cluster is structural rather than an artifact of rule naming: all 43
live under a single source directory,
`linux_os/guide/auditing/auditd_configure_rules/`, and 32 of those under one
subdirectory, `audit_file_modification`. They are largely variations on a theme
— the same audit requirement expressed for `open`, `openat` and
`open_by_handle_at`, for `/etc/shadow`, `/etc/gshadow` and `/etc/group`. All 43
carry cause `never_authored`.

Two qualifications matter. First, the audit family is not neglected as a whole:
251 audit-prefixed rules are selected somewhere across the four products, and
the 43 are 17% of them. Second, and more consequentially, **every one of the 43
is selected by exactly one profile.** The subsystem clustering reported here and
the profile-breadth gradient of Section IV-D are therefore not independent
observations. The largest untested cluster in the corpus is composed entirely of
singly-selected rules, which is what the gradient predicts. Whether the
subsystem adds anything beyond breadth, we cannot say from this design.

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

**Answer to RQ3.** Of 1,829 distinct rules, 1,598 are covered on every product
that selects them, 193 on none, and 38 on some products but not others. The last
class is almost entirely platform filtering, concentrates in PAM and
audit-dispatch rules, and is the cheapest to address, since the scenario already
exists and runs elsewhere.

## D. RQ4 — Coverage, profile breadth, and CIS membership

We began this question expecting to compare CIS rules against the rest. That
comparison turns out to be confounded, and the confound is more informative than
the comparison. We report both.

### The naive comparison

Table 6 partitions each product's rules by whether any CIS profile selects them.

**Table 6. Rules lacking negative evidence, by CIS membership.**

| Product | CIS rules | Without (%) | Non-CIS rules | Without (%) | Ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| `fedora` | 441 | 2.3% | 664 | 21.1% | 9.3× |
| `rhel9` | 401 | 2.0% | 1,143 | 12.9% | 6.5× |
| `rhel10` | 440 | 2.5% | 636 | 11.0% | 4.4× |
| `ubuntu2404` | 510 | 3.5% | 138 | 10.1% | 2.9× |

Read on its own this says a CIS rule is three to nine times less likely to lack
negative evidence. It should not be read on its own.

### The confound

CIS profiles are numerous and heavily overlapping — `rhel10` alone ships `cis`,
`cis_server_l1`, `cis_workstation_l1` and `cis_workstation_l2`. A rule any of
them selects is therefore rarely selected by only one profile, while a rule none
of them selects usually is. Table 7 shows how little the two populations
overlap.

**Table 7. Profile breadth by CIS membership.**

| Product | CIS median profiles | Non-CIS median | Non-CIS selected by exactly one |
| --- | ---: | ---: | --- |
| `fedora` | 5 | 1 | 622 of 664 |
| `rhel9` | 12 | 1 | 692 of 1,143 |
| `rhel10` | 9 | 2 | 221 of 636 |
| `ubuntu2404` | 5 | 2 | 12 of 138 |

On `fedora`, 94% of non-CIS rules are selected by a single profile, against a
CIS median of five. The two groups scarcely occupy the same range, so Table 6
does not isolate CIS membership from profile breadth.

### Profile breadth predicts coverage on its own

Pooling all 4,373 product-rule pairs and partitioning by the number of profiles
selecting the rule yields a monotonic gradient with no reversals.

**Table 8. Coverage by profile breadth, pooled over the four products.**

| Profiles selecting the rule | Rules | Without negative evidence | Without (%) |
| ---: | ---: | ---: | ---: |
| 1 | 1,548 | 286 | 18.5% |
| 2 | 496 | 45 | 9.1% |
| 3 | 397 | 30 | 7.6% |
| 4 | 255 | 11 | 4.3% |
| 5 | 669 | 19 | 2.8% |
| 6 or more | 1,008 | 27 | 2.7% |

A singly-selected rule is roughly seven times more likely to lack negative
evidence than one selected by five or more. The effect is concentrated at the
left edge: rules selected by exactly one profile are 35% of the population and
68% of the gaps. Per product, singly-selected rules account for 92% of
uncovered rules on `fedora` (138 of 150) and 74% on `rhel9` (115 of 155). They
account for only 6% on `ubuntu2404`, which ships just twelve such rules.

### What survives stratification

Restricting to rules selected by three or more profiles — the range in which
both groups are populated — leaves 1,750 CIS and 579 non-CIS pairs. There CIS
rules lack negative evidence at 2.6% against 7.1% for non-CIS: a ratio of 2.7×,
rather than the 3–9× of Table 6.

So CIS membership carries an association that survives controlling for breadth,
but at under half the apparent magnitude. The larger part of Table 6 is profile
breadth wearing a CIS label.

We cannot separate the two cleanly with this design. The populations overlap
only in part, the stratified cells are uneven, and a rule's CIS membership and
the number of profiles selecting it are properties of the same editorial
decisions. A design that could separate them would need corpora where the two
vary independently, which this one does not provide.

The result that stands is the gradient. Negative test evidence tracks how widely
a rule is selected, strongly and monotonically, and the rules most likely to
ship untested are those a single profile selects. For a downstream consumer the
consequence is the same in either account: an organisation scanning against a
narrow or bespoke profile draws on a materially less validated population than
one scanning against a widely shared profile, and nothing in the published
datastream distinguishes the two.

**Answer to RQ4.** Coverage tracks profile breadth monotonically, from 18.5% of
singly-selected rules lacking negative evidence to 2.7% of rules selected by six
or more profiles. CIS membership is confounded with breadth; holding breadth at
three profiles or more reduces the apparent CIS advantage from three-to-ninefold
to 2.7×. Something survives that control, and this design cannot determine what
produces it.

## E. Summary of findings

1. Between 4.9% and 13.6% of profile-selected rules ship without negative test
   evidence, varying by product; 9.6% across the four products measured.
2. Seven in ten such rules have no scenario authored anywhere. Status and cause
   are tightly coupled: six combinations account for all 418 cases.
3. Thirty-nine uncovered pairs — 13 distinct rules — result from explicit
   per-rule configuration rather than platform applicability, and in 23 of them
   (eight rules) the configuration names the negative scenarios by filename.
   The restriction has a plausible justification: the denied scenarios would put
   the system into a state a test environment should not enter, in six of the
   eight by removing a package the harness depends on. It is recorded nowhere in
   the shipped artifacts.
4. Of 1,829 distinct rules, 193 are covered on no product that selects them and
   38 are covered on some products but not others. The latter class is almost
   entirely platform filtering and concentrates in PAM and audit-dispatch rules.
5. Coverage gaps concentrate by subsystem: 43 of the 193 uncovered-everywhere
   rules belong to the audit configuration family, all within one source
   directory. They are 17% of the audit rules shipped, not the whole family,
   and every one of them is selected by exactly one profile — so the clustering
   is not independent of the breadth gradient in finding 6.
6. Negative test evidence tracks profile breadth monotonically: 18.5% of
   singly-selected rules lack it, against 2.7% of rules selected by six or more
   profiles. Singly-selected rules are 35% of the population and 68% of the
   gaps.
7. CIS membership is confounded with profile breadth — non-CIS rules are
   predominantly singly-selected — and the raw 3–9× CIS advantage falls to 2.7×
   once breadth is held at three profiles or more.
