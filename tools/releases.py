#!/usr/bin/env python3
"""Fetches the latest public release of each project from GitHub and saves it to
tools/releases.json. The site is built from that file, so the pages show the current
version without any request from the reader's browser.

If GitHub cannot be reached, the saved file is kept and the build goes on with it."""
import json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "releases.json")
REPOS = {
    "filewall": "AndroidLabs-org/Filewall",
    "termux-vault": "AndroidLabs-org/TermuxVault",
    "applistbackup": "AndroidLabs-org/AppListBackup",
    "termux-secondary-user": "AndroidLabs-org/termux-secondary-user-patcher",
}

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "User-Agent": "androidlabs-site-build"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

try:
    old = json.load(open(OUT))
except (OSError, ValueError):
    old = {}

data, failed = dict(old), []
for slug, repo in REPOS.items():
    try:
        rels = [r for r in get(f"https://api.github.com/repos/{repo}/releases?per_page=30") if not r["draft"]]
        if not rels:
            continue
        def entry(r):
            tag = r["tag_name"]
            return {
                "tag": tag,
                "version": tag[1:] if tag[:1] == "v" else tag,
                "date": r["published_at"][:10],
                "published": r["published_at"],
                "url": r["html_url"],
                "notes": (r.get("body") or "").replace("\r\n", "\n").strip(),
                "assets": [{"name": a["name"], "url": a["browser_download_url"], "size": a["size"]}
                           for a in r["assets"]],
            }
        # the latest release, and every release for the version history page
        data[slug] = dict(entry(rels[0]), repo=repo, history=[entry(r) for r in rels])
    except Exception as e:  # network errors, rate limits, unexpected answers
        failed.append(f"{slug}: {e}")

with open(OUT, "w") as f:
    json.dump(data, f, indent=2, ensure_ascii=False, sort_keys=True)
    f.write("\n")
for line in failed:
    print("kept the saved release for", line, file=sys.stderr)
print("releases:", ", ".join(f"{s} {d['version']}" for s, d in sorted(data.items())))
