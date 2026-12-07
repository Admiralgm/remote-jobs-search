#!/usr/bin/env python3
"""Bulk-probe a list of candidate job-board domains from a roundup post.

Decides, per domain, whether it is a live board worth adding to the scan list.
An HTTP 200 alone proves nothing: parked and hijacked domains answer 200 too.

Usage:
    python3 roundup_domain_probe.py domain1.com domain2.com ...
    python3 roundup_domain_probe.py -f domains.txt          # one domain per line

Output columns: status | bytes | title | senior-hits | domain
Read the TITLE column, not the status:
    "Redirecting..." / "is for sale"   -> parked, reject
    non-English gambling/casino copy   -> domain hijacked, reject
    brand name of a DIFFERENT board    -> redirects elsewhere, check against master file
A sen=0 on 200 KB of HTML means the board is JS-rendered or has no senior inventory;
treat it as low value and spot-check one keyword search before rejecting outright.
"""
import concurrent.futures
import re
import ssl
import sys
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SEN = re.compile(r"(?i)\b(director|head of|vice president|\bvp\b|"
                 r"chief [a-z]+ officer|\bcto\b|\bcoo\b|\bcio\b)")
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def probe(domain):
    url = domain if domain.startswith("http") else "https://" + domain
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
            body = r.read(600_000).decode("utf-8", "replace")
            m = re.search(r"<title[^>]*>(.*?)</title>", body, re.S)
            title = re.sub(r"\s+", " ", m.group(1)).strip()[:60] if m else ""
            return (r.status, len(body), title, len(SEN.findall(body)), r.geturl())
    except urllib.error.HTTPError as e:
        return (e.code, 0, "HTTPError", 0, url)
    except Exception as e:  # DNS failure, TLS failure, timeout
        return ("ERR", 0, type(e).__name__, 0, url)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["-f"]:
        with open(args[1]) as fh:
            args = [l.strip() for l in fh if l.strip() and not l.startswith("#")]
    if not args:
        sys.exit(__doc__)
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        for dom, (status, size, title, sen, final) in zip(args, ex.map(probe, args)):
            asked = dom.replace("https://", "").replace("http://", "").replace("www.", "").rstrip("/")
            landed = final.replace("https://", "").replace("http://", "").replace("www.", "").rstrip("/")
            flag = "" if landed.startswith(asked) else " -> " + final[:70]
            print("%-6s %-8s sen=%-3s %-58s%s" % (status, size, sen, title[:58], flag))
