# Phase 0 - proof of concept, 27 November 2026

## Question

Does a CIS profile report a meaningful result for a control whose rule
was never selected into it?

## Method

Two builds of ComplianceAsCode rhel10 content, evaluated against the
same system:

    before : d3ddfcb28~1   (SSG 0.1.83) - prior to commit d3ddfcb28
    after  : d81a822bc9    (SSG 0.1.84) - master as of 27 Nov 2026

Commit d3ddfcb28, "Select package_chrony_installed for CIS RHEL 10
control 2.3.1", moved the rule from related_rules: to rules:.

    Profile : xccdf_org.ssgproject.content_profile_cis
    System  : RHEL 10, oscap 1.4.4
    State   : chrony package removed (dnf remove -y chrony)

## Result

Content check, via profile guides, no system interaction:

    package_chrony_installed  ABSENT  from before-guide
    package_chrony_installed  PRESENT in  after-guide

Live scan, same system, two minutes apart:

    before (10:21:04)  <result>notselected</result>, no <check> element
    after  (10:23:24)  <result>fail</result>, with OVAL <check> reference

See excerpt-before.xml and excerpt-after.xml.

## Observations

1. The rule reports notselected, NOT pass. OpenSCAP is honest about
   not having evaluated it.

2. XCCDF scoring excludes notselected rules, so the control does not
   appear as a failure and does not lower the compliance score. The
   score is inflated by omission, not by a false pass.

3. A rule-result carrying no <check> child element marks a rule that
   was never evaluated. This is machine-detectable and is the
   detection primitive for the Phase A harness.

## Limitation

The two datastreams differ by 43 files, not only by commit d3ddfcb28.
This demonstrates the phenomenon; it does not isolate that commit as
its sole cause. A controlled comparison - same content version, rule
selected versus not selected - is needed before publication.

## Reproducing

    git checkout -b poc-before d3ddfcb28~1
    ./build_product rhel10
    cp build/ssg-rhel10-ds.xml /tmp/ssg-before.xml

    git checkout master && git pull origin master
    ./build_product rhel10
    cp build/ssg-rhel10-ds.xml /tmp/ssg-after.xml

    dnf remove -y chrony

    oscap xccdf eval \
      --profile xccdf_org.ssgproject.content_profile_cis \
      --results /tmp/before-results.xml /tmp/ssg-before.xml

    oscap xccdf eval \
      --profile xccdf_org.ssgproject.content_profile_cis \
      --results /tmp/after-results.xml /tmp/ssg-after.xml

Raw results and HTML reports are excluded from this repository by
.gitignore - they total about 62 MB and are regenerable from the
commands above.
