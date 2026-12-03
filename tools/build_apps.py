#!/usr/bin/env python3
"""Generates site/apps/<slug>/index.html for each project. Content is taken from the
public README files and store descriptions of each repository."""
import html, json, os, re, sys

SITE = sys.argv[1]
V = "13"  # asset version tag
E = html.escape

def shots(prefix, items, alt=None, stage=False):
    """alt="light": a light-theme copy <name>-light.jpg exists next to the dark one.
    alt="dark": a dark-theme copy <name>-dark.jpg exists next to the light one.
    stage=True: the app has only one (dark) look; light mode shows it on a dark stage."""
    figs = []
    for f, cap, w, h in items:
        base = f"../../assets/shots/{prefix}-{f}"
        img = f'<img src="{base}.jpg" alt="{E(cap)}" loading="lazy" width="{w}" height="{h}">'
        if alt:
            img = (f'<picture><source media="(prefers-color-scheme: {alt})" srcset="{base}-{alt}.jpg">'
                   f'{img}</picture>')
        figs.append(f"<figure>{img}<figcaption>{E(cap)}</figcaption></figure>")
    cls = "gallery stage" if stage else "gallery"
    return f'<div class="{cls}">' + "".join(figs) + "</div>"

def table(head, rows, cls=""):
    th = "".join(f"<th>{E(h)}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl {cls}"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'

def ul(items, cls="list"):
    return f'<ul class="{cls}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

def ol(items):
    return '<ol class="steps">' + "".join(
        f'<li><span>{n:02d}</span><div>{i}</div></li>' for n, i in enumerate(items, 1)) + "</ol>"

def section(code, title, body, sid=""):
    a = f' id="{sid}"' if sid else ""
    return f'<section class="dsec"{a}><p class="label">{E(code)}</p><h2>{E(title)}</h2>{body}</section>'

def code(txt):
    return f'<pre class="cmd"><code>{E(txt)}</code></pre>'

def c(txt):
    return f"<code>{E(txt)}</code>"

APPS = []

# The key idea of each project, shown under the page header.
SPOT = {
    'filewall': '  <div class="spot">\n    <div class="spot-copy">\n      <p class="label">// Key idea</p>\n      <h2>Every app knocks.<br>You decide who enters.</h2>\n      <ol>\n        <li><span>01</span>An app opens Filewall through the system file picker.</li>\n        <li><span>02</span>Your rules are checked top to bottom. First match wins.</li>\n        <li><span>03</span>No rule? You get a request card: allow for a while, decline, or block.</li>\n      </ol>\n    </div>\n    <div class="req" aria-label="Example access request card">\n      <p class="req-label">Access request</p>\n      <p class="req-title"><b>Gallery Pro</b> wants to <span class="accent">read</span></p>\n      <code class="req-path">/Documents/contracts/lease.pdf</code>\n      <div class="req-times"><span>15 min</span><span class="on">1 hour</span><span>1 day</span><span>Always</span></div>\n      <div class="req-actions"><span class="a-allow">Allow</span><span class="a-dec">Decline</span><span class="a-block">Block</span></div>\n    </div>\n  </div>\n',
    'termux-vault': '  <div class="spot">\n    <div class="spot-copy">\n      <p class="label">// Key idea</p>\n      <h2>The secret runs.<br>It never lands.</h2>\n      <ol>\n        <li><span>01</span>Tap a command and unlock with your passphrase or a Class 3 biometric.</li>\n        <li><span>02</span>Termux and the vault prove two one-time tokens to each other.</li>\n        <li><span>03</span>The command travels through memory and a pipe. Never a file, an argument or an Intent. Then it is wiped.</li>\n      </ol>\n    </div>\n    <div class="term" aria-label="How a command is handed to Termux">\n      <div class="term-bar"><span></span><span></span><span></span><em>handoff.log</em></div>\n<pre class="term-body log"><span class="row"><span><span class="p">vault</span>  unlock &middot; argon2id</span><span class="ok">ok</span></span><span class="row"><span><span class="p">vault</span>  termux certificate</span><span class="ok">trusted</span></span><span class="row"><span><span class="p">vault</span>  listen 127.0.0.1</span><span class="v">one-time</span></span><span class="row"><span><span class="p">termux</span> prove token A &middot; B</span><span class="ok">ok</span></span><span class="row"><span><span class="p">vault</span>  send via pipe</span><span class="redact" aria-label="redacted"></span></span><span class="row"><span><span class="p">vault</span>  wipe</span><span class="v">0x00</span></span><span class="row"><span><span class="p">termux</span> exit status</span><span class="ok">0</span></span><span class="dim">deadline 12 s &middot; nothing written to disk</span><span class="cursor" aria-hidden="true"></span></pre>\n    </div>\n  </div>\n',
    'applistbackup': '  <div class="spot">\n    <div class="spot-copy">\n      <p class="label">// Key idea</p>\n      <h2>Set it once.<br>Every app on record.</h2>\n      <ol>\n        <li><span>01</span>Your automation app asks for a backup: on a schedule, when you plug in, before an update.</li>\n        <li><span>02</span>Versions, install dates, sources and icons go into HTML, CSV or Markdown.</li>\n        <li><span>03</span>The file lands in the one folder you chose. No storage permission, no network.</li>\n      </ol>\n    </div>\n    <div class="req recipe" aria-label="An automation recipe">\n      <p class="req-label">Automation &middot; Tasker profile</p>\n      <div class="rc"><span>When</span><b>Every Sunday, 03:00</b></div>\n      <div class="rc"><span>Do</span><b>AppListBackup &rarr; Back up now</b></div>\n      <div class="rc"><span>Formats</span><div class="req-times"><span class="on">HTML</span><span class="on">CSV</span><span>Markdown</span></div></div>\n      <div class="rc"><span>Into</span><code>/Documents/AppList/</code></div>\n      <div class="rc done"><span>Result</span><b class="accent">226 apps on record</b></div>\n      <p class="rc-note">Also from MacroDroid, Automate, a widget, or one broadcast intent.</p>\n    </div>\n  </div>\n',
    'termux-secondary-user': '  <div class="spot">\n    <div class="spot-copy">\n      <p class="label">// Key idea</p>\n      <h2>Same path.<br>Different user.</h2>\n      <ol>\n        <li><span>01</span>In a secondary user, Termux asks Magisk for root inside its own process only.</li>\n        <li><span>02</span>One bind mount makes its data path point at this user\'s data.</li>\n        <li><span>03</span>Init never sees it, user 0 is untouched, and it is gone when the process ends.</li>\n      </ol>\n    </div>\n    <div class="term" aria-label="Termux running in user 10">\n      <div class="term-bar"><span></span><span></span><span></span><em>user 10 &middot; com.termux</em></div>\n<pre class="term-body"><span class="p">~ $</span> echo $TERMUX__USER_ID\n10\n<span class="p">~ $</span> ls -di /data/data/com.termux \\\n       /data/user/10/com.termux\n<span class="row"><span>278711</span><span class="v">/data/data/com.termux</span></span><span class="row"><span>278711</span><span class="v">/data/user/10/com.termux</span></span><span class="p">~ $</span> grep -c /data/data /proc/1/mountinfo\n0  <span class="dim"># init never sees it</span><span class="cursor" aria-hidden="true"></span></pre>\n    </div>\n  </div>\n'}

# ---------------------------------------------------------------- Filewall
APPS.append(dict(
    slug="filewall", file="01", name="Filewall", pkg="org.androidlabs.filewall",
    icon="filewall.png",
    tagline="A firewall for your files. Every app knocks. You decide who enters.",
    lede="Filewall keeps your files in its own private storage and lets other apps reach them only through your rules. It plugs into Android's built-in file picker, so apps need no special support.",
    tags=[("No internet permission", "hl"), ("No root", ""), ("Android 10+", "")],
    links=[("F-Droid", "https://f-droid.org/en/packages/org.androidlabs.filewall/", True),
           ("Source", "https://github.com/AndroidLabs-org/Filewall", False),
           ("Releases", "https://github.com/AndroidLabs-org/Filewall/releases", False)],
    spec=[("Package", c("org.androidlabs.filewall")), ("Version", "1.0.0"), ("License", "GPL-3.0"),
          ("Requires", "Android 10 or newer"), ("Network", "None. The Internet permission is not declared."),
          ("Root", "Not needed"), ("Language", "English")],
    body=lambda: "".join([
        section("// Briefing", "What it is", "<p>Filewall is a storage location that other apps open through the system file picker (the Storage Access Framework). Every request passes through your rules first, the way a network firewall checks packets. Nothing reaches your files unless a rule, or you, allow it.</p>"),
        shots("fw", [("1-system-file-picker", "Filewall inside the system file picker", 540, 1200),
                     ("2-access-request", "An access request from another app", 540, 1200),
                     ("3-rules", "Rules, evaluated top to bottom", 540, 1200),
                     ("4-add-rule", "Adding a rule with a time limit", 540, 1200),
                     ("5-access-logs", "The access log", 540, 1200)], alt="light"),
        section("// Procedure", "How a request is handled", ol([
            "An app, or you in the system file picker, opens Filewall as a storage location.",
            "Filewall checks your rules from top to bottom. The first match applies.",
            "No rule covers it? You get a notification and a request card. Allow it for a time you choose (this creates a rule), decline it, or block the app for a time you choose. One decision can answer a whole batch of requests.",
            "With a PIN set, other apps' access asks for it too. It stays unlocked until the screen locks."])),
        section("// Capabilities", "What it does", ul([
            "Rules per app, per folder or per file: allow read, write or list, or block. A rule can extend to subfolders.",
            "Time-limited rules that expire on their own.",
            "Optional PIN, with fingerprint or face unlock. Wrong PINs lock you out for longer each time.",
            "An optional access log of what each app tried and why it was allowed or denied. Filter it, export it as CSV, or switch it off.",
            "Silence mode: no dialogs or notifications, rules still enforced and logged.",
            "No account, no analytics, no network access."], "list grid2")),
        section("// Known limits", "Read before you rely on it", ul([
            "<b>The PIN is off until you set it.</b> Without it, anyone who opens the app can change the rules.",
            "<b>There is no PIN recovery.</b> Lose it and you are locked out of the app.",
            "<b>Write on a folder also allows deleting it</b>, with everything inside, including items that have no rule of their own.",
            "<b>\"Disable protection\" turns block rules off.</b> Use it only briefly.",
            "<b>Your files live only in Filewall's private storage.</b> Uninstalling or clearing its data deletes them, and they are not part of Android's cloud backup. Keep copies elsewhere.",
            "<b>Filewall does not encrypt anything.</b> It protects against other apps and accidental exposure on an unlocked device, not against root access or forensic tools."], "list warn")),
        section("// Permissions", "Every permission, and why", table(["Permission", "Why"], [
            [c("POST_NOTIFICATIONS"), "Tells you about access requests and blocked access. Optional."],
            [c("USE_BIOMETRIC"), "Fingerprint or face unlock in addition to the PIN. Optional."],
            [c("RECEIVE_BOOT_COMPLETED"), "Ends any open authentication session when the device restarts."],
            [c("QUERY_ALL_PACKAGES"), "Lists your installed apps when you create a rule, and shows the name and icon of the app asking for access. Nothing is stored or sent anywhere."]])
            + "<p class=\"note\">Two more entries come from libraries: " + c("USE_FINGERPRINT") + " (the pre-Android 9 name of the biometric permission) and an internal receiver permission only Filewall itself can hold. Only the system file picker can reach Filewall's storage: it is protected by the system-only " + c("MANAGE_DOCUMENTS") + " permission.</p>"),
        section("// Verification", "Check the signature", "<p>Every release is signed with the same key. Before installing an APK from GitHub:</p>"
            + code("apksigner verify --print-certs Filewall-v1.0.0.apk")
            + "<p>The SHA-256 digest of the signing certificate must be:</p>"
            + code("845fe51c222dcfd69fd9fb0a8f1ad2e313c08ab95f6b261c2f8c3265e2b6715e")),
    ])))

# ---------------------------------------------------------------- Termux Vault
APPS.append(dict(
    slug="termux-vault", file="02", name="Termux Vault", pkg="org.androidlabs.termuxvault",
    icon="termuxvault.png",
    tagline="Encrypted Termux commands. Unlock, tap, run. Nothing sits in plain text.",
    lede="Some shell commands carry secrets: a token in a curl header, a VPN password, an rsync line that points at your server. Termux Vault keeps each one encrypted and hands it to Termux only after you unlock.",
    tags=[("AES-256-GCM", "hl"), ("Argon2id", ""), ("Class 3 biometric", ""), ("Android 11+", "")],
    links=[("F-Droid", "https://f-droid.org/en/packages/org.androidlabs.termuxvault/", True),
           ("Source", "https://github.com/AndroidLabs-org/TermuxVault", False),
           ("Releases", "https://github.com/AndroidLabs-org/TermuxVault/releases", False)],
    spec=[("Package", c("org.androidlabs.termuxvault")), ("Version", "1.0.0"), ("License", "GPL-3.0-only"),
          ("Requires", "Android 11 or newer, and Termux in the same profile"),
          ("Encryption", "AES-256-GCM per command, Argon2id key derivation"),
          ("Unattended runs", "Never. Widgets and Tasker only show an unlock prompt.")],
    body=lambda: "".join([
        section("// Briefing", "What it is", "<p>Shell history, notes apps and home-screen shortcuts all keep secrets in clear text. Termux Vault keeps each command encrypted with AES-256-GCM. To edit, delete or run one, you unlock your vault with your passphrase, or with an optional strong biometric. Termux Vault then hands the decrypted command straight to Termux and wipes its own copy from memory.</p><p class=\"note\">Not affiliated with or endorsed by the Termux project.</p>"),
        shots("tv", [("1-vault", "The vault: your protected commands", 540, 1200),
                     ("2-edit-command", "Editing a command", 540, 1200),
                     ("3-unlock", "Unlock to run", 540, 1200),
                     ("4-run-in-termux", "It runs in Termux, with one clear result line", 540, 1200),
                     ("5-encrypted-backup", "An encrypted, portable backup", 540, 1200),
                     ("6-settings", "Settings: biometrics, backups, permissions", 540, 1200)], stage=True)
            + '<p class="note">Commands, servers and tokens in the screenshots are made-up examples.</p>',
        section("// Capabilities", "What it does", ul([
            "<b>Run on demand.</b> Tap an entry, unlock, and it runs in Termux.",
            "<b>See the result.</b> Every run ends with one line: all commands succeeded, or which line failed. Failures wait for you to press Enter.",
            "<b>Per-command behaviour.</b> Keep a successful session open, be notified when it finishes, or hide the output.",
            "<b>Reorder</b> commands by dragging.",
            "<b>Widget and Tasker.</b> Both only ever show an authentication prompt. Nothing runs unattended.",
            "<b>Back up and restore</b> the whole vault as one line of encrypted text."], "list grid2")),
        section("// Procedure", "How a command reaches Termux", ol([
            "You unlock your vault. The passphrase goes through Argon2id and unwraps the vault key.",
            "Termux Vault checks that the installed Termux still has the signing certificate you trusted.",
            "It opens a one-time listener on " + c("127.0.0.1") + " and starts Termux with only a fixed bootstrap, two random one-run tokens and the command's title. <b>The command itself is never in the Intent.</b>",
            "Termux and Termux Vault prove to each other that they hold the tokens. Only then is the command sent, through memory and an anonymous pipe: never a file, an argument or an environment variable.",
            "Termux Vault wipes its copy. The whole exchange has a strict 12-second deadline."])),
        section("// Threat model", "What it protects against, and what it does not", table(
            ["Protects against", "Does not protect against"], [
            ["Anyone who gets your vault file or a backup: commands are ciphertext", "A compromised phone, root access or a debugger"],
            ["Other apps reading commands from Intents, process arguments, files, cache, shell history or logs", "A malicious or modified Termux build that you chose to trust"],
            ["Unattended runs: widgets and Tasker only show an authentication prompt", "A keyboard or accessibility service you enabled"],
            ["Screenshots, overlays and tap-jacking over sensitive screens", "What the command itself reveals: output, files, network requests"],
            ["Running a different Termux: its certificate is checked before every run", "A weak passphrase: Argon2id slows guessing but cannot make it safe"]], "two")
            + "<p class=\"note\">Keys: per-command AES-256-GCM keys, wrapped by a vault key, wrapped by your passphrase through Argon2id (64 MiB, 3 passes, 4 lanes). Biometric unlock uses a non-exportable Android Keystore key that accepts only Class 3 biometrics. Titles, icons and order are stored unencrypted; only the commands are encrypted.</p>"),
        section("// Requirements", "Before the first run", ul([
            "Android 11 or newer.",
            "Termux installed in the same Android profile, from F-Droid or GitHub.",
            "In Termux, allow other apps to run commands:" + code('mkdir -p ~/.termux\necho "allow-external-apps=true" >> ~/.termux/termux.properties\ntermux-reload-settings'),
            "The notification permission and <b>Run commands in Termux environment</b>. Termux Vault asks for both after you create your first vault."])),
        section("// Automation", "Tasker", "<p>Long-press an entry and choose <b>Tasker ID</b>. In Tasker, add a <b>Send Intent</b> action:</p>"
            + table(["Field", "Value"], [["Action", c("org.androidlabs.termuxvault.RUN_ENTRY")], ["Package", c("org.androidlabs.termuxvault")],
                                         ["Extra", c("entry_id:<UUID from the dialog>")], ["Target", "Broadcast Receiver"]])
            + "<p>Termux Vault answers with a notification. Tap it and unlock to run. Tasker can request a run but never decrypts or executes anything by itself.</p>"),
        section("// Verification", "Check the signature", code("apksigner verify --print-certs TermuxVault-v<version>.apk")
            + "<p>The signing certificate SHA-256 must be:</p>" + code("e8503bc245fa92e4238dd741cbc6ec87d5bf945843d6248a1364ba3c880abc37")),
    ])))

# ---------------------------------------------------------------- AppListBackup
APPS.append(dict(
    slug="applistbackup", file="03", name="AppListBackup", pkg="org.androidlabs.applistbackup",
    icon="applistbackup.png",
    tagline="A list of every app you have installed, ready for the next reset.",
    lede="AppListBackup writes a list of your installed apps, with versions, install dates, sources and icons, to a folder you choose. Open it on any device. Trigger it by hand, on a widget, or from your automations.",
    tags=[("Tasker plugin", "hl"), ("HTML · CSV · Markdown", ""), ("No root", ""), ("Android 9+", "")],
    links=[("F-Droid", "https://f-droid.org/en/packages/org.androidlabs.applistbackup/", True),
           ("Source", "https://github.com/AndroidLabs-org/AppListBackup", False)],
    spec=[("Package", c("org.androidlabs.applistbackup")), ("Version", "2.0.3"), ("License", "GPL-3.0"),
          ("Requires", "Android 9 or newer"), ("Network", "None"), ("Root", "Not needed"),
          ("Formats", "HTML, CSV, Markdown")],
    body=lambda: "".join([
        section("// Briefing", "What it is", "<p>Before a reset, a new phone or a ROM change, you want to know exactly what was installed. AppListBackup records it: package name, version, install and update dates, install source, SDK levels and the app icon. The HTML file sorts and filters in any browser, on any device.</p>"
            + '<div class="callout"><b>It does not back up the apps themselves.</b> No APKs, no app data: only the list. Keeping the file somewhere safe, such as a synced folder, remote storage or e-mail, is up to you.</div>'),
        shots("alb", [("1-screenshot-home", "Back up now, or a temporary backup", 540, 1200),
                      ("2-screenshot-viewer-html", "Viewing a saved backup", 540, 1200),
                      ("3-screenshot-settings", "Folder, format, fields and app types", 540, 1200),
                      ("4-screenshot-exported-fields", "Choose the exported fields", 540, 1200),
                      ("5-screenshot-sort", "Sort by name or install time", 540, 1200),
                      ("7-screenshot-formats", "HTML, CSV and Markdown", 540, 1200)], alt="dark"),
        section("// Capabilities", "What it does", ul([
            "Backup lists with installation date, version, package name, app icon and more.",
            "Export as HTML, Markdown or CSV. The HTML file sorts and filters.",
            "Control how many backups are kept.",
            "Choose user apps, system apps, disabled apps, and exclude individual apps.",
            "A home-screen widget and progress in the notification bar.",
            "No account, no network access, no root."], "list grid2")),
        section("// Automation", "Trigger it from anywhere", "<p>AppListBackup is a Tasker plugin, so Tasker, Automate, MacroDroid and any app that speaks the Tasker plugin protocol can run a backup. It also listens for a broadcast intent:</p>"
            + table(["Field", "Value"], [["Action", c("org.androidlabs.applistbackup.BACKUP_ACTION")], ["Receiver", c("org.androidlabs.applistbackup/.BackupReceiver")],
                                         ["Optional extra", c("format") + ": " + c("html") + ", " + c("csv") + " or " + c("md") + ", or several separated by commas"]])
            + "<p>From a computer, over ADB:</p>"
            + code("adb shell am broadcast -a org.androidlabs.applistbackup.BACKUP_ACTION \\\n  -n org.androidlabs.applistbackup/.BackupReceiver --es format html,csv")),
        section("// Permissions", "What it asks for", ul([
            "To see your installed apps: that is the whole point of the list.",
            "To write to the one folder you choose with Android's own picker. No broad storage access on phones.",
            "Notifications, optionally, for progress."])),
    ])))

# ---------------------------------------------------------------- Termux Secondary User
APPS.append(dict(
    slug="termux-secondary-user", file="04", name="Termux Secondary User", pkg="patch set · 0.118.3-mu1",
    icon=None,
    tagline="Termux, working in secondary users and profiles. User 0 stays untouched.",
    lede="Official Termux refuses to run in a secondary Android user with \"can only be run as the primary user\". This patch set makes it work on multi-user phones and GrapheneOS profiles, and changes nothing in user 0.",
    tags=[("Pre-release", "warn"), ("Magisk", ""), ("Multi-user", "")],
    links=[("Releases", "https://github.com/AndroidLabs-org/termux-secondary-user-patcher/releases", True),
           ("Source", "https://github.com/AndroidLabs-org/termux-secondary-user-patcher", False)],
    spec=[("Package", c("com.termux") + " (Termux's own)"), ("Version", "0.118.3-mu1, based on Termux v0.118.3"),
          ("License", "GPL-3.0-only"), ("Requires", "Magisk, in secondary users only"),
          ("User 0", "Unchanged: no root, no mount"), ("Status", "Pre-release, tested on a real device")],
    body=lambda: "".join([
        section("// Briefing", "What it is", "<p>Termux hardcodes its data path to " + c("/data/data/com.termux") + ", which is user 0's location. In a secondary user the app's data lives in " + c("/data/user/<N>/com.termux") + ", so upstream Termux refuses to install its bootstrap there.</p>"
            + "<p>This project is a focused, auditable <b>patch set</b> on the official Termux source. What you install is a complete Termux, built from that source plus the patches and signed with our key. The package name stays " + c("com.termux") + ", so Termux's packages and " + c("pkg upgrade") + " keep working.</p>"
            + '<div class="callout"><b>It replaces official Termux.</b> Same package name, different signing key: uninstall official Termux and its plugins in every user first. This is a clean install with no data migration.</div>'
            + '<p class="note">Independent project. Not affiliated with or endorsed by the Termux project.</p>'),
        shots("tsu", [("01-user0-works", "User 0 is untouched: normal Termux, no root request", 540, 260),
                      ("07-user10-mapped", "User 10 after the mapping: same directory, same inode", 540, 360),
                      ("08-user10-pkg", "It is a normal Termux: pkg install works in user 10", 540, 726),
                      ("03-superuser-request", "The one root request", 540, 826),
                      ("05-multiuser-modes", "Magisk Multiuser Mode: not Device Owner Only", 540, 1200)], stage=True),
        section("// Procedure", "How it works", ol([
            "Termux starts and checks which Android user it is in. In user 0 it starts normally, with no root and nothing changed.",
            "In a secondary user it asks Magisk for root inside its own process (" + c("su -t <pid>") + ").",
            "Safety checks: it must be inside the app's private mount namespace, never init's, and no shared mounts.",
            "It bind-mounts " + c("/data/user/<N>") + " onto " + c("/data/data") + " inside the Termux process only.",
            "It verifies inode and owner, then continues the normal Termux start. If any check fails, it unmounts and reports the error."])
            + "<p>The only change it makes is one line:</p>" + code('/system/bin/mount -o bind "/data/user/$USER_ID" "/data/data"')
            + "<p>The mount exists only in the Termux process and disappears when that process dies. Nothing is mounted globally.</p>"),
        section("// Boundaries", "What it does not do", ul([
            "It does not touch SELinux or Android permissions.",
            "It does not mount anything for other apps or for the system, and nothing survives the process.",
            "It does not change Termux's package name, prefix, bootstrap or packages.",
            "It adds no network code and no new Android permissions.",
            "It never uses root in user 0.",
            "It does not copy or move your data."], "list grid2")),
        section("// Requirements", "Magisk settings that matter", table(["Setting", "Use", "Otherwise"], [
            ["Multiuser Mode", "<b>User-Independent</b> or <b>Device Owner Managed</b>", "Device Owner Only, the default, denies root to every secondary user. Termux shows a \"setup failed safely\" screen."],
            ["Mount Namespace Mode", "<b>Inherit Namespace</b>", "Global behaves the same. Isolated is refused with a message."]])
            + "<p class=\"note\">Tested on a Google Pixel 8a with Android 17 and Magisk 31.1, in users 10 and 11 at once. Not yet tested: KernelSU, APatch, work profiles.</p>"),
        section("// Known limits", "Read before you install", ul([
            "Termux plugins are not released. In a secondary user only Termux:Styling worked in tests.",
            "The mapping disappears when the Termux process dies and is set up again on the next start.",
            "The first launch can wait for the Magisk prompt, up to 90 seconds.",
            "No side-by-side install with official Termux, and no data migration.",
            "Inherited from upstream: targetSdk 28."], "list warn")),
        section("// Verification", "Check what you install", code("sha256sum -c SHA256SUMS.txt\ngh attestation verify <apk> --owner AndroidLabs-org\napksigner verify --print-certs <apk>")
            + "<p>The signing certificate SHA-256 must be:</p>" + code("dac9bda20bb9cb1a9be04fc9741d54e1ab14f09df049f911542b92e1f87c6393")
            + "<p class=\"note\">Every release ships checksums, GitHub build attestations and the full source tarball. A new release is published only if the patches apply cleanly and the tests pass.</p>"),
    ])))

# ---------------------------------------------------------------- long-form content
# title: the browser and search title. problem: why the project exists. who: who it is for.
# The step-by-step guide of each project is in GUIDE below.
MORE = {
"filewall": dict(
    title="Filewall: a file firewall for Android. Control which apps can read your files",
    problem_title="Android storage access is too broad",
    problem=[
        "Android's storage permissions are coarse. An app that holds media access or \"All files access\" can often read far more than the one file it needs: contracts, ID scans, tax documents, private photos. You cannot say \"this app may read this one folder, for one hour\", and Android keeps no record you can read of what an app opened.",
        "Filewall turns that around. Sensitive files live in Filewall's own private storage, where no other app can reach them directly. Apps get to them only through Android's system file picker, and every request is checked against your rules first. No rule means no access until you decide.",
        "Because it uses the Storage Access Framework that Android already has, it needs no root, no Shizuku, no VPN trick and no accessibility service. And because it does not declare the Internet permission, it cannot send your files or your logs anywhere."],
    who=["You keep documents on your phone that a photo editor, a messenger or a scanner app has no business reading.",
         "You want to give an app one file or one folder for a limited time, and have the access end without your help.",
         "You want a record of which app tried to open which file, and whether it was allowed.",
         "You hand your phone to other people and want file access behind a PIN.",
         "You are looking for an open-source, offline alternative to \"secure folder\" features that are tied to an account or a phone brand."],
    ),
"termux-vault": dict(
    title="Termux Vault: encrypted Termux commands. Keep tokens and passwords out of plain text",
    problem_title="Secrets in shell commands end up in plain text",
    problem=[
        "The commands people run most often in Termux are the ones that carry secrets: a curl call with an API token in the header, a VPN login with its password, an rsync or ssh line that names your server. To avoid retyping them, they get saved in shell history, in a notes app, in a script or in a home-screen shortcut. All of those are plain text.",
        "Termux Vault stores each command encrypted with AES-256-GCM, under a key derived from your passphrase with Argon2id. A command is decrypted only after you unlock, handed to Termux through memory and a pipe, and wiped. It is never written to a file, passed as a process argument, placed in an Intent or left in shell history.",
        "It is not a password manager and not a terminal. It does one thing: it lets you run a sensitive command with a tap and an unlock, without that command ever being stored in clear text on the phone."],
    who=["You call an API from Termux and the token sits in the command.",
         "You connect to a VPN, a server or a NAS from your phone with a password or a key path in the command line.",
         "You use home-screen shortcuts or Tasker to start Termux scripts and do not want the secret inside the script.",
         "You want to move your saved commands to a new phone as one encrypted backup."],
    ),
"applistbackup": dict(
    title="AppListBackup: back up the list of your installed Android apps (HTML, CSV, Markdown)",
    problem_title="After a reset, nobody remembers what was installed",
    problem=[
        "A factory reset, a new phone or a new ROM all end the same way: weeks of noticing that an app is missing. The Play Store's library only knows the apps that came from the Play Store, and mixes them with everything you ever tried. Apps from F-Droid, from GitHub or installed by hand are on no list at all.",
        "AppListBackup writes that list for you. For every installed app it records the name, package name, version, install and update dates, the install source, SDK levels and the icon. You get one file in HTML, CSV or Markdown, saved to a folder you choose, that opens on any device without the app.",
        "It is built to run without you. Set it up once in Tasker, MacroDroid or Automate, or call it with a broadcast intent, and you always have a recent record: every week, when the phone charges, or before a system update."],
    who=["You are about to factory-reset, flash a custom ROM or move to a new phone, and want to rebuild your setup without guessing.",
         "You install apps from several sources, such as F-Droid, the Play Store and APK files, and want to know which app came from where.",
         "You want a dated record of app versions, for example to see what changed before a problem started.",
         "You manage several devices and want the app list of each one as CSV.",
         "You already automate your phone and want the app list refreshed on a schedule."],
    ),
"termux-secondary-user": dict(
    title="Termux Secondary User: run Termux in Android secondary users and GrapheneOS profiles",
    problem_title="\"Termux can only be run as the primary user\"",
    problem=[
        "Android lets you split a phone into several users or profiles, and GrapheneOS users in particular rely on that to keep parts of their life apart. Termux does not follow you there. Start it in any user other than the first one and it stops with the message \"can only be run as the primary user\".",
        "The reason is a path. Termux and every package it ships are built around " + c("/data/data/com.termux") + ", which belongs to user 0. In another user, the app's data is somewhere else, and thousands of prebuilt packages would have to be rebuilt to match.",
        "Termux Secondary User solves it from the other side. Instead of changing Termux's paths, it makes the expected path point at the current user's data, with one bind mount that exists only inside the Termux process. The packages stay the same, " + c("pkg upgrade") + " keeps working, and user 0 is not touched."],
    who=["You use secondary users or profiles on a rooted phone and want a terminal inside them.",
         "You keep work and personal use in separate Android users and need Termux in more than one.",
         "You want a change you can audit: a short patch set on the official Termux source, not a fork with its own package repository."],
    ),
}

def intro(a):
    m = MORE[a["slug"]]
    return (SPOT[a["slug"]] + "\n"
            + section("// The problem", m["problem_title"], "".join(f"<p>{p}</p>" for p in m["problem"]), "problem")
            + section("// Audience", "Who it is for", ul(m["who"]), "audience"))

# ---------------------------------------------------------------- step by step
# One practical guide per project: what Android offers by itself, then the steps with the app.
# seo.py publishes the steps as HowTo structured data.
GUIDE = {
"filewall": dict(
    code="// Field guide", title="How to stop an Android app from reading all your files",
    before=[
        "Start with what Android gives you. On Android 14 and newer, the photo permission dialog offers <b>Select photos and videos</b> instead of full access: take it. Under <b>Settings &gt; Apps &gt; Special app access &gt; All files access</b>, switch off every app that does not need it. And prefer apps that open files through the system file picker, because they never hold broad storage access in the first place.",
        "What Android cannot do is make a rule for one folder, put a time limit on it, or show you afterwards what was opened. For the files where that matters, use Filewall:"],
    steps=[
        "Install Filewall from F-Droid and set a PIN in its settings. The PIN is off until you set it.",
        "Put the files you want to protect into Filewall. It appears as a storage location in Android's file picker, next to Downloads and your cloud drives.",
        "When an app needs one of those files, choose Filewall as the location in the picker that the app opens.",
        "Filewall shows a request card with the app's name and the file. Allow it for a time you choose, decline it, or block the app.",
        "Look at the access log from time to time. It lists what each app asked for and whether it got it."],
    after=["Filewall protects what you keep inside it. Files in Downloads or DCIM stay under Android's normal rules until you move them in. It works with any app that opens or saves files through the system picker, and the app does not need to know that Filewall exists."]),
"termux-vault": dict(
    code="// Field guide", title="How to keep tokens and passwords out of your Termux history",
    before=[
        "The shell has two habits that help. With " + c("HISTCONTROL=ignorespace") + " set, bash does not record a command that starts with a space. And a script can read a token from a file with " + c("chmod 600") + " instead of taking it on the command line.",
        "Both keep the secret out of the history file. Both still leave it in plain text somewhere in Termux's home directory, where a backup, a synced dotfiles folder or anyone holding the unlocked phone can read it. To keep the command itself encrypted:"],
    steps=[
        "Install Termux and Termux Vault from F-Droid, in the same Android profile.",
        "In Termux, allow other apps to run commands. The three lines are listed above, under <b>Before the first run</b>.",
        "Create your vault with a passphrase. Make it long: it is the only thing that protects a copied vault file.",
        "Add the command with the secret in it. Give it a title that does not contain the secret, because titles are not encrypted.",
        "Tap the entry and unlock. The command runs in Termux and ends with one result line.",
        "Remove the old copies: delete the line from " + c("~/.bash_history") + ", from scripts and from notes. If the token sat in plain text for a long time, replace it."],
    after=["A widget or a Tasker task can ask for a run, but it cannot unlock the vault: you still see the prompt. To move to a new phone, export the vault as one line of encrypted text and restore it there."]),
"applistbackup": dict(
    code="// Field guide", title="How to save a list of your installed apps before a factory reset",
    before=[
        "Android has two partial answers. From a computer, " + c("adb shell pm list packages -3") + " prints the package names of the apps you installed. In the Play Store, <b>Manage apps &amp; device</b> lists what came from the Play Store.",
        "Neither gives you names, versions, install sources and dates in one file that you can read on another device. For that:"],
    steps=[
        "Install AppListBackup from F-Droid.",
        "In Settings, choose the backup folder with Android's folder picker. Pick a folder that leaves the phone, such as one your sync app uploads, or plan to copy the file yourself.",
        "Choose the formats. HTML is the one to read later. CSV suits a spreadsheet.",
        "Tap <b>Back up now</b>. The viewer opens with the result.",
        "Before the reset, make sure the file is somewhere other than the phone: a computer, a synced folder or an e-mail to yourself.",
        "After the reset, open the HTML file in any browser, sort or filter it, and reinstall what you need."],
    after=["The list is a record, not a restore. AppListBackup saves no APK files and no app data, so run your usual backup as well. To keep the record current without thinking about it, let Tasker, MacroDroid or Automate run it on a schedule, as described under <b>Trigger it from anywhere</b>."]),
"termux-secondary-user": dict(
    code="// Field guide", title="How to run Termux in a secondary user or profile",
    before=[
        "Without root there is no way around the limit today: official Termux runs in the first user only, so the choice is to use it there.",
        "On a phone rooted with Magisk, this build makes it work in the other users:"],
    steps=[
        "In Magisk's settings, set <b>Multiuser Mode</b> to User-Independent or Device Owner Managed, and <b>Mount Namespace Mode</b> to Inherit Namespace.",
        "Uninstall official Termux and its plugins in every user. Save what you need first, because nothing is migrated.",
        "Download the APK for your device from the release page: " + c("arm64-v8a") + " for almost every phone. Check it against " + c("SHA256SUMS.txt") + " and the certificate fingerprint above.",
        "Install it and open it in the secondary user. Approve the root request for Termux. If your Magisk version shows no prompt, grant Termux root in Magisk's Superuser tab first.",
        "Check the result: " + c("echo $TERMUX__USER_ID") + " prints the number of the user, and " + c("pkg update") + " works as usual."],
    after=["In the first user nothing changes: the same build starts there like normal Termux and never asks for root."]),
}

def guide(a):
    g = GUIDE[a["slug"]]
    return section(g["code"], g["title"],
                   "".join(f"<p>{x}</p>" for x in g["before"]) + ol(g["steps"])
                   + "".join(f"<p>{x}</p>" for x in g["after"]), "guide")

# ---------------------------------------------------------------- latest release
# tools/releases.json is written by tools/releases.py from the public GitHub releases.
try:
    REL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "releases.json")))
