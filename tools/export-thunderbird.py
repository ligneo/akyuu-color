#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 cenky <cenkkgl@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate the Akyuu Thunderbird theme from the Akyuu desktop palette.

Usage: python3 tools/export-thunderbird.py PALETTE_JSON [OUTPUT_DIR]

Writes three files to OUTPUT_DIR (default: the repository's thunderbird/ directory):

  theme/manifest.json  WebExtension theme: window frame, tabs, toolbars, popups
  userChrome.css       message list, folder pane, badges, address book surfaces
  userContent.css      Thunderbird's own pages and the message reading pane

Thunderbird 128+ paints most surfaces from design tokens (--color-gray-*,
--layout-*, --selected-item-color). The stylesheets remap those tokens, so the
theme reaches panes that a WebExtension theme cannot. Tested on Thunderbird 140 ESR.
"""
import json
import sys
from pathlib import Path

VERSION = "1.0.0"

if len(sys.argv) not in (2, 3):
    sys.exit(__doc__)
palette = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
out_dir = Path(sys.argv[2]) if len(sys.argv) == 3 else Path(__file__).resolve().parent.parent / "thunderbird"


def colors(p):
    d, t = p["dark"], p["terminal"]
    return {
        # window frame and tabs
        "frame": d["surfaceContainerLowest"],
        "frame_inactive": d["surfaceContainerLowest"],
        "tab_background_text": d["onSurfaceVariant"],
        "tab_selected": d["surfaceContainer"],
        "tab_text": d["onSurface"],
        "tab_line": d["primary"],
        "tab_loading": d["tertiary"],
        # toolbars
        "toolbar": d["surfaceContainer"],
        "toolbar_text": d["onSurface"],
        "toolbar_top_separator": d["outlineVariant"],
        "toolbar_bottom_separator": d["outlineVariant"],
        "toolbar_vertical_separator": d["outlineVariant"],
        "button_background_hover": d["surfaceContainerHigh"],
        "button_background_active": d["primaryContainer"],
        "icons": d["onSurfaceVariant"],
        "icons_attention": d["tertiary"],
        # search and address fields
        "toolbar_field": d["surfaceContainerLow"],
        "toolbar_field_text": d["onSurface"],
        "toolbar_field_border": d["outlineVariant"],
        "toolbar_field_focus": d["surfaceContainerLow"],
        "toolbar_field_text_focus": d["onSurface"],
        "toolbar_field_border_focus": d["primary"],
        "toolbar_field_highlight": t["selectionBackground"],
        "toolbar_field_highlight_text": t["selectionForeground"],
        # folder pane, message list
        "sidebar": d["background"],
        "sidebar_text": d["onSurface"],
        "sidebar_border": d["outlineVariant"],
        "sidebar_highlight": d["primaryContainer"],
        "sidebar_highlight_text": d["onPrimaryContainer"],
        # menus and popups
        "popup": d["surfaceContainerHigh"],
        "popup_text": d["onSurface"],
        "popup_border": d["outlineVariant"],
        "popup_highlight": d["primaryContainer"],
        "popup_highlight_text": d["onPrimaryContainer"],
    }



def block(d):
    v = {
        # Grey scale -> Akyuu violet scale (dark side of light-dark() pairs).
        "--color-gray-90": d["background"],
        "--color-gray-80": d["surfaceContainer"],
        "--color-gray-70": d["surfaceContainerHigh"],
        "--color-gray-60": d["surfaceContainerHighest"],
        "--color-gray-50": d["outlineVariant"],
        "--color-gray-40": d["outline"],
        "--color-gray-30": d["onSurfaceVariant"],
        "--color-gray-20": d["onSurface"],
        "--color-gray-10": d["onSurface"],
        "--color-blue-50": d["primary"],
        "--color-blue-40": d["primary"],
        "--color-blue-60": d["primary"],
        # Selection and unread
        "--selected-item-color": d["primary"],
        "--selected-item-text-color": d["onPrimary"],
        "--listbox-selected-bg": d["primaryContainer"],
        "--listbox-focused-selected-bg": d["primaryContainer"],
        "--listbox-selected-color": d["onPrimaryContainer"],
        "--listbox-focused-selected-color": d["onPrimaryContainer"],
        "--listbox-hover": d["surfaceContainer"],
        "--treeitem-background-selected": d["primaryContainer"],
        "--treeitem-background-hover": d["surfaceContainer"],
        "--tree-card-background-selected": d["primaryContainer"],
        "--tree-card-background-selected-current": d["primaryContainer"],
        "--unread-color": d["tertiary"],
        "--folderpane-unread-count-background": d["primaryContainer"],
        "--folderpane-unread-count-text": d["onPrimaryContainer"],
        "--folderpane-unread-new-count-background": d["tertiary"],
        "--new-folder-color": d["tertiary"],
        "--folder-color-inbox": d["primary"],
        # Layout surfaces
        "--layout-background-0": d["background"],
        "--layout-background-1": d["surface"],
        "--layout-background-2": d["surfaceContainerLow"],
        "--layout-background-3": d["surfaceContainer"],
        "--layout-background-4": d["surfaceContainerHigh"],
        "--layout-color-0": d["onSurface"],
        "--layout-color-1": d["onSurface"],
        "--layout-color-2": d["onSurfaceVariant"],
        "--layout-color-3": d["outline"],
        "--layout-border-0": d["outlineVariant"],
        "--layout-border-1": d["outlineVariant"],
        "--layout-border-2": d["outline"],
        "--tree-view-bg": d["surface"],
        "--tree-card-background": d["surfaceContainerLow"],
        "--tree-card-border": d["outlineVariant"],
        "--tree-pane-background": d["surface"],
        # Window chrome
        "--spaces-bg-color": d["surface"],
        "--tabs-toolbar-background-color": "transparent",
    }
    return ":root {\n" + "".join(f"  {k}: {val} !important;\n" for k, val in v.items()) + "}\n"



USERCHROME = """\
/* Akyuu userChrome.css - generated by tools/export-thunderbird.py, do not hand edit. */

:root {{
  --akyuu-bg: {background};
  --akyuu-row: {background};
  --akyuu-row-alt: {surface};
  --akyuu-sel: {primaryContainer};
  --akyuu-sel-text: {onPrimaryContainer};
  --akyuu-text: {onSurface};
  --akyuu-muted: {onSurfaceVariant};
  --akyuu-accent: {primary};
  --akyuu-amber: {tertiary};
  --akyuu-border: {outlineVariant};
  --akyuu-container: {surfaceContainer};
}}

{tokens}

/* Message list: rows, alternating stripes, hover and selection */
#threadTree,
#threadTree > treechildren,
tree[is="thread-tree"]::part(table) {{
  background-color: var(--akyuu-bg) !important;
  color: var(--akyuu-text) !important;
}}
#threadTree treechildren::-moz-tree-row,
#threadTree tr {{
  background-color: var(--akyuu-row) !important;
}}
#threadTree treechildren::-moz-tree-row(odd),
#threadTree tr:nth-child(even) {{
  background-color: var(--akyuu-row-alt) !important;
}}
#threadTree treechildren::-moz-tree-row(hover),
#threadTree tr:hover {{
  background-color: var(--akyuu-container) !important;
}}
#threadTree treechildren::-moz-tree-row(selected),
#threadTree tr[selected],
#threadTree tr.selected {{
  background-color: var(--akyuu-sel) !important;
}}
#threadTree treechildren::-moz-tree-cell-text(selected),
#threadTree tr[selected] td {{
  color: var(--akyuu-sel-text) !important;
}}

