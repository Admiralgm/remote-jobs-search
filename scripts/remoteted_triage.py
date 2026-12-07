import json, re, sys

rows = json.load(open('all_srb_jobs_v2.json'))
print("TOTAL SРБ Ads:", len(rows))

# --- exclusion first (noise) ---
EXCL = re.compile(r'\b(intern|internship|praksa|pripravnik|junior|entry[- ]?level|graduate|student|'
                  r'trainee|apprentice|assistant|asistent|representative|predstavnik|'
                  r'customer service rep|sales rep|agent|tehnicar|tehničar|technician|operator|'
                  r'cashier|receptionist|sekretarica|kurir|driver|vozač|cleaner|warehouse)\b', re.I)

# --- seniority tiers ---
T1 = re.compile(r'\b(chief|cto|cio|coo|ceo|cfo|ciso|vice president|vp|'
                r'head of|head |direktor|direktorka|glavni|glavna|rukovodilac)\b', re.I)
T2 = re.compile(r'\b(director|directeur|principal|distinguished|executive|'
                r'partner|practice lead|delivery lead)\b', re.I)
T3 = re.compile(r'\b(manager|menadžer|menadzer|lead|leader|senior|sr\.?|arhitekta|architect|'
                r'konsultant|consultant|strateg|strategy|advisor|savetnik|expert|ekspert|'
                r'owner|owner of|specialist iv|specialist iii)\b', re.I)

out = {'T1': [], 'T2': [], 'T3': [], 'EXCLUDED': [], 'UNCLASSIFIED': []}
for r in rows:
    t = r.get('title', '')
    if EXCL.search(t) and not (T1.search(t) or T2.search(t)):
        out['EXCLUDED'].append(r)
    elif T1.search(t):
        out['T1'].append(r)
    elif T2.search(t):
        out['T2'].append(r)
    elif T3.search(t):
        out['T3'].append(r)
    else:
        out['UNCLASSIFIED'].append(r)

for k in ['T1','T2','T3','EXCLUDED','UNCLASSIFIED']:
    print(f"{k}: {len(out[k])}")

json.dump(out, open('triage_v2.json','w'), ensure_ascii=False, indent=1)

print("\n=== T1 ===")
for r in out['T1']:
    print(f"  {r['title'][:60]:60} | {r['company'][:22]:22} | {r['meta'][:46]}")
print("\n=== T2 ===")
for r in out['T2']:
    print(f"  {r['title'][:60]:60} | {r['company'][:22]:22} | {r['meta'][:46]}")
print("\n=== T3 (count only) ===", len(out['T3']))