except (OSError, ValueError):
    REL = {}

MONTHS = "January February March April May June July August September October November December".split()

def nice_date(d):
    y, m, day = d.split("-")
    return f"{int(day)} {MONTHS[int(m) - 1]} {y}"

def size(n):
    return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{max(1, round(n / 1024))} kB"

def inline(txt):
    txt = E(txt, quote=False)
    txt = re.sub(r"`([^`]+)`", r"<code>\1</code>", txt)
    txt = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", txt)
    return txt

def notes_html(md):
    """Release notes use a small part of Markdown: headings, bullets, bold and code."""
    lines, out, para, items = md.split("\n"), [], [], []
    def flush():
        nonlocal para, items
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
        if items:
            out.append('<ul class="list">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
        para, items = [], []
    for n, raw in enumerate(lines):
        line = raw.strip()
        nxt = next((l.strip() for l in lines[n + 1:] if l.strip()), "")
        if not line:
            if not items:
                flush()
            continue
        if line.startswith("#"):
            flush()
            if not line.startswith("## "):          # the "## <name> <version>" title repeats ours
                out.append("<h3>" + inline(line.lstrip("# ")) + "</h3>")
        elif line[:2] in ("* ", "- "):
            if para:
                flush()
            items.append(line[2:])
        elif items and raw[:1] in " \t":
            items[-1] += " " + line
        elif not para and len(line) < 30 and line[-1] not in ".:!?" and nxt[:2] in ("* ", "- "):
            flush()
            out.append("<h3>" + inline(line) + "</h3>")
        else:
            if items:
                flush()
            para.append(line)
    flush()
    return "".join(out)

def release_body(r):
    files = "".join(f'<li><a href="{E(f["url"])}" rel="noopener noreferrer">{E(f["name"])}</a><span>{size(f["size"])}</span></li>'
                    for f in r["assets"])
    return (notes_html(r["notes"]) or '<p>No notes were published for this version.</p>') \
        + (f'<h3>Files</h3><ul class="files">{files}</ul>' if files else "")

def release(a):
    r = REL.get(a["slug"])
    if not r:
        return ""
    body = (f'<p class="rel-meta">Released <time datetime="{r["date"]}">{nice_date(r["date"])}</time>'
            f' &middot; <a href="releases/">Version history &rarr;</a>'
            f' &middot; <a href="{E(r["url"])}" rel="noopener noreferrer">On GitHub &rarr;</a>'
            f' &middot; <a href="/releases.xml">Feed &rarr;</a></p>'
            + release_body(r)
            + '<p class="note">Taken from the project\'s public release on GitHub when this page was built.</p>')
    return section("// Latest release", f'Version {r["version"]}', f'<div class="rel">{body}</div>', "release")

def history_page(a):
    """apps/<slug>/releases/: every published version with its notes and files."""
    r = REL[a["slug"]]
    secs = "".join(
        section(f'// {nice_date(h["date"])}', f'Version {h["version"]}',
                f'<div class="rel"><p class="rel-meta">Released <time datetime="{h["date"]}">{nice_date(h["date"])}</time>'
                f' &middot; <a href="{E(h["url"])}" rel="noopener noreferrer">On GitHub &rarr;</a></p>{release_body(h)}</div>',
                "v" + re.sub(r"[^0-9A-Za-z.-]", "", h["version"]))
        for h in r["history"])
    up = "../../../"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(a["name"])} version history and changelog | AndroidLabs</title>
