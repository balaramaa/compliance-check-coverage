#!/usr/bin/env python3
"""Measure per-product test-scenario coverage in ComplianceAsCode/content.

Reads build artifacts, not source, because template test scenarios are
rendered and then filtered by product applicability at build time.
"""

import argparse
import csv
import datetime
import glob
import json
import os
import subprocess
import sys
from collections import Counter

try:
    import yaml           # required to build content, so always present
except ImportError:
    sys.exit("ERROR: PyYAML is needed to read tests/test_config.yml")

# build_tests.py:_is_test_file - the authoritative scenario suffixes
SCENARIO_SUFFIXES = (".pass.sh", ".fail.sh", ".notapplicable.sh")

SHARED_DIR = "shared"
TEST_CONFIG = "test_config.yml"

STATUS_ORDER = [
    "tested_with_negative",
    "positive_only",
    "notapplicable_only",
    "scenarios_disabled_by_config",
    "scenarios_all_filtered",
    "no_scenarios_anywhere",
    "anomaly_unexplained",
]

CAUSE_ORDER = [
    "has_negative_evidence",
    "config_restricted",
    "platform_filtered",
    "no_negative_authored",
    "never_authored",
]

CSV_FIELDS = [
    "rule_id", "status", "cause", "template",
    "n_pass", "n_fail", "n_notapplicable", "n_other_files",
    "n_source_scenarios", "n_template_scenarios",
    "test_config_restricts", "allow_list", "deny_list",
    "in_cis", "n_profiles", "profiles",
]


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("content_root",
                   help="path to a built ComplianceAsCode/content checkout")
    p.add_argument("product",
                   help="product id, e.g. fedora, rhel9, rhel10")
    p.add_argument("--csv", default=None,
                   help="output CSV path (default: coverage-<product>-<date>.csv)")
    return p.parse_args()


def content_sha(root):
    try:
        out = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"],
                             capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except Exception:
        return "unknown"


def load_profiles(profiles_dir):
    """Map each selected rule id to the sorted list of profiles selecting it."""
    rule_profiles = {}
    profile_counts = {}
    for path in sorted(glob.glob(os.path.join(profiles_dir, "*.profile"))):
        name = os.path.basename(path)[:-len(".profile")]
        with open(path) as fh:
            data = json.load(fh)
        count = 0
        for sel in data["selections"]:
            if "=" in sel:
                continue
            if sel.startswith("!"):
                sys.exit("ERROR: negated selection %r in profile %s" % (sel, name))
            rule_profiles.setdefault(sel, set()).add(name)
            count += 1
        profile_counts[name] = count
    return {r: sorted(p) for r, p in rule_profiles.items()}, profile_counts


def load_tested(tests_dir):
    """Return (rule ids with a rendered test directory, excluded entry names)."""
    tested, excluded = set(), []
    for entry in sorted(os.listdir(tests_dir)):
        if not os.path.isdir(os.path.join(tests_dir, entry)):
            excluded.append("%s (not a directory)" % entry)
        elif entry == SHARED_DIR:
            excluded.append("%s (shared helpers, not a rule)" % entry)
        else:
            tested.add(entry)
    return tested, excluded


def count_scenarios(tests_dir, rule_id):
    """Count rendered scenarios for one rule, by suffix."""
    counts = {"n_pass": 0, "n_fail": 0, "n_notapplicable": 0,
              "n_other_files": 0}
    rule_dir = os.path.join(tests_dir, rule_id)
    if not os.path.isdir(rule_dir):
        return counts
    for name in os.listdir(rule_dir):
        if name.endswith(".pass.sh"):
            counts["n_pass"] += 1
        elif name.endswith(".fail.sh"):
            counts["n_fail"] += 1
        elif name.endswith(".notapplicable.sh"):
            counts["n_notapplicable"] += 1
        else:
            counts["n_other_files"] += 1
    return counts


def load_rule_meta(rules_dir, root, rule_id):
    """Return (template name or '', source rule directory or '')."""
    path = os.path.join(rules_dir, rule_id + ".json")
    if not os.path.isfile(path):
        return "", ""
    with open(path) as fh:
        data = json.load(fh)
    template = (data.get("template") or {}).get("name") or ""
    loc = data.get("definition_location") or ""
    if loc and not os.path.isabs(loc):
        loc = os.path.join(root, loc)
    return template, (os.path.dirname(loc) if loc else "")


def count_dir_scenarios(path):
    """Count scenario files directly in a directory. Never recursive."""
    if not path or not os.path.isdir(path):
        return 0
    return sum(1 for n in os.listdir(path)
               if n.endswith(SCENARIO_SUFFIXES)
               and os.path.isfile(os.path.join(path, n)))