/* Unread: amber/lavender instead of Thunderbird blue */
#threadTree treechildren::-moz-tree-cell-text(unread),
#threadTree tr.unread td,
.subject.unread {{
  color: var(--akyuu-amber) !important;
  font-weight: 600 !important;
}}

/* Folder pane counters and selected folder */
#folderTree treechildren::-moz-tree-row(selected),
#folderTree li.selected > .container,
li[is="folder-tree-row"].selected .container {{
  background-color: var(--akyuu-sel) !important;
  color: var(--akyuu-sel-text) !important;
}}
.unread-count,
.total-count,
.new-messages-count,
.folder-count-badge {{
  background-color: var(--akyuu-accent) !important;
  color: var(--akyuu-bg) !important;
}}

/* Card (vertical) view of the message list */
#threadTree[rows="thread-card"] tr,
.card-layout .thread-card-row {{
  background-color: var(--akyuu-row) !important;
  border-bottom: 1px solid var(--akyuu-border) !important;
}}
#threadTree[rows="thread-card"] tr[selected],
.card-layout .thread-card-row.selected {{
  background-color: var(--akyuu-sel) !important;
}}

/* Links and today-pane accents */
a, .text-link {{ color: var(--akyuu-accent) !important; }}
"""

USERCONTENT = """\
/* Akyuu userContent.css - generated by tools/export-thunderbird.py, do not hand edit. */

