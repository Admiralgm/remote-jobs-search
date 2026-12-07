"""Refined candidate ranking aligned to V6.0.0 P1 domain caps.
IDENTIFICATION ONLY - no compatibility scores assigned (Scoring Mandate).
"""
import json, re

rows = json.load(open('shortlist_v2.json'))

# domain caps from engine
CAP = {
 'telecom_connectivity': 25, 'ai_agentic': 25, 'fintech_payments': 22, 'edtech': 22,
 'exec_ops': 20, 'healthcare': 20, 'digital_transform': 20, 'ict_cio': 18,
 'data_analytics': 18, 'program_mgmt': 18,
}
PATS = {
 'telecom_connectivity': r'\b(telecom|telco|mvno|mvne|isp|fibre|fiber|undersea|submarine|capacity|wholesale|iru|backhaul|sdh|gpon|fttx|5g|4g|connectivity|broadband|satellite|vsat)\b',
 'ai_agentic': r'\b(ai agents?|agentic|llm|large language|generative ai|genai|mcp|model context protocol|rag|retrieval[- ]augmented|ai strategy|ai transformation|ai adoption|ai governance|ai platform|ai engineer)\b',
 'fintech_payments': r'\b(fintech|payment|payments|mobile money|wallet|psp|acquiring|transaction|billing|remittance|merchant|open banking|stablecoin)\b',
 'edtech': r'\b(edtech|e[- ]learning|lms|learning management|moodle|canvas|curriculum|school|education technology|k-12|k12|student)\b',
 'exec_ops': r'\b(chief operating|coo|operations director|head of operations|general manager|country manager|managing director|p&l|operational excellence|business operations|global operations)\b',
 'healthcare': r'\b(healthcare|health tech|medical|clinical|hospital|pharma|patient)\b',
 'digital_transform': r'\b(digital transformation|digital strategy|transformation lead|digitalisation|digitization|modernization)\b',
 'ict_cio': r'\b(cio|chief information|ict|it director|head of it|it strategy|enterprise architecture|solution architect|systems architect)\b',
 'data_analytics': r'\b(data engineer|data science|analytics|business intelligence|data platform|data strategy|head of data|m&e)\b',
 'program_mgmt': r'\b(programme director|program director|programme manager|program manager|delivery director|portfolio|pmo|project director)\b',
}
# denied / not-in-CV stack (heavy presence = poor fit)
DENIED = re.compile(r'\b(kubernetes|k8s|azure|tensorflow|pytorch|microservices?|oauth|openid|'
                    r'java\b|c\+\+|\.net|golang|ruby|php|terraform|ansible|snowflake|'
                    r'scala|cuda|kernel|fpga|matlab|solidity|rust\b)\b', re.I)
# CV-supported premium signals
GOLD = re.compile(r'\b(undersea|submarine|iru|wholesale capacity|network infrastructure|'
                  r'mvno|mobile money|digital transformation|ai adoption|ai strategy|'
                  r'ai governance|school connectivity|learning platform|lms|edtech|'
                  r'payment platform|transaction processing|operations director|'
                  r'p&l|multi-country|emerging market|africa)\b', re.I)

SENIOR = re.compile(r'\b(chief|cto|cio|coo|ceo|vice president|vp|head of|head |director|'
                    r'principal|partner|manager|lead|senior)\b', re.I)
NEG = re.compile(r'\b(freight|truckload|nurse|dental|pharmacist|attorney|legal counsel|'
                 r'recruiter|nanny|tutor|warehouse|driver|sales representative|'
                 r'account executive|sdr|bdr)\b', re.I)

out = []
for x in rows:
    t = open(x['file'], encoding='utf-8', errors='replace').read()
    if NEG.search(x['title']):
        continue
    dom = 0.0
    for name, pat in PATS.items():
        n = len(re.findall(pat, t, re.I))
        if n:
            dom += CAP[name] * min(n, 8) / 8.0
    denied = len(DENIED.findall(t))
    gold = len(GOLD.findall(t))
    senior = 1.2 if SENIOR.search(x['title']) else 1.0
    # normalise
    raw = dom * 0.5 * senior + gold * 0.7 - denied * 0.9
    out.append({**x, 'fit_rank': round(raw, 1), 'gold': gold, 'denied': denied})

out.sort(key=lambda z: -z['fit_rank'])
json.dump(out, open('candidates_v2.json','w'), ensure_ascii=False, indent=1)
print("candidates:", len(out))
print("\n=== TOP 40 refined ===")
for i, x in enumerate(out[:40], 1):
    print(f"{i:3} [{x['fit_rank']:6}] {x['title'][:52]:52} | {x['company'][:16]:16} | g{x['gold']} d{x['denied']}")