def load_template_scenarios(templates_dir):
    """Count scenarios shipped by each template.

    Only directories are templates; shared/templates also holds loose files
    such as extra_ovals.yml, which must not be counted as templates.
    """
    out = {}
    if not os.path.isdir(templates_dir):
        return out
    for name in sorted(os.listdir(templates_dir)):
        tdir = os.path.join(templates_dir, name)
        if not os.path.isdir(tdir):
            continue
        out[name] = count_dir_scenarios(os.path.join(tdir, "tests"))
    return out


def load_test_config(source_rule_dir):
    """Return (restricts, allow_list, deny_list) from tests/test_config.yml.

    ssg.utils.select_templated_tests removes any scenario named in
    deny_templated_scenarios, then - if allow_templated_scenarios is
    non-empty - keeps only scenarios named in it. An allow-list naming
    something that matches no scenario (the 'none' idiom) therefore
    disables every templated scenario for the rule.
    """
    if not source_rule_dir:
        return False, [], []
    path = os.path.join(source_rule_dir, "tests", TEST_CONFIG)
    if not os.path.isfile(path):
        return False, [], []
    try:
        with open(path) as fh:
            cfg = yaml.safe_load(fh) or {}
    except Exception:
        return False, [], []
    allow = list(cfg.get("allow_templated_scenarios") or [])
    deny = list(cfg.get("deny_templated_scenarios") or [])
    return bool(allow or deny), allow, deny


def classify(counts, rendered_dir_exists, n_source, n_template, restricts):
    """Assign exactly one status. Branch order is significant.

    n_source / n_template are checked BEFORE rendered_dir_exists: a rule can
    have a rendered directory containing only a helper file, which must not
    mask the fact that its scenarios exist elsewhere and none applied here.
    """
    if counts["n_fail"] > 0:
        return "tested_with_negative"
    if counts["n_pass"] > 0:
        return "positive_only"
    if counts["n_notapplicable"] > 0:
        return "notapplicable_only"
    if n_template > 0 and restricts:
        return "scenarios_disabled_by_config"
    if n_source > 0 or n_template > 0:
        return "scenarios_all_filtered"
    if rendered_dir_exists:
        return "anomaly_unexplained"
    return "no_scenarios_anywhere"


def attribute_cause(counts, n_source, n_template, restricts):
    """Why does this rule lack negative evidence?"""
    if counts["n_fail"] > 0:
        return "has_negative_evidence"
    available = n_source + n_template
    rendered = (counts["n_pass"] + counts["n_fail"]
                + counts["n_notapplicable"])
    if available == 0:
        return "never_authored"
    if available > rendered:
        return "config_restricted" if restricts else "platform_filtered"
    return "no_negative_authored"


