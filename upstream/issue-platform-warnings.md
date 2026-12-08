# [TITLE: name the ask, not a problem. Something like
#  "Scenario platform-filtering warnings are suppressed in the default build"]

## Context

[2-3 sentences. #10369 asked what should happen when a scenario's metadata
and build reality diverge - there, the `profiles` header. #10394 answered it
by adding a warning. The `platform` header has the same kind of divergence
and build_tests.py already warns about it, but the warning is never seen.]

## Why the warning is invisible

[2 sentences + the code pointers. build_tests.py logs at WARNING when it
skips a scenario; --log-level defaults to ERROR; cmake/SSGCommon.cmake:797
does not override it. So a normal ./build_product prints nothing.]

## What it is hiding

[Your numbers, as a short list. 806 scenarios dropped for rhel10 across 146
rules. 29 rules left with no .fail.sh at all. 20 of those have negative
evidence on fedora or rhel9 but not here - between them they hold 113
.fail.sh scenarios, none covering rhel10.]

## Not a transitional gap

[3 sentences. 152 scenarios name RHEL 8 and not RHEL 9; 140 name RHEL 9 and
not RHEL 10. The older transition's gap is the larger one after four years,
so this does not close on its own.]

## What I am not claiming

[Short paragraph, and write this one carefully. Version-scoped scenarios are
deliberate - cite audit_rules_privileged_commands_gpasswd and its
rhel9_rhel10_* matched pair by name. The counts above are a notation count,
not a defect count. The mechanism works as designed and tests/README.md
documents it correctly.]

## Reproduction
