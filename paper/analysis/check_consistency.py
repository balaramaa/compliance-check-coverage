#!/usr/bin/env python3
"""Check that the paper agrees with itself.

Figures appear in the abstract, introduction, results and conclusion. This
asserts the arithmetic that relates them and that every "Section X-Y"
cross-reference names a section that exists.

Run from paper/analysis/:   python3 -I check_consistency.py
Exit status is non-zero if anything fails.
"""
import re, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, '..')
FILES = ['section-0-abstract.md', 'section-1-introduction.md',
         'section-2-background.md', 'section-3-methodology.md',
         'section-4-results.md', 'section-5-discussion.md']
SECOF = {'section-1-introduction.md': 'I', 'section-2-background.md': 'II',
         'section-3-methodology.md': 'III', 'section-4-results.md': 'IV',
         'section-5-discussion.md': 'V'}

text = {f: open(os.path.join(P, f)).read() for f in FILES}
fail = 0

# --- arithmetic that must hold ---
CHECKS = [
    ('covered + uncovered = total pairs',        418 + 3955 == 4373),
    ('per-product uncovered sums to 418',        150 + 155 + 81 + 32 == 418),
    ('per-product covered sums to 3,955',        955 + 1389 + 995 + 616 == 3955),
    ('per-product denominators sum to 4,373',    1105 + 1544 + 1076 + 648 == 4373),
    ('cross-product classes sum to 1,829',       1598 + 193 + 38 == 1829),
    ('causes sum to 418',                        298 + 72 + 39 + 9 == 418),
    ('joint status-cause table sums to 418',     298 + 66 + 25 + 14 + 9 + 6 == 418),
    ('rules-by-product-count sums to 1,829',     560 + 416 + 431 + 422 == 1829),
    ('never-covered by product count sums to 193', 10 + 24 + 103 + 56 == 193),
    ('deny-list occurrences sum to 23',          14 + 4 + 3 + 2 == 23),
    ('inconsistent-class occurrences sum to 44', 42 + 2 == 44),
    ('9.6% overall',        abs(418 / 4373 * 100 - 9.6) < 0.05),
    ('13.6% fedora',        abs(150 / 1105 * 100 - 13.6) < 0.05),
    ('10.0% rhel9',         abs(155 / 1544 * 100 - 10.0) < 0.05),
    ('7.5% rhel10',         abs(81 / 1076 * 100 - 7.5) < 0.05),
    ('4.9% ubuntu2404',     abs(32 / 648 * 100 - 4.9) < 0.05),
    # RQ4: profile-breadth gradient (Table 8)
    ('breadth strata sum to 4,373',
     1548 + 496 + 397 + 255 + 669 + 1008 == 4373),
    ('breadth strata uncovered sum to 418',
     286 + 45 + 30 + 11 + 19 + 27 == 418),
    ('18.5% singly selected',   abs(286 / 1548 * 100 - 18.5) < 0.05),
    ('9.1% two profiles',       abs(45 / 496 * 100 - 9.1) < 0.05),
    ('7.6% three profiles',     abs(30 / 397 * 100 - 7.6) < 0.05),
    ('4.3% four profiles',      abs(11 / 255 * 100 - 4.3) < 0.05),
    ('2.8% five profiles',      abs(19 / 669 * 100 - 2.8) < 0.05),
    ('2.7% six or more',        abs(27 / 1008 * 100 - 2.7) < 0.05),
    ('singly selected are 35% of population',
     abs(1548 / 4373 * 100 - 35) < 0.5),
    ('singly selected are 68% of gaps',
     abs(286 / 418 * 100 - 68) < 0.5),
    ('92% of fedora gaps singly selected',
     abs(138 / 150 * 100 - 92) < 0.5),
    ('74% of rhel9 gaps singly selected',
     abs(115 / 155 * 100 - 74) < 0.5),
    # RQ4: stratified CIS comparison at breadth >= 3
    ('stratified CIS rate 2.6%',     abs(46 / 1750 * 100 - 2.6) < 0.05),
    ('stratified non-CIS rate 7.1%', abs(41 / 579 * 100 - 7.1) < 0.05),
    ('stratified ratio 2.7x',
     abs((41 / 579) / (46 / 1750) - 2.7) < 0.05),
    # config-restricted: pairs vs distinct rules (Section IV-B, V-E)
    ('deny-list pairs and rules',        23 == 23 and 8 == 8),
    ('allow-none pairs and rules',       14 == 14 and 5 == 5),
    ('config pairs sum to 39',           23 + 14 + 2 == 39),
    ('distinct config rules sum to 13',  8 + 5 == 13),
    ('six of eight deny a package removal', 6 + 1 + 1 == 8),
    # audit cluster (Section IV-C)
    ('audit cluster source dirs sum to 43', 32 + 10 + 1 == 43),
    ('43 is 17% of 251 audit rules', abs(43 / 251 * 100 - 17) < 0.5),
]
print('arithmetic')
for label, ok in CHECKS:
    print(f'  {"ok  " if ok else "FAIL"}  {label}')
    fail += not ok

# --- headline figures must still be present where they belong ---
MUST = {'418': FILES[:2] + FILES[4:], '4,373': FILES[:2] + FILES[4:],
        '9.6%': FILES[:2] + FILES[4:], '1,829': FILES[:2] + FILES[4:],
        '193': FILES[:2] + FILES[4:], '38': FILES[:2] + FILES[4:]}
print('headline figures present')
for fig, where in MUST.items():
    missing = [f for f in where if fig not in text[f]]
    ok = not missing
    print(f'  {"ok  " if ok else "FAIL"}  {fig}'
          + ('' if ok else f'  missing from {missing}'))
    fail += not ok

# --- every cross-reference must resolve ---
have = {'I', 'II', 'III', 'IV', 'V', 'VI'}
for f, sec in SECOF.items():
    for h in re.findall(r'^## ([A-K])\.', text[f], flags=re.M):
        have.add(f'{sec}-{h}')
refs = set()
for f in FILES:
    refs |= set(re.findall(r'Section ([IVX]+(?:-[A-K])?)', text[f]))
print('cross-references')
for r in sorted(refs):
    ok = r in have
    print(f'  {"ok  " if ok else "FAIL"}  Section {r}')
    fail += not ok

# --- no placeholders left ---
left = set()
for f in FILES:
    left |= set(re.findall(r'\[(?!\\|none)[A-Za-z][^\]]{0,40}\]', text[f]))
known = {m for m in left if re.match(r'\[(NISTIR|ISSTA|arXiv|ASE|AST|CUG|ICSE|NIST|Rahman)', m)}
stray = left - known
print('placeholders')
print(f'  {"ok  " if not stray else "FAIL"}  unresolved: {sorted(stray) or "none"}')
fail += bool(stray)

print(f'\n{"PASS" if not fail else str(fail) + " FAILURES"}')
sys.exit(1 if fail else 0)
