import csv, os, collections
D='/home/claude/ccc/phase-a'
F={'fedora':'coverage-fedora-2026-12-01.csv','rhel9':'coverage-rhel9-2026-12-01.csv',
   'rhel10':'coverage-rhel10-2026-12-01.csv','ubuntu2404':'coverage-ubuntu2404-2026-12-03.csv'}
rows={p:list(csv.DictReader(open(os.path.join(D,f)))) for p,f in F.items()}
idx={p:{r['rule_id']:r for r in rows[p]} for p in F}
allr=set().union(*[set(idx[p]) for p in F])
cov={p:{k:(v['status']=='tested_with_negative') for k,v in idx[p].items()} for p in F}

incons=[r for r in sorted(allr)
        if any(cov[p].get(r) is True for p in F) and any(cov[p].get(r) is False for p in F)]
never=[r for r in sorted(allr) if not any(cov[p].get(r,False) for p in F)]

print(f"=== THE {len(incons)} INCONSISTENT RULES ===")
cz=collections.Counter()
for r in incons:
    for p in F:
        if r in idx[p] and not cov[p][r]: cz[idx[p][r]['cause']]+=1
print("cause on the product(s) where coverage is absent:")
for k,v in cz.most_common(): print(f"   {k:24} {v}")
print("\nexamples (rule : covered-on / not-covered-on [cause]):")
for r in incons[:14]:
    yes=[p for p in F if cov[p].get(r) is True]
    no=[(p, idx[p][r]['cause']) for p in F if cov[p].get(r) is False]
    print(f"  {r[:52]:52} + {','.join(yes):28} - {'; '.join(f'{p}[{c}]' for p,c in no)}")

print(f"\n=== THE {len(never)} NEVER-COVERED RULES ===")
sel=collections.Counter(sum(1 for p in F if r in idx[p]) for r in never)
print("selected by N products:", dict(sorted(sel.items())))
pref=collections.Counter(r.split('_')[0] for r in never)
print("\ntop rule-name prefixes among them:")
for k,v in pref.most_common(12): print(f"   {k:22} {v}")

print("\n=== never_authored: how concentrated? ===")
for p in F:
    na=[r['rule_id'] for r in rows[p] if r['cause']=='never_authored']
    pc=collections.Counter(r.split('_')[0] for r in na)
    top=", ".join(f"{k}({v})" for k,v in pc.most_common(5))
    print(f"  {p:12} n={len(na):4}  top: {top}")
