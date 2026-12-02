#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 cenky <cenkkgl@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate thunderbird/icons.css: Material Symbols in place of Thunderbird's icons.

Usage: python3 tools/export-thunderbird-icons.py PALETTE_JSON OMNI_JA [OUTPUT]

OMNI_JA is Thunderbird's own omni.ja (for example
/usr/lib/thunderbird/omni.ja or, for the Flatpak, .../files/lib/thunderbird/omni.ja).
The --icon-* variables and their sizes are read from it, so the result matches the
installed version. Each mapped icon is replaced by the Material Symbols Rounded
glyph (Apache-2.0, fetched from the @material-symbols/svg-400 npm package) with the
colour baked in: Thunderbird's context-fill does not reach data: URIs from a user
stylesheet. Icons without a mapping keep Thunderbird's own artwork.
"""
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

PACKAGE = "https://cdn.jsdelivr.net/npm/@material-symbols/svg-400@0.27.0/rounded/{}.svg"

# Thunderbird base icon name -> Material Symbols name
MAP = {
    "account-settings": "manage_accounts", "add": "add", "address-book": "contacts",
    "address-book-new": "contacts", "address-book-remote": "contacts",
    "app-menu": "menu", "app-menu-addon": "menu", "app-menu-badged": "menu",
    "archive": "archive", "attachment": "attach_file", "bell": "notifications",
    "bell-disabled": "notifications_off", "bell-ring": "notifications_active",
    "calendar": "calendar_month", "calendar-today": "today", "calendar-empty": "calendar_today",
    "calendar-invite": "event_available", "chat": "chat", "check": "check",
    "circle-add": "add_circle", "clock": "schedule", "close": "close", "collapse": "unfold_less",
    "contact": "person", "conversation": "forum", "copy": "content_copy", "cut": "content_cut",
    "display-options": "tune", "download": "download", "cloud-download": "cloud_download",
    "draft": "draft", "error-circle": "error", "export": "upload", "extension": "extension",
    "eye": "visibility", "hidden": "visibility_off", "file": "description",
    "file-draft": "draft", "filter": "filter_list", "folder": "folder",
    "folder-compact": "folder", "folder-filter": "filter_alt", "folder-rss": "rss_feed",
    "folder-save": "saved_search", "font": "text_fields", "forward": "forward",
    "get-mail": "move_to_inbox", "globe": "language", "heart": "favorite",
    "import": "download", "inbox": "inbox", "info": "info", "kebab": "more_vert",
    "key": "key", "layout": "view_quilt", "link": "link", "lock": "lock",
    "lock-disabled": "lock_open", "mail": "mail", "mail-list": "contact_mail",
    "more": "more_horiz", "nav-back": "arrow_back", "nav-forward": "arrow_forward",
    "nav-left": "chevron_left", "nav-right": "chevron_right", "nav-up": "keyboard_arrow_up",
    "nav-down": "keyboard_arrow_down", "nav-today": "today", "new-address-book": "library_add",
    "new-chat": "add_comment", "new-contact": "person_add", "new-event": "event",
    "new-mail": "edit_square", "new-task": "add_task", "newsletter": "newspaper",
    "notification": "notifications", "offline": "cloud_off", "online": "cloud_done",
    "outbox": "outbox", "paint-brush": "brush", "paste": "content_paste", "pencil": "edit",
    "pin": "keep", "print": "print", "priority": "priority_high", "question": "help",
    "quit": "logout", "quote": "format_quote", "recurrence": "repeat", "remove": "remove",
    "reply": "reply", "reply-all": "reply_all", "restore": "history", "rss": "rss_feed",
    "search": "search", "sent": "send", "settings": "settings", "shield": "shield",
    "sort": "sort", "spaces-menu": "menu", "spam": "report", "star": "star", "sync": "sync",
    "tag": "sell", "tasks": "task_alt", "template": "article", "thread": "forum",
    "tools": "build", "trash": "delete", "unread": "mark_email_unread", "upload": "upload",
    "user": "person", "user-list": "group", "video": "videocam", "warning": "warning",
    "compress": "compress", "receipt": "receipt_long", "print-preview": "preview",
}
SUFFIX = re.compile(r"-(xs|sm|md|lg|col)$")

# Icons that appear on filled primary buttons (New Message, New Event, New Contact...)
ON_PRIMARY = {
    "add", "circle-add", "new-mail", "pencil", "new-event", "new-task", "new-contact",
    "new-address-book", "new-chat", "check", "download", "cloud-download", "get-mail",
    "search", "reply", "reply-all", "forward", "mail",
}
# Variables that Thunderbird defines as var(--icon-...) on :root
ALIASES = {
    "--folder-pane-icon-new": "--icon-add",
    "--folder-pane-icon-download": "--icon-cloud-download",
}


def glyph(svg, size, fill):
    svg = svg.replace('width="48" height="48"', f'width="{size}" height="{size}"', 1)
    svg = svg.replace("<svg ", f'<svg fill="{fill}" ', 1)
    return "data:image/svg+xml," + urllib.parse.quote(svg, safe=" =:/'-.,")


def colour(base, d, ansi):
    """Folder-type icons keep a hue of their own, everything else uses the icon ink."""
    special = {
        "inbox": d["primary"], "draft": ansi[5], "file-draft": ansi[5], "sent": ansi[2],
        "spam": ansi[1], "trash": d["outline"], "archive": ansi[3], "outbox": ansi[6],
        "folder": d["tertiary"], "folder-compact": d["tertiary"], "folder-rss": ansi[3],
        "rss": ansi[3], "template": d["outline"], "warning": d["tertiary"],
        "error-circle": ansi[1], "star": d["tertiary"],
    }
    return special.get(base, d["onSurfaceVariant"])


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    palette = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    d, ansi = palette["dark"], palette["ansi"]
    out = Path(sys.argv[3]) if len(sys.argv) == 4 else Path(__file__).resolve().parent.parent / "thunderbird" / "icons.css"

    with zipfile.ZipFile(sys.argv[2]) as z:
        css = z.read("chrome/classic/skin/classic/messenger/icons.css").decode()
        decl = dict(re.findall(r'(--icon-[a-z0-9-]+):\s*url\("chrome://messenger/skin/([^"]+)"\)', css))
        sizes = {}
        for var, rel in decl.items():
            try:
                svg = z.read("chrome/classic/skin/classic/messenger/" + rel).decode()
                m = re.search(r'<svg[^>]*\swidth="(\d+)"', svg)
                sizes[var] = int(m.group(1)) if m else 16
            except KeyError:
                sizes[var] = 16

    cache, lines, kept, primary = {}, [], [], []
    for var in sorted(decl):
        base = SUFFIX.sub("", var[len("--icon-"):])
        name = MAP.get(base)
        if not name:
            kept.append(var)
            continue
        if name not in cache:
            try:
                with urllib.request.urlopen(PACKAGE.format(name), timeout=30) as r:
                    cache[name] = r.read().decode()
            except urllib.error.HTTPError:
                cache[name] = None
                print(f"missing glyph: {name}", file=sys.stderr)
        if cache[name] is None:
            kept.append(var)
            continue
        lines.append(f'  {var}: url("{glyph(cache[name], sizes[var], colour(base, d, ansi))}") !important;')
        if base in ON_PRIMARY:
            primary.append(f'  {var}: url("{glyph(cache[name], sizes[var], d["onPrimary"])}") !important;')

    header = (
        "/* Akyuu Material icons for Thunderbird - generated by tools/export-thunderbird-icons.py,\n"
        "   do not hand edit. Glyphs: Material Symbols Rounded, Apache-2.0, Google.\n"
        f"   {len(lines)} icons replaced, {len(kept)} kept from Thunderbird. */\n\n"
    )
    # Colours are baked in, so filled (lavender) buttons need a dark copy of their icons.
    # Pane-level aliases are resolved on :root and must be repeated here.
    aliases = "\n".join(f"  {k}: var({v}) !important;" for k, v in ALIASES.items())
    out.write_text(
        header + ":root {\n" + "\n".join(lines) + "\n}\n\n"
        ".button-primary {\n" + "\n".join(primary) + "\n" + aliases + "\n}\n",
        encoding="utf-8",
    )
    print(f"{out}: {len(lines)} replaced, {len(kept)} kept")


if __name__ == "__main__":
    main()
