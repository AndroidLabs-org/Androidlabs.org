#!/usr/bin/env python3
"""Adds search-engine and AI-crawler metadata to the generated site: canonical URLs, Open Graph,
Twitter cards, JSON-LD, robots.txt, sitemap.xml, llms.txt, a web manifest and a 404 page."""
import json, os, re, sys, html

SITE = sys.argv[1]
BASE = "https://androidlabs.org"
TODAY = "2026-12-04"
INDEXNOW_KEY = "715b16b4b61bb90fa8e9991d675e7953"
ORG = {"@type": "Organization", "@id": BASE + "/#org", "name": "AndroidLabs", "url": BASE + "/",
       "logo": BASE + "/assets/img/icon-512.png", "email": "info@androidlabs.org",
       "sameAs": ["https://github.com/AndroidLabs-org"]}

APPS = {
    "filewall": dict(name="Filewall", pkg="org.androidlabs.filewall", ver="1.0.0", os="Android 10+",
        cat="SecurityApplication", lic="https://www.gnu.org/licenses/gpl-3.0.html",
        desc="A file firewall for Android: choose which apps may read, write or list your files, with per-request approval, rules and access logs. No root, no internet permission.",
        dl="https://f-droid.org/packages/org.androidlabs.filewall/", src="https://github.com/AndroidLabs-org/Filewall",
        shot="fw-3-rules.jpg"),
    "termux-vault": dict(name="Termux Vault", pkg="org.androidlabs.termuxvault", ver="1.0.0", os="Android 11+",
        cat="SecurityApplication", lic="https://www.gnu.org/licenses/gpl-3.0.html",
        desc="Keep sensitive Termux commands encrypted with AES-256-GCM and Argon2id, and run them with one tap after you unlock. Optional Class 3 biometrics.",
        dl="https://f-droid.org/packages/org.androidlabs.termuxvault/", src="https://github.com/AndroidLabs-org/TermuxVault",
        shot="tv-1-vault.jpg"),
    "applistbackup": dict(name="AppListBackup", pkg="org.androidlabs.applistbackup", ver="2.0.3", os="Android 9+",
        cat="UtilitiesApplication", lic="https://www.gnu.org/licenses/gpl-3.0.html",
        desc="Create a backup list of your installed Android apps as HTML, CSV or Markdown. Works with Tasker and broadcast intents. No root needed.",
        dl="https://f-droid.org/packages/org.androidlabs.applistbackup/", src="https://github.com/AndroidLabs-org/AppListBackup",
        shot="alb-2-screenshot-viewer-html.jpg"),
    "termux-secondary-user": dict(name="Termux Secondary User", pkg="com.termux", ver="0.118.3-mu1", os="Android, rooted with Magisk in secondary users",
        cat="DeveloperApplication", lic="https://www.gnu.org/licenses/gpl-3.0.html",
        desc="A patch set that makes official Termux run in Android secondary users and GrapheneOS profiles, through a process-local Magisk bind mount. User 0 is unchanged.",
        dl="https://github.com/AndroidLabs-org/termux-secondary-user-patcher/releases", src="https://github.com/AndroidLabs-org/termux-secondary-user-patcher",
        shot="tsu-07-user10-mapped.jpg"),
}

try:
    REL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "releases.json")))
except (OSError, ValueError):
    REL = {}
for slug, r in REL.items():
    if slug in APPS:
        APPS[slug]["ver"], APPS[slug]["date"], APPS[slug]["rel"] = r["version"], r["date"], r["url"]
TODAY = max([TODAY] + [a["date"] for a in APPS.values() if "date" in a])

def head_block(url, title, desc, image, ld, ogtype="website"):
    e = html.escape
    tags = [
        f'<link rel="canonical" href="{url}">',
        '<meta name="robots" content="index, follow, max-image-preview:large">',
        '<meta name="theme-color" content="#0b0d0e" media="(prefers-color-scheme: dark)">',
        '<meta name="theme-color" content="#f3f1ea" media="(prefers-color-scheme: light)">',
        '<link rel="manifest" href="/site.webmanifest">',
        '<link rel="alternate" type="application/atom+xml" title="AndroidLabs releases" href="/releases.xml">',
        '<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">',
        f'<meta property="og:type" content="{ogtype}">',
        '<meta property="og:site_name" content="AndroidLabs">',
        f'<meta property="og:title" content="{e(title)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{image}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="AndroidLabs: software that asks for less">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{e(title)}">',
        f'<meta name="twitter:description" content="{e(desc)}">',
        f'<meta name="twitter:image" content="{image}">',
        '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script>",
    ]
    return "\n".join(tags) + "\n"

def inject(path, block):
    s = open(path).read()
    s = re.sub(r"<!-- seo -->.*?<!-- /seo -->\n", "", s, flags=re.S)
    s = s.replace("</head>", "<!-- seo -->\n" + block + "<!-- /seo -->\n</head>", 1)
    open(path, "w").write(s)

