## Context

#10369 asked what should happen when a test scenario's metadata and build reality diverge — there, a `# profiles` header naming a profile the rule is not part of. #10394 answered it by adding a warning to Automatus.

The `# platform` header has the same kind of divergence. `build_tests.py` already warns about it, but the warning is never seen.

## Why the warning is invisible

`build_tests.py` logs at `WARNING` when it skips a scenario as not applicable to the product. `--log-level` defaults to `ERROR`, and `cmake/SSGCommon.cmake:797` does not override it, so a normal `./build_product` prints nothing.

## What it hides

Measured on rhel10 at `63db46f8`:

- 806 scenarios dropped, across 146 rules
- 29 rules end up with no `.fail.sh` rendering at all
- 20 of those 29 do have negative scenarios on fedora or rhel9. Between them they hold 113 `.fail.sh` files, none of which covers rhel10.

## Not a transitional gap

152 scenarios name RHEL 8 and not RHEL 9; 140 name RHEL 9 and not RHEL 10. The older transition has the larger gap after four years, so it does not appear to close on its own. Oracle Linux 9 to 10 shows 153.

## What I am not claiming

This is not a bug report. Version-scoped scenarios are written deliberately: `audit_rules_privileged_commands_gpasswd` carries a matched pair, `rhel9_rhel10_auditctl_missing_execve.fail.sh` scoped to RHEL 9 and `rhel9_rhel10_auditctl_with_execve.fail.sh` scoped to RHEL 10, because the checktexts differ. Both are correct.

The counts above are a notation count, not a defect count, and `tests/README.md` documents `platform` correctly.

## Reproduction

```
git rev-parse HEAD
# 63db46f86de52486c7ca2cd430d478ce9c17e918

./build_product rhel10 --render-test-scenarios

PYTHONPATH=$PWD python3 build-scripts/build_tests.py \
  --log-level WARNING \
  --build-config-yaml build/build_config.yml \
  --resolved-rules-dir build/rhel10/rules \
  --output /tmp/warn/rhel10/tests \
  --product-yaml build/rhel10/product.yml 2>&1 | grep -c "not applicable"
# 806

diff <(ls /tmp/warn/rhel10/tests | sort) <(ls build/rhel10/tests | sort)
# no differences
```

The hand invocation produces a tree identical to the build's, so these warnings describe exactly what shipped.

## Ask

Would it be useful to surface this in a normal build — either the existing warning, or a per-product summary of which selected rules render no scenarios?

I have a script that produces the latter from build artifacts: https://github.com/balaramaa/compliance-check-coverage

Happy to open a PR if that would be welcome.

Filed as ComplianceAsCode/content#15437 on 2026-12-02.

Follow-on: PR ComplianceAsCode/content#15441, filed 2026-12-03 — renames two test scenarios for ensure_rtc_utc_configuration that _is_test_file() never recognised. Found via the ubuntu2404 measurement, which produced the only anomaly_unexplained row across four products.
