import json, re, sys

c = json.load(open('candidates.json'))
A, B = int(sys.argv[1]), int(sys.argv[2])

REQ = re.compile(r'(Requirements?|Qualifications?|Must[- ]have|What you.{0,15}bring|'
                 r'What we.{0,20}look|Your profile|Who you are|Minimum|Essential|'
                 r'Required (skills|experience|qualifications)|Skills and (experience|competencies)|'
                 r'We expect you to have|You (should|must) have|Ideal candidate|About you|'
                 r'What You Bring|Your Background|Experience (required|needed))', re.I)
END = re.compile(r'(Benefits|What we offer|Perks|Compensation|Equal [Oo]pportunit|'
                 r'How to apply|Interview process|Apply now|About (us|the company)|'
                 r'Our (values|culture|commitment)|What.s in it for)', re.I)

def req_of(t, n=1100):
    m = REQ.search(t)
    if not m:
        return t[:n]
    m2 = END.search(t, m.end())
    e = m2.start() if m2 else min(len(t), m.start()+n)
    return t[m.start():e][:n]

for x in c[A:B]:
    t = open(x['file'], encoding='utf-8', errors='replace').read()
    t = re.sub(r'Stay safe on Himalayas.*?applicants\.', '', t, flags=re.S)
    t = re.sub(r'\s+', ' ', t)
    print("="*96)
    print(f"{x['id']}|{x['title']}|{x['company']}|{x['loc']}|{x['salary']}")
    print(f"U {x['url']}")
    yrs = sorted({int(y) for y in re.findall(r'(\d{1,2})\s*\+?\s*(?:to\s*\d{1,2}\s*)?years', t, re.I) if int(y)<=25})
    print(f"YRS {yrs[:6]}")
    print(req_of(t))
    print()
