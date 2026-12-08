import csv, os, collections
D='/home/claude/ccc/phase-a'
F={'fedora':'coverage-fedora-2026-12-01.csv','rhel9':'coverage-rhel9-2026-12-01.csv',
   'rhel10':'coverage-rhel10-2026-12-01.csv','ubuntu2404':'coverage-ubuntu2404-2026-12-03.csv'}
rows={p:list(csv.DictReader(open(os.path.join(D,f)))) for p,f in F.items()}

print("=== positive_only + config_restricted : what was denied? ===")
denyfail=0; denyany=0; allow_none=0; seen=collections.Counter()
for p in F:
    for r in rows[p]:
        if r['status']=='positive_only' and r['cause']=='config_restricted':
            denyany+=1
            d=r['deny_list']; a=r['allow_list']
            if '.fail.sh' in d: denyfail+=1
            if a.strip().lower() in ('none','[none]'): allow_none+=1
            seen[(d or '(empty)')[:70]]+=1
print(f"  total such rules (across products) : {denyany}")
print(f"  whose deny-list names a .fail.sh   : {denyfail}")
print(f"  whose allow-list is 'none'         : {allow_none}")
print("  distinct deny-lists:")
for k,v in seen.most_common(8): print(f"     {v:3}x  {k}")

print("\n=== scenarios_disabled_by_config (14) : allow/deny ===")
for p in F:
    for r in rows[p]:
        if r['status']=='scenarios_disabled_by_config':
            print(f"  {p:11} {r['rule_id'][:40]:40} allow=[{r['allow_list'][:28]}] deny=[{r['deny_list'][:28]}] tmpl={r['n_template_scenarios']}")

print("\n=== positive_only + platform_filtered (6) ===")
for p in F:
    for r in rows[p]:
        if r['status']=='positive_only' and r['cause']=='platform_filtered':
            print(f"  {p:11} {r['rule_id'][:44]:44} pass={r['n_pass']} tmpl={r['n_template_scenarios']} src={r['n_source_scenarios']}")
