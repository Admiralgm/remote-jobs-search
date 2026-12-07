import json, re

tri = json.load(open('triage_v2.json'))
rows = json.load(open('all_srb_jobs.json'))

# dedupe by title+company
seen = {}
for r in rows:
    k = (r['title'].strip().lower(), r['company'].strip().lower())
    if k not in seen:
        seen[k] = r
uniq = list(seen.values())
print("unique title+company:", len(uniq))

# Domain gate for T3: only keep T3 whose title matches User's domains
DOMAIN = re.compile(r'\b(ai|data|digital|telecom|telco|network|infrastruct|fintech|payment|'
                    r'transform|ict|connect|program|programme|project|product|architect|'
                    r'engineer(ing)? manager|operations|platform|cloud|technolog|consult|'
                    r'integration|automation|analytics|machine learning|ml|cyber|security)\b', re.I)

# Noise exclusion (these slip into T1/T2 via "chief"/"head" words)
NOISE = re.compile(r'\b(assistant|medical officer|nurse|attorney|counsel|recruit|talent|'
                   r'resume submission|freight|truckload|driver|nanny|tutor|teacher|'
                   r'nurse|pharmac|dental|therapist|clinical|caregiver)\b', re.I)

def keep(r):
    t = r['title']
    if NOISE.search(t):
        return False
    return True

t1 = [r for r in tri['T1'] if keep(r)]
t2 = [r for r in tri['T2'] if keep(r)]
t3 = [r for r in tri['T3'] if keep(r) and DOMAIN.search(r['title'])]

print(f"T1 kept {len(t1)} | T2 kept {len(t2)} | T3 domain-filtered {len(t3)}")

# dedupe combined
allt, seen2 = [], set()
for r in t1 + t2 + t3:
    k = (r['title'].strip().lower(), r['company'].strip().lower())
    if k in seen2:
        continue
    seen2.add(k)
    r['tier'] = 'T1' if r in t1 else ('T2' if r in t2 else 'T3')
    allt.append(r)
print("TOTAL TARGETS:", len(allt))

json.dump(allt, open('targets_v2.json','w'), ensure_ascii=False, indent=1)

from collections import Counter
print(Counter(r['tier'] for r in allt))
print("--- sample T3 domain matches ---")
for r in t3[:15]:
    print("  ", r['title'][:65], "|", r['company'][:20])
