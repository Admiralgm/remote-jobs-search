"""Prescan: apply V6.0.0 mechanical stages to every fetched JD.
Outputs a compact per-JD brief so manual judgment scoring is fast and consistent.
NO scores are assigned here - per Scoring Mandate only the LLM scores manually.
"""
import json, re, os, glob

def load_jd(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    t = re.sub(r'\s+\n', '\n', t)
    return t

# --- HARD FILTERS (engine S3A) ---
HARD = {
 'HARD_NO_UKRAINE': r'\b(duty station|location)[^\n]{0,60}\bUkraine\b|\bKyiv\b|\bLviv\b',
 'HARD_NO_INTERNSHIP': r'\b(internship|intern position|unpaid|stipend only|volunteer)\b',
 'HARD_NO_NATIONALS_ONLY': r'\b(nationals? only|national officer|local hire|must be (a )?citizen of (?!.*Serbia))\b',
 'HARD_NO_BELOW_P3': r'\b(0\s*-\s*2 years|no experience required|entry[- ]level)\b',
}

# --- LANGUAGE PRESCAN (engine S1) ---
LANG_PATTERNS = {
 'German': r'\b(German|Deutsch)\b',
 'French': r'\bFrench\b',
 'Spanish': r'\bSpanish\b',
 'Arabic': r'\bArabic\b',
 'Dutch': r'\bDutch\b',
 'Italian': r'\bItalian\b',
 'Portuguese': r'\bPortuguese\b',
 'Japanese': r'\bJapanese\b',
 'Korean': r'\bKorean\b',
 'Mandarin': r'\bMandarin|Chinese\b',
 'Polish': r'\bPolish\b',
 'Russian': r'\bRussian\b',
}
# CV confirmed: Serbian native, English fluent, Russian fluent
CV_LANGS = {'English', 'Serbian', 'Russian'}
MANDATORY = r'(required|essential|must|fluen|native|C1|C2|proficien|business fluen)'
DESIRABLE = r'(asset|advantage|desirable|preferred|nice to have|a plus|bonus)'

def lang_scan(t):
    found = []
    tl = t.lower()
    for lang, pat in LANG_PATTERNS.items():
        for m in re.finditer(pat, t):
            s = max(0, m.start()-180); e = min(len(t), m.end()+180)
            ctx = t[s:e]
            cl = 'DESIRABLE' if re.search(DESIRABLE, ctx, re.I) else ('MANDATORY' if re.search(MANDATORY, ctx, re.I) else 'MENTION')
            if cl in ('MANDATORY','DESIRABLE'):
                found.append({'lang': lang, 'class': cl, 'cv_match': lang in CV_LANGS})
    # dedupe keep strongest
    best = {}
    for f in found:
        k = f['lang']
        if k not in best or (f['class']=='MANDATORY' and best[k]['class']!='MANDATORY'):
            best[k] = f
    return list(best.values())

def hard_check(t, meta):
    fired = []
    loc = (meta.get('meta','') + ' ' + meta.get('srcblock',''))
    for name, pat in HARD.items():
        if re.search(pat, t, re.I):
            # avoid false positive: Ukraine in a generic country list that includes Serbia
            if name == 'HARD_NO_UKRAINE' and re.search(r'Serbia', loc) and not re.search(r'Duty station[^\n]*Ukraine|Kyiv|Lviv', t, re.I):
                continue
            fired.append(name)
    return fired

files = sorted(glob.glob('jds/n*.txt'))
print("JD FILES:", len(files))

targets = json.load(open('targets_v2_indexed.json'))
tmap = {}
for t in targets:
    tmap[t.get('id','')] = t

briefs = []
for f in files:
    base = os.path.basename(f)
    parts = base.split('_')
    tid = "_".join(parts[:2]) if len(parts) >= 3 else parts[0]
    t = load_jd(f)
    meta = tmap.get(tid, {})
    langs = lang_scan(t)
    hard = hard_check(t, meta)
    gap = [l for l in langs if l['class']=='MANDATORY' and not l['cv_match']]
    briefs.append({
        'file': f, 'id': tid,
        'title': meta.get('title',''), 'company': meta.get('company',''),
        'tier': meta.get('tier',''), 'url': meta.get('url',''),
        'loc': meta.get('meta',''), 'salary': meta.get('salary',''),
        'chars': len(t),
        'hard_fired': hard,
        'lang_mandatory_gap': gap,
        'langs': langs,
    })

json.dump(briefs, open('prescan_v2.json','w'), ensure_ascii=False, indent=1)

from collections import Counter
print("HARD-flagged:", sum(1 for b in briefs if b['hard_fired']))
print("LANG-GAP flagged:", sum(1 for b in briefs if b['lang_mandatory_gap']))
print("Gaps:", Counter(tuple(g['lang'] for g in b['lang_mandatory_gap']) for b in briefs if b['lang_mandatory_gap']).most_common(8))
print("Short/gated (<1500 chars):", sum(1 for b in briefs if b['chars']<1500))