<meta name="description" content="Every published version of {E(a["name"])}, with release notes and download files. The latest is {E(r["version"])}, released {nice_date(r["date"])}.">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; font-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="color-scheme" content="dark light">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/img/favicon.svg?v=5" type="image/svg+xml">
<link rel="icon" href="/assets/img/favicon-32.png?v=5" type="image/png" sizes="32x32">
<link rel="stylesheet" href="{up}assets/style.css?v={V}">
</head>
<body>
{NAV.replace("{V}", V).replace("../../", up)}
<main>
<section class="dhero wrap">
  <p class="crumb"><a href="{up}">~/androidlabs</a> / <a href="{up}#apps">apps</a> / <a href="../">{E(a["slug"])}</a> / releases</p>
  <p class="kicker">// File {a["file"]} &middot; Change log</p>
  <h1>{E(a["name"])} version history</h1>
  <p class="lede">Every published version, newest first, with its release notes and files. The list is refreshed from the project's public releases on GitHub.</p>
  <div class="cta"><a class="btn btn-primary" href="../">About {E(a["name"])} &rarr;</a><a class="btn btn-ghost" href="/releases.xml">Release feed &rarr;</a></div>
</section>
<div class="wrap dbody">
{secs}
</div>
</main>
{FOOT.replace("{V}", V).replace("../../", up)}
</body>
</html>
"""

def spec_rows(a):
    rows, r = list(a["spec"]), REL.get(a["slug"])
    if r:
        for i, (k, v) in enumerate(rows):
            if k == "Version":
                rows[i] = (k, v.replace(str(v).split(",")[0], r["version"], 1))
                rows.insert(i + 1, ("Released", f'<time datetime="{r["date"]}">{nice_date(r["date"])}</time>'))
                break
    return rows

NAV = """<header class="nav">
  <div class="wrap nav-in">
    <a class="brand" href="../../" aria-label="AndroidLabs home">
      <img class="mark" src="../../assets/img/logo.svg?v={V}" width="30" height="31" alt="">
      <span class="brand-text">ANDROID/LABS</span>
    </a>
    <nav aria-label="Main">
      <a href="../../#apps">Apps</a>
      <a href="../../#protocol">Protocol</a>
      <a href="../../#lab">The lab</a>
      <a href="../../#verify">Verify</a>
      <a href="../../#contact">Contact</a>
      <a class="btn-source" href="https://github.com/AndroidLabs-org" rel="noopener noreferrer"><span aria-hidden="true">&lt;&gt;</span> Source</a>
    </nav>
  </div>