def main():
    args = parse_args()
    root = os.path.abspath(args.content_root)
    product = args.product
    today = datetime.date.today().isoformat()
    csv_path = args.csv or "coverage-%s-%s.csv" % (product, today)

    build_dir = os.path.join(root, "build", product)
    rules_dir = os.path.join(build_dir, "rules")
    profiles_dir = os.path.join(build_dir, "profiles")
    tests_dir = os.path.join(build_dir, "tests")
    templates_dir = os.path.join(root, "shared", "templates")

    for d in (rules_dir, profiles_dir, tests_dir):
        if not os.path.isdir(d):
            sys.exit("ERROR: missing %s\n"
                     "Did you run: ./build_product %s --render-test-scenarios ?"
                     % (d, product))

    print("=" * 72)
    print("test-scenario coverage measurement")
    print("=" * 72)
    print("date          : %s" % today)
    print("content root  : %s" % root)
    print("content SHA   : %s" % content_sha(root))
    print("product       : %s" % product)
    print("build command : ./build_product %s --render-test-scenarios" % product)
    print()

    rule_profiles, profile_counts = load_profiles(profiles_dir)
    selected = set(rule_profiles)
    print("profiles found: %d" % len(profile_counts))
    for name in sorted(profile_counts):
        print("   %-40s %5d rule selections" % (name, profile_counts[name]))
    print()
    print("DENOMINATOR: rules selected by at least one profile: %d"
          % len(selected))

    tested, excluded = load_tested(tests_dir)
    print("rendered test directories  : %d" % len(tested))
    print("excluded from that count   : %s"
          % (", ".join(excluded) if excluded else "none"))
    print("tested but selected by none: %d" % len(tested - selected))
    print()

    template_scenarios = load_template_scenarios(templates_dir)
    shipping = sum(1 for v in template_scenarios.values() if v > 0)
    print("templates: %d total, %d ship scenarios, %d do not"
          % (len(template_scenarios), shipping,
             len(template_scenarios) - shipping))
    print()

    rows = []
    for r in sorted(selected):
        template, src_dir = load_rule_meta(rules_dir, root, r)
        counts = count_scenarios(tests_dir, r)
        n_source = count_dir_scenarios(os.path.join(src_dir, "tests")
                                       if src_dir else "")
        n_template = template_scenarios.get(template, 0) if template else 0
        restricts, allow, deny = load_test_config(src_dir)
        profs = rule_profiles[r]
        rows.append({
            "rule_id": r,
            "status": classify(counts, r in tested, n_source, n_template,
                               restricts),
            "cause": attribute_cause(counts, n_source, n_template, restricts),
            "template": template,
            "n_pass": counts["n_pass"],
            "n_fail": counts["n_fail"],
            "n_notapplicable": counts["n_notapplicable"],
            "n_other_files": counts["n_other_files"],
            "n_source_scenarios": n_source,
            "n_template_scenarios": n_template,
            "test_config_restricts": restricts,
            "allow_list": ";".join(str(a) for a in allow),
            "deny_list": ";".join(str(d) for d in deny),
            "in_cis": any(p.startswith("cis") for p in profs),
            "n_profiles": len(profs),
            "profiles": ";".join(profs),
        })

    totals = Counter()
    for row in rows:
        for k in ("n_pass", "n_fail", "n_notapplicable", "n_other_files"):
            totals[k] += row[k]
    print("scenario totals across all %d selected rules:" % len(rows))
    for k in ("n_pass", "n_fail", "n_notapplicable", "n_other_files"):
        print("   %-18s %5d" % (k, totals[k]))
    print()

    hist = Counter(row["status"] for row in rows)
    assert sum(hist.values()) == len(rows), "status counts do not sum to rows"
    assert set(hist) <= set(STATUS_ORDER), "unexpected status value"
    print("status histogram:")
    for s in STATUS_ORDER:
        print("   %-30s %5d   %5.1f%%"
              % (s, hist[s], 100.0 * hist[s] / len(rows)))
    print("   %-30s %5d" % ("TOTAL", sum(hist.values())))
    print()

    chist = Counter(row["cause"] for row in rows)
    assert sum(chist.values()) == len(rows), "cause counts do not sum to rows"
    assert set(chist) <= set(CAUSE_ORDER), "unexpected cause value"
    print("cause histogram (why negative evidence is absent):")
    for c in CAUSE_ORDER:
        print("   %-30s %5d   %5.1f%%"
              % (c, chist[c], 100.0 * chist[c] / len(rows)))
    print("   %-30s %5d" % ("TOTAL", sum(chist.values())))
    print()

    with_fail = hist["tested_with_negative"]
    no_neg = len(rows) - with_fail
    print("HEADLINE: selected rules with at least one .fail.sh : %d" % with_fail)
    print("HEADLINE: selected rules with NO negative evidence  : %d  (%.1f%%)"
          % (no_neg, 100.0 * no_neg / len(rows)))
    print()

    print("per-profile: rules selected with no negative evidence")
    print("   %-24s %8s %8s %8s" % ("profile", "selected", "no_neg", "pct"))
    for name in sorted(profile_counts):
        sel_n = profile_counts[name]
        bad = sum(1 for row in rows
                  if name in row["profiles"].split(";")
                  and row["cause"] != "has_negative_evidence")
        print("   %-24s %8d %8d %7.1f%%"
              % (name, sel_n, bad, 100.0 * bad / sel_n if sel_n else 0.0))
    print()

    print("cross-tab: status x in_cis")
    print("   %-30s %8s %8s" % ("status", "in_cis", "not_cis"))
    for s in STATUS_ORDER:
        a = sum(1 for row in rows if row["status"] == s and row["in_cis"])
        b = sum(1 for row in rows if row["status"] == s and not row["in_cis"])
        print("   %-30s %8d %8d" % (s, a, b))
    print()

    print("rules whose negative evidence was removed by configuration (%d):"
          % chist["config_restricted"])
    for row in rows:
        if row["cause"] == "config_restricted":
            print("   %-50s tmpl=%d rendered_pass=%d allow=[%s] deny=[%s]"
                  % (row["rule_id"], row["n_template_scenarios"],
                     row["n_pass"], row["allow_list"], row["deny_list"]))
    print()

    with open(csv_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_FIELDS)
        w.writeheader()
        for row in rows:
            w.writerow({k: row[k] for k in CSV_FIELDS})
    with open(csv_path) as fh:
        lines = sum(1 for _ in fh)
    print("wrote %s  (%d lines = 1 header + %d rows)"
          % (csv_path, lines, len(rows)))
    assert lines == len(rows) + 1, "CSV line count does not match row count"
    print()


if __name__ == "__main__":
    main()
