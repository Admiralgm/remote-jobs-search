import json, os, glob, re, hashlib

# map old cached jds: url -> file  (via old targets_indexed)
old = json.load(open('targets_indexed.json'))
url2file = {}
for t in old:
    for f in glob.glob(f"jds/{t['id']}_*.txt"):
        url2file[t['url']] = f

new_targets = json.load(open('targets_v2.json'))
have, need = 0, []
for i, t in enumerate(new_targets):
    t['id'] = f"n{i:04d}"
    f = url2file.get(t['url'])
    if f and os.path.exists(f) and os.path.getsize(f) > 800:
        import shutil
        dst = f"jds/{t['id']}_{hashlib.md5(t['url'].encode()).hexdigest()[:12]}.txt"
        shutil.copy(f, dst)
        have += 1
    else:
        need.append(t)

json.dump(new_targets, open('targets_v2_indexed.json','w'), ensure_ascii=False, indent=1)
json.dump(need, open('need_fetch.json','w'), ensure_ascii=False, indent=1)
print(f"reused from cache: {have} | need fetch: {len(need)}")