CARD = BASE + "/assets/img/og-card.png"

# home
home_ld = {"@context": "https://schema.org", "@graph": [
    ORG,
    {"@type": "WebSite", "@id": BASE + "/#site", "url": BASE + "/", "name": "AndroidLabs",
     "description": "Clean, free, open-source tools for Android. No accounts. No trackers.",
     "publisher": {"@id": BASE + "/#org"}, "inLanguage": "en"},
    {"@type": "ItemList", "name": "AndroidLabs projects", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/apps/{slug}/", "name": a["name"]}
        for i, (slug, a) in enumerate(APPS.items())]}]}
inject(os.path.join(SITE, "index.html"), head_block(
    BASE + "/", "AndroidLabs: software that asks for less",
    "Clean, free, open-source tools for Android. No accounts. No trackers. No names behind them.", CARD, home_ld))

# app pages
FULL = []
HIST = []
def text_of(page):
    """The readable text of a project page, for llms-full.txt."""
    m = re.search(r"<main>(.*?)<div class=\"pager\"", page, flags=re.S).group(1)
    m = re.sub(r"<figure>.*?</figure>", "", m, flags=re.S)
    m = re.sub(r"<h1>(.*?)</h1>", r"\n\n# \1\n\n", m)
    m = re.sub(r"<h2>(.*?)</h2>", r"\n\n## \1\n\n", m, flags=re.S)
    m = re.sub(r"<h3>(.*?)</h3>", r"\n\n### \1\n\n", m)
    m = re.sub(r"<li[^>]*>", "\n- ", m)
    m = re.sub(r"</(p|div|tr|dd|pre|section|ol|ul)>", "\n", m)
    m = re.sub(r"</(td|th|dt)>", " | ", m)
    m = re.sub(r"<br>", " ", m)
    m = re.sub(r"<[^>]+>", "", m)
    m = html.unescape(m)
    m = re.sub(r"[ \t]+", " ", m)
    m = re.sub(r"\n[ ]+", "\n", m)
    return re.sub(r"\n{3,}", "\n\n", m).strip()
for slug, a in APPS.items():
    url = f"{BASE}/apps/{slug}/"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "SoftwareApplication", "@id": url + "#app", "name": a["name"], "url": url,
         "description": a["desc"], "applicationCategory": a["cat"], "operatingSystem": a["os"],
         "softwareVersion": a["ver"], "license": a["lic"], "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
         "downloadUrl": a["dl"], "installUrl": a["dl"], "codeRepository": a["src"],
         "screenshot": f"{BASE}/assets/shots/{a['shot']}",
         **({"datePublished": a["date"], "releaseNotes": a["rel"]} if "date" in a else {}),
         "identifier": a["pkg"], "author": {"@id": BASE + "/#org"}, "publisher": {"@id": BASE + "/#org"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "AndroidLabs", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": a["name"], "item": url}]},
        ORG]}
    page = open(os.path.join(SITE, "apps", slug, "index.html")).read()
    g = re.search(r'<section class="dsec" id="guide">.*?<h2>(.*?)</h2>.*?<ol class="steps">(.*?)</ol>', page, flags=re.S)
    if g:
        plain = lambda x: html.unescape(re.sub(r"<[^>]+>", "", x)).strip()
        steps = re.findall(r"<li><span>\d+</span><div>(.*?)</div></li>", g.group(2), flags=re.S)
        ld["@graph"].insert(1, {"@type": "HowTo", "@id": url + "#guide", "name": plain(g.group(1)),
                                "step": [{"@type": "HowToStep", "position": n, "text": plain(x)}
                                         for n, x in enumerate(steps, 1)]})
    title = html.unescape(re.search(r"<title>(.*?)</title>", page).group(1))
    inject(os.path.join(SITE, "apps", slug, "index.html"),
           head_block(url, title, a["desc"], f"{BASE}/assets/img/og-{slug}.png", ld, "article"))
    # the version history page
    hist = os.path.join(SITE, "apps", slug, "releases", "index.html")
    if os.path.exists(hist):
        hp = open(hist).read()
        ht = html.unescape(re.search(r"<title>(.*?)</title>", hp).group(1))
        hd = html.unescape(re.search(r'<meta name="description" content="(.*?)">', hp).group(1))
        inject(hist, head_block(url + "releases/", ht, hd, f"{BASE}/assets/img/og-{slug}.png", {
            "@context": "https://schema.org", "@graph": [
                {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "AndroidLabs", "item": BASE + "/"},
                    {"@type": "ListItem", "position": 2, "name": a["name"], "item": url},
                    {"@type": "ListItem", "position": 3, "name": "Version history", "item": url + "releases/"}]},
                ORG]}, "article"))
        HIST.append((url + "releases/", a.get("date", TODAY)))
    FULL.append(text_of(page))

# robots.txt: everyone, including AI crawlers, is welcome
open(os.path.join(SITE, "robots.txt"), "w").write(
"""# Everything here is public. Search engines and AI crawlers are welcome.
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: Claude-User
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: CCBot
Allow: /

Sitemap: https://androidlabs.org/sitemap.xml
""")

