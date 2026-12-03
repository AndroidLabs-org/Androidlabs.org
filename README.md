<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo-dark.svg">
    <img src="docs/images/logo-light.svg" alt="AndroidLabs logo" width="96">
  </picture>
</p>

<h1 align="center">androidlabs.org</h1>

<p align="center">
  The website of AndroidLabs.<br>
  Clean, free, open-source tools for Android. No accounts. No trackers.
</p>

<p align="center">
  <img src="docs/images/badge-license.svg" alt="License: GPL-3.0">
  <img src="docs/images/badge-js.svg" alt="JavaScript: none">
  <img src="docs/images/badge-cookies.svg" alt="Cookies: none">
  <img src="docs/images/badge-trackers.svg" alt="Trackers: none">
  <img src="docs/images/badge-third.svg" alt="Third-party requests: 0">
</p>

<p align="center">
  <a href="https://androidlabs.org"><b>androidlabs.org</b></a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/images/preview-home-light.png">
    <img src="docs/images/preview-home-dark.png" alt="The home page" width="68%">
  </picture>
  &nbsp;
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/images/preview-project-light.png">
    <img src="docs/images/preview-project-dark.png" alt="A project page on a phone" width="24%">
  </picture>
</p>

## What it is

A static site that presents the AndroidLabs projects: what each one does, how it works,
what it does not do, which permissions it asks for and why, and how to verify a download.
The site follows the same rules as the apps it describes. It runs no scripts, sets no
cookies and loads nothing from other servers. It follows the reader's light or dark setting.

## Pages

| Page | Content |
|---|---|
| [Home](https://androidlabs.org/) | The projects, the five rules, contact |
| [Filewall](https://androidlabs.org/apps/filewall/) | A firewall for your files |
| [Termux Vault](https://androidlabs.org/apps/termux-vault/) | Encrypted Termux commands |
| [AppListBackup](https://androidlabs.org/apps/applistbackup/) | A list of every installed app, ready for the next reset |
| [Termux Secondary User](https://androidlabs.org/apps/termux-secondary-user/) | Termux in secondary users and profiles |

Each project page has a spec sheet, screenshots, how it works, known limits, permissions
and the signing certificate fingerprint. The content comes from each project's public
README and store description.

## Privacy and security

| | |
|---|---|
| **JavaScript** | None. Every page carries a Content Security Policy that blocks scripts. |
| **Cookies** | None. |
| **Third-party requests** | None. Fonts and images are served from this site. |
| **Images** | Re-encoded without metadata before they are added. |
| **Security contact** | [`/.well-known/security.txt`](https://androidlabs.org/.well-known/security.txt), see [SECURITY.md](SECURITY.md) |

## Discoverability

Every page has a canonical URL, Open Graph and Twitter cards, and JSON-LD structured
data: `Organization` and `WebSite` on the home page, `SoftwareApplication` and `HowTo` on
each project page. [`robots.txt`](site/robots.txt) welcomes search engines and AI crawlers,
[`sitemap.xml`](site/sitemap.xml) lists every page, and [`llms.txt`](site/llms.txt) gives
language models a plain-text summary, with the full text in
[`llms-full.txt`](site/llms-full.txt). New versions are listed in an Atom feed,
[`releases.xml`](https://androidlabs.org/releases.xml), and search engines that support
IndexNow are told when the site changes.

## Repository layout

```
site/                  the published website
  index.html           home page
  apps/<project>/      one page per project, and its version history (generated)
  assets/              stylesheet, fonts, images, screenshots
  robots.txt, sitemap.xml, llms.txt, site.webmanifest, 404.html
tools/
  build_apps.py        generates the project pages
  releases.py          fetches the latest releases of each project from GitHub
  seo.py               adds metadata, sitemap, feed, robots.txt, llms.txt, security.txt
  indexnow.py          tells search engines what changed, after publishing
docs/images/           images used by this README
.github/workflows/     publishes site/ to GitHub Pages
```

## Editing

1. Edit `site/index.html`, or a project's content in `tools/build_apps.py`.
2. Regenerate:

   ```sh
   python3 tools/releases.py
   python3 tools/build_apps.py site
   python3 tools/seo.py site
   ```

3. Preview at http://127.0.0.1:8000:

   ```sh
   python3 -m http.server --directory site 8000
   ```

4. After changing a file under `site/assets/`, raise the `?v=` number where pages link to
   it, so browsers fetch the new version.

Every push to `main` publishes the site through GitHub Pages. It is also rebuilt once a day,
so each project page shows its latest release.

## License

The site's code and text are licensed under the [GNU General Public License v3.0](LICENSE).
Fonts and the Android robot keep their own terms, listed in
[NOTICE](NOTICE).

AndroidLabs is not affiliated with Google or the Termux project.
Contact: info@androidlabs.org
