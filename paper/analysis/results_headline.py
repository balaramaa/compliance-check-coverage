import csv, os, collections
D='/home/claude/ccc/phase-a'
F={'fedora':'coverage-fedora-2026-12-01.csv',
   'rhel9':'coverage-rhel9-2026-12-01.csv',
   'rhel10':'coverage-rhel10-2026-12-01.csv',
   'ubuntu2404':'coverage-ubuntu2404-2026-12-03.csv'}
rows={}
for p,f in F.items():
    with open(os.path.join(D,f)) as fh:
        rows[p]=list(csv.DictReader(fh))

STAT=['tested_with_negative','positive_only','notapplicable_only',
      'scenarios_disabled_by_config','scenarios_all_filtered',
      'no_scenarios_anywhere','anomaly_unexplained']
CAUSE=['has_negative_evidence','config_restricted','platform_filtered',
       'no_negative_authored','never_authored']

print("=== PER-PRODUCT ===")
print(f"{'product':12} {'N':>6} {'covered':>8} {'no_neg':>7} {'pct_no_neg':>11}")
tot={}
for p in F:
    n=len(rows[p]); cov=sum(1 for r in rows[p] if r['status']=='tested_with_negative')
    tot[p]=(n,cov,n-cov)
    print(f"{p:12} {n:6} {cov:8} {n-cov:7} {100*(n-cov)/n:10.1f}%")

print("\n=== STATUS x PRODUCT (counts) ===")
print(f"{'status':32} " + " ".join(f"{p:>11}" for p in F))
for s in STAT:
    line=f"{s:32} "
    for p in F:
        c=sum(1 for r in rows[p] if r['status']==s); line+=f"{c:>11} "
    print(line)

print("\n=== CAUSE x PRODUCT (counts) ===")
print(f"{'cause':26} " + " ".join(f"{p:>11}" for p in F))
for c in CAUSE:
    line=f"{c:26} "
    for p in F:
        k=sum(1 for r in rows[p] if r['cause']==c); line+=f"{k:>11} "
    print(line)

# cross product
allr=set()
for p in F: allr |= {r['rule_id'] for r in rows[p]}
cov={p:{r['rule_id']: (r['status']=='tested_with_negative') for r in rows[p]} for p in F}

never=[r for r in sorted(allr) if not any(cov[p].get(r,False) for p in F)]
incons=[r for r in sorted(allr)
        if any(cov[p].get(r) is True for p in F) and any(cov[p].get(r) is False for p in F)]
everywhere=[r for r in sorted(allr) if all(cov[p].get(r,True) for p in F)]

print(f"\n=== CROSS-PRODUCT ===")
print(f"distinct rules selected on >=1 product : {len(allr)}")
print(f"no negative evidence on ANY product    : {len(never)}")
print(f"covered somewhere, not covered elsewhere: {len(incons)}")
print(f"covered on every product that selects it: {len(everywhere)}")

# how many products select each rule
nsel=collections.Counter()
for r in allr:
    nsel[sum(1 for p in F if r in cov[p])]+=1
print("\nrules by number of products selecting them:")
for k in sorted(nsel): print(f"  {k} product(s): {nsel[k]}")

# causes of the 'never covered anywhere' set
print("\ncauses for the rules with no negative evidence anywhere (per product occurrence):")
cc=collections.Counter()
for r in never:
    for p in F:
        for row in rows[p]:
            if row['rule_id']==r: cc[row['cause']]+=1; break
for k,v in cc.most_common(): print(f"  {k:24} {v}")

# templates
print("\n=== TEMPLATED vs LOCAL among uncovered ===")
for p in F:
    unc=[r for r in rows[p] if r['status']!='tested_with_negative']
    t=sum(1 for r in unc if r['template']); print(f"  {p:12} uncovered={len(unc):4}  of which templated={t:4}")

# in_cis
print("\n=== CIS vs non-CIS coverage ===")
for p in F:
    ic=[r for r in rows[p] if r['in_cis']=='True']
    nc=[r for r in rows[p] if r['in_cis']!='True']
    f1=sum(1 for r in ic if r['status']!='tested_with_negative')
    f2=sum(1 for r in nc if r['status']!='tested_with_negative')
    a=f"{100*f1/len(ic):.1f}%" if ic else "n/a"
    b=f"{100*f2/len(nc):.1f}%" if nc else "n/a"
    print(f"  {p:12} in_cis n={len(ic):4} no_neg={f1:3} ({a:>6})   not_cis n={len(nc):4} no_neg={f2:3} ({b:>6})")