</header>"""

FOOT = """<footer class="foot">
  <div class="wrap foot-in">
    <div class="foot-l"><img src="../../assets/img/logo.svg?v={V}" width="22" height="23" alt=""><p>ANDROID/LABS &middot; NO COOKIES ON THIS SITE<br>COPYLEFT &middot; ALL RIGHTS REVERSED &middot; <a href="https://www.gnu.org/licenses/gpl-3.0.html" rel="noopener noreferrer">GPL-3.0</a></p></div>
    <p class="foot-r">Not affiliated with Google or the Termux project. Android is a trademark of Google LLC. The Android robot is reproduced or modified from work created and shared by Google and used according to terms described in the Creative Commons 3.0 Attribution License.</p>
  </div>
</footer>"""

def page(a, prev, nxt):
    icon = (f'<img src="../../assets/img/{a["icon"]}" width="72" height="72" alt="">' if a["icon"]
            else '<span class="icon-term big" aria-hidden="true">&gt;_</span>')
    tags = "".join(f'<li class="{k}">{E(t)}</li>' for t, k in a["tags"])
    links = "".join(f'<a class="btn {"btn-primary" if p else "btn-ghost"}" href="{u}" rel="noopener noreferrer">{E(t)} &rarr;</a>'
                    for t, u, p in a["links"])
    spec = "".join(f"<div><dt>{E(k)}</dt><dd>{v}</dd></div>" for k, v in spec_rows(a))
    pn = (f'<a class="pn" href="../{prev["slug"]}/"><span>&larr; File {prev["file"]}</span>{E(prev["name"])}</a>'
          f'<a class="pn r" href="../{nxt["slug"]}/"><span>File {nxt["file"]} &rarr;</span>{E(nxt["name"])}</a>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(MORE[a["slug"]]["title"])} | AndroidLabs</title>
<meta name="description" content="{E(a["lede"])}">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; font-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="color-scheme" content="dark light">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/assets/img/favicon.svg?v=5" type="image/svg+xml">
<link rel="icon" href="/assets/img/favicon-32.png?v=5" type="image/png" sizes="32x32">
<link rel="stylesheet" href="../../assets/style.css?v={V}">
</head>
<body>
{NAV.replace("{V}", V)}
<main>
<section class="dhero wrap">
  <p class="crumb"><a href="../../">~/androidlabs</a> / <a href="../../#apps">apps</a> / {E(a["slug"])}</p>
  <div class="dhero-grid">
    <div>
      <p class="kicker">// File {a["file"]} &middot; Declassified</p>
      <div class="dtitle">{icon}<div><h1>{E(a["name"])}</h1><code>{E(a["pkg"])}</code></div></div>
      <p class="dtag">{E(a["tagline"])}</p>
      <p class="lede">{E(a["lede"])}</p>
      <ul class="tags">{tags}</ul>
      <div class="cta">{links}</div>
    </div>
    <aside class="spec" aria-label="Specification">
      <p class="req-label">Spec sheet</p>
      <dl>{spec}</dl>
    </aside>
  </div>
</section>
<div class="wrap dbody">
{intro(a)}
{a["body"]()}
{guide(a)}
{release(a)}
<div class="pager" role="navigation" aria-label="Other projects">{pn}</div>
</div>
</main>
{FOOT.replace("{V}", V)}
</body>
</html>
"""