# sitemap.xml
urls = [(BASE + "/", TODAY)] + [(f"{BASE}/apps/{s}/", TODAY) for s in APPS] + HIST
open(os.path.join(SITE, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")

# releases.xml: an Atom feed of every published version, newest first
entries = sorted(((h, slug) for slug, r in REL.items() if slug in APPS for h in r.get("history", [])),
                 key=lambda x: x[0].get("published", x[0]["date"]), reverse=True)[:40]
if entries:
    x = html.escape
    def stamp(h):
        return h.get("published") or h["date"] + "T00:00:00Z"
    feed = ['<?xml version="1.0" encoding="UTF-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom">',
            "  <title>AndroidLabs releases</title>",
            "  <subtitle>New versions of the AndroidLabs apps</subtitle>",
            f'  <link href="{BASE}/releases.xml" rel="self"/>', f'  <link href="{BASE}/"/>',
            f"  <id>{BASE}/releases.xml</id>", f"  <updated>{stamp(entries[0][0])}</updated>",
            "  <author><name>AndroidLabs</name></author>"]
    for h, slug in entries:
        name = APPS[slug]["name"]
        link = f"{BASE}/apps/{slug}/releases/#v" + re.sub(r"[^0-9A-Za-z.-]", "", h["version"])
        feed += ["  <entry>", f"    <title>{x(name)} {x(h['version'])}</title>",
                 f'    <link href="{link}"/>', f"    <id>{x(h['url'])}</id>",
                 f"    <updated>{stamp(h)}</updated>",
                 f"    <content type=\"text\">{x(h['notes'] or 'No notes were published for this version.')}</content>",
                 "  </entry>"]
    feed.append("</feed>")
    open(os.path.join(SITE, "releases.xml"), "w").write("\n".join(feed) + "\n")

# IndexNow (https://www.indexnow.org): the key file that proves the pings come from this site
open(os.path.join(SITE, INDEXNOW_KEY + ".txt"), "w").write(INDEXNOW_KEY + "\n")

# llms.txt (https://llmstxt.org): a plain summary for language models
lines = ["# AndroidLabs", "",
         "> Clean, free, open-source tools for Android. No accounts, no trackers, GPL-3.0, built by F-Droid from public source.", "",
         "AndroidLabs publishes privacy-focused Android apps. Each app asks for the fewest permissions it can, has no analytics or ads, and ships with its full source code. Contact: info@androidlabs.org. Source: https://github.com/AndroidLabs-org", "",
         "## Projects", ""]
for slug, a in APPS.items():
    lines.append(f"- [{a['name']}]({BASE}/apps/{slug}/): {a['desc']} Package `{a['pkg']}`, version {a['ver']}, {a['os']}. Download: {a['dl']} Source: {a['src']}")
lines += ["", "## Rules", "",
          "- No accounts: nothing to sign up for.",
          "- No trackers: no analytics SDKs, no ads, no telemetry.",
          "- Least permission: every permission is listed, with the reason.",
          "- Source first: GPL-3.0, built by F-Droid from public code.", "",
          "## Updates", "",
          f"- [Release feed]({BASE}/releases.xml): every published version, as Atom.", ""]
lines += ["## Full text", "", f"- [llms-full.txt]({BASE}/llms-full.txt): the complete text of every project page, with the questions and answers.", ""]
open(os.path.join(SITE, "llms.txt"), "w").write("\n".join(lines))
open(os.path.join(SITE, "llms-full.txt"), "w").write(
    "# AndroidLabs: full text\n\n> " + BASE + "/ . Free, open-source Android apps under GPL-3.0. No accounts, no trackers.\n\n"
    + "\n\n---\n\n".join(FULL) + "\n")

# web manifest
json.dump({"name": "AndroidLabs", "short_name": "AndroidLabs", "start_url": "/", "display": "browser",
           "background_color": "#0b0d0e", "theme_color": "#0b0d0e",
           "icons": [{"src": "/assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "/assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
                     {"src": "/assets/img/favicon.svg", "sizes": "any", "type": "image/svg+xml"}]},
          open(os.path.join(SITE, "site.webmanifest"), "w"), indent=2)

# GitHub Pages: serve files as they are
open(os.path.join(SITE, ".nojekyll"), "w").write("")
print("seo done:", len(urls), "urls")

# RFC 9116 security.txt
os.makedirs(os.path.join(SITE, ".well-known"), exist_ok=True)
open(os.path.join(SITE, ".well-known", "security.txt"), "w").write(
"""Contact: mailto:info@androidlabs.org
Expires: 2027-12-01T00:00:00.000Z
Preferred-Languages: en
Canonical: https://androidlabs.org/.well-known/security.txt
Policy: https://github.com/AndroidLabs-org/Androidlabs.org/blob/main/SECURITY.md
""")
print("security.txt written")
