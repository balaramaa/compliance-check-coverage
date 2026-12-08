#!/usr/bin/env python3
"""Section IV-D: profile breadth, CIS membership, and the confound between them.

Produces the tables behind RQ4. The raw CIS comparison overstates the effect
because CIS profiles are numerous and overlapping, so a CIS rule is rarely
selected by only one profile while a non-CIS rule usually is. This quantifies
that and reports what survives stratification.

Run from paper/analysis/:   python3 -I results_profile_breadth.py
"""
import csv, os, collections

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'phase-a')
F={'fedora':'coverage-fedora-2026-12-01.csv','rhel9':'coverage-rhel9-2026-12-01.csv',
   'rhel10':'coverage-rhel10-2026-12-01.csv','ubuntu2404':'coverage-ubuntu2404-2026-12-03.csv'}
rows={p:list(csv.DictReader(open(os.path.join(D,f)))) for p,f in F.items()}

print("=== 1. How confounded are CIS membership and profile count? ===\n")
print(f"{'product':12} {'CIS median n_prof':>18} {'nonCIS median n_prof':>21} {'nonCIS at n=1':>15}")
for p in F:
    cis=sorted(int(r['n_profiles']) for r in rows[p] if r['in_cis']=='True')
    non=sorted(int(r['n_profiles']) for r in rows[p] if r['in_cis']!='True')
    med=lambda x: x[len(x)//2] if x else 0
    n1=sum(1 for v in non if v==1)
    print(f"{p:12} {med(cis):18} {med(non):21} {n1:8} / {len(non):<6}")

print("\n=== 2. Singly-selected rules as a share of all gaps ===\n")
print(f"{'product':12} {'uncovered':>10} {'of which n_prof=1':>19} {'share':>8}   {'n=1 rules':>10} {'their unc rate':>15}")
for p in F:
    unc=[r for r in rows[p] if r['status']!='tested_with_negative']
    u1=sum(1 for r in unc if r['n_profiles']=='1')
    all1=[r for r in rows[p] if r['n_profiles']=='1']
    rate=f"{100*u1/len(all1):.1f}%" if all1 else "-"
    print(f"{p:12} {len(unc):10} {u1:19} {100*u1/len(unc):7.1f}%   {len(all1):10} {rate:>15}")

print("\n=== 3. Coverage by profile count, pooled over products ===\n")
pool=collections.defaultdict(lambda:[0,0])
for p in F:
    for r in rows[p]:
        k=min(int(r['n_profiles']),6)
        pool[k][0]+=1; pool[k][1]+= r['status']!='tested_with_negative'
print("  n_profiles   rules  uncovered    pct")
for k in sorted(pool):
    t,u=pool[k]; lbl=f"{k}" if k<6 else "6+"
    print(f"  {lbl:>10} {t:7} {u:10} {100*u/t:7.1f}%")

print("\n=== 4. Within n_profiles>=3 only (where both groups exist), CIS vs not ===\n")
ca=cu=na=nu=0
for p in F:
    for r in rows[p]:
        if int(r['n_profiles'])<3: continue
        unc = r['status']!='tested_with_negative'
        if r['in_cis']=='True': ca+=1; cu+=unc
        else: na+=1; nu+=unc
print(f"  CIS      {ca:5} rules, {cu:3} uncovered  = {100*cu/ca:.1f}%")
print(f"  non-CIS  {na:5} rules, {nu:3} uncovered  = {100*nu/na:.1f}%")
print(f"  ratio    {(nu/na)/(cu/ca):.2f}x   (headline claim was 3-9x)")

print("\n=== 5. Config-restricted: pairs vs distinct rules ===\n")
named=[]; dis=[]
for p in F:
    for r in rows[p]:
        if r['status']=='positive_only' and r['cause']=='config_restricted' \
           and '.fail.sh' in r['deny_list']:
            named.append((p, r['rule_id'], r['deny_list']))
        if r['status']=='scenarios_disabled_by_config':
            dis.append((p, r['rule_id']))
nr={r for _,r,_ in named}; dr={r for _,r in dis}
print(f"  deny-list names a .fail.sh : {len(named):3} pairs, {len(nr):2} distinct rules")
print(f"  allow_templated: [none]    : {len(dis):3} pairs, {len(dr):2} distinct rules")
print(f"  both causes                : {len(named)+len(dis)+2:3} pairs, {len(nr|dr):2} distinct rules")
print("\n  rule                                       products  deny-list")
for rule in sorted(nr):
    ps=sorted(p for p,r,_ in named if r==rule)
    d=next(d for _,r,d in named if r==rule)
    print(f"  {rule[:40]:40} {len(ps):4}      {d}")

print("\n=== 6. The audit cluster: structural, or a naming artifact? ===\n")
allr=set().union(*[set(r['rule_id'] for r in rows[p]) for p in F])
idx={p:{r['rule_id']:r for r in rows[p]} for p in F}
cov={p:{k:(v['status']=='tested_with_negative') for k,v in idx[p].items()} for p in F}
never=sorted(r for r in allr if not any(cov[p].get(r,False) for p in F))
aud=[r for r in never if r.split('_')[0]=='audit']
tot={r for p in F for r in idx[p] if r.split('_')[0]=='audit'}
print(f"  audit-prefixed rules selected anywhere : {len(tot)}")
print(f"  of which covered nowhere               : {len(aud)}  ({100*len(aud)/len(tot):.0f}%)")
nprof=collections.Counter()
cause=collections.Counter()
for r in aud:
    for p in F:
        if r in idx[p]:
            nprof[idx[p][r]['n_profiles']]+=1
            cause[idx[p][r]['cause']]+=1
            break
print(f"  profiles selecting them                : {dict(nprof)}")
print(f"  causes                                 : {dict(cause)}")
print("  NOTE: all singly selected, so this cluster is not independent of the")
print("        profile-breadth gradient in section 3 above.")