/* Thunderbird's own pages (address book, settings) are content documents. */
@-moz-document url-prefix("about:addressbook"), url-prefix("about:preferences"),
               url-prefix("about:addons"), url-prefix("chrome://messenger/") {{
{tokens}}}

/* Message body. Follows the sun/moon switch in the message header, which is the
   mail.dark-reader.enabled pref; Thunderbird's own messageBody.css uses the same query. */
@-moz-document url-prefix("imap:"), url-prefix("mailbox:"), url-prefix("imap-message:"),
               url-prefix("mailbox-message:"), url-prefix("news:"), url-prefix("about:blank") {{
  @media (prefers-color-scheme: dark) and -moz-pref("mail.dark-reader.enabled") {{
    html, body {{
      background-color: {background} !important;
      color: {onSurface} !important;
    }}
    a:link {{ color: {primary} !important; }}
    a:visited {{ color: {onSurfaceVariant} !important; }}
    blockquote[type="cite"] {{
      border-color: {outlineVariant} !important;
      color: {onSurfaceVariant} !important;
    }}
    pre, .moz-text-plain, .moz-text-flowed {{ color: {onSurface} !important; }}
  }}
  @media not -moz-pref("mail.dark-reader.enabled") {{
    html, body {{
      background-color: {light_bg} !important;
      color: {light_text} !important;
    }}
    a:link {{ color: {light_accent} !important; }}
    a:visited {{ color: {light_accent_hover} !important; }}
    blockquote[type="cite"] {{
      border-color: {light_line} !important;
      color: {light_muted} !important;
    }}
    pre, .moz-text-plain, .moz-text-flowed {{ color: {light_text} !important; }}
  }}
}}
"""

# Akyuu light. The desktop palette has no light mode yet; these are the light Akyuu
# values already in use by the Todo app (the Todo app's themes.json, "akyuu"."light").
LIGHT = {
    "light_bg": "#fbfaff",
    "light_text": "#2a2340",
    "light_muted": "#7d7396",
    "light_accent": "#7a5cc4",
    "light_accent_hover": "#5e43a8",
    "light_line": "#d9d0ea",
}


d = palette["dark"]
manifest = {
    "manifest_version": 2,
    "name": "Akyuu",
    "version": VERSION,
    "description": "Akyuu purple palette for Thunderbird.",
    "browser_specific_settings": {
        "gecko": {"id": "akyuu-theme@cenky.dev", "strict_min_version": "128.0"}
    },
    "theme": {
        "colors": colors(palette),
        "properties": {"color_scheme": "dark", "content_color_scheme": "dark"},
    },
}
(out_dir / "theme").mkdir(parents=True, exist_ok=True)
(out_dir / "theme" / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
(out_dir / "userChrome.css").write_text(USERCHROME.format(tokens=block(d), **d), encoding="utf-8")
(out_dir / "userContent.css").write_text(USERCONTENT.format(tokens=block(d), **d, **LIGHT), encoding="utf-8")
print(out_dir)
