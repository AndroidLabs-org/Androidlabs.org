#!/usr/bin/env python3
"""Tells the search engines that take part in IndexNow (Bing and others) which pages exist,
right after the site is published. Reads the pages from site/sitemap.xml."""
import json, re, sys, urllib.request

SITE = sys.argv[1]
KEY = "715b16b4b61bb90fa8e9991d675e7953"
urls = re.findall(r"<loc>(.*?)</loc>", open(SITE + "/sitemap.xml").read())
body = json.dumps({"host": "androidlabs.org", "key": KEY,
                   "keyLocation": f"https://androidlabs.org/{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        print("indexnow:", r.status, len(urls), "urls")
except Exception as e:  # never fail the publication because of this
    print("indexnow: not sent:", e)