for i, a in enumerate(APPS):
    d = os.path.join(SITE, "apps", a["slug"])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w") as f:
        f.write(page(a, APPS[i - 1], APPS[(i + 1) % len(APPS)]))
    if a["slug"] in REL:
        os.makedirs(os.path.join(d, "releases"), exist_ok=True)
        with open(os.path.join(d, "releases", "index.html"), "w") as f:
            f.write(history_page(a))
    print("wrote", a["slug"])

# the home page lists the versions too
home = os.path.join(SITE, "index.html")
h = open(home).read()
for slug, key in (("filewall", "org.androidlabs.filewall"), ("termux-vault", "org.androidlabs.termuxvault"),
                  ("applistbackup", "org.androidlabs.applistbackup"), ("termux-secondary-user", "termux-secondary-user")):
    if slug in REL:
        pre = "" if slug == "termux-secondary-user" else "v"
        h = re.sub(r'(<span>' + re.escape(key) + r'</span><span class="v">)[^<]*', lambda m: m.group(1) + pre + E(REL[slug]["version"]), h)
if "termux-secondary-user" in REL:
    h = re.sub(r'(<code>patch set &middot; )[^<]*', lambda m: m.group(1) + E(REL["termux-secondary-user"]["version"]), h)
open(home, "w").write(h)
