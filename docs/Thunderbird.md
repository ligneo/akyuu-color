# Thunderbird

The Thunderbird theme has two parts:

| File | What it colours |
|---|---|
| `thunderbird/theme/manifest.json` | Window frame, tabs, toolbars, search fields, menus (a WebExtension theme) |
| `thunderbird/userChrome.css` | Message list, folder pane, unread badges, selection, calendar and tasks |
| `thunderbird/userContent.css` | Address book, settings pages and the message reading pane |

A WebExtension theme cannot reach the message list or the address book, so the
stylesheets are needed for the full look. They were tested on Thunderbird 140 ESR.

## Install

```sh
tools/install-thunderbird.sh
```

The script finds the default profile (native, Flatpak or Snap), copies both
stylesheets into `<profile>/chrome/`, keeps any previous copies as `*.bak-<timestamp>`,
enables `toolkit.legacyUserProfileCustomizations.stylesheets` in `user.js` and
builds `dist/akyuu-thunderbird.xpi`. Pass a profile directory to choose another
profile. It needs `zip`.

Then:

1. In Thunderbird open **Add-ons and Themes**, click the gear and choose
   **Install Add-on From File**. Pick `dist/akyuu-thunderbird.xpi`.
2. Quit Thunderbird completely with **Ctrl+Q** (closing the window may leave it
   running in the background) and start it again. The stylesheets are only read at
   startup.

### Manual install

1. Settings > General > Config Editor: set
   `toolkit.legacyUserProfileCustomizations.stylesheets` to `true`.
2. Copy `userChrome.css` and `userContent.css` into a `chrome` folder inside your
   profile (Help > Troubleshooting Information > Profile Folder).
3. Zip `thunderbird/theme/manifest.json` into a `.xpi` and install it as above.

## Material icons (optional)

```sh
tools/install-thunderbird.sh --icons
```

`thunderbird/icons.css` replaces about 150 of Thunderbird's icons with Material
Symbols Rounded glyphs in Akyuu colours: lavender for general icons and a hue of
their own for folder types (sent green, spam red, folders amber). Icons without a
Material counterpart, such as calendar attendee states, keep Thunderbird's artwork.
Running the installer again without `--icons` removes the icon set.

The colours are baked into each glyph because Thunderbird's `context-fill` does not
apply to icons supplied by a user stylesheet. Filled (primary) buttons get a dark copy
of their icons so they stay visible.

Regenerate it against the installed Thunderbird, since the icon list changes between
versions:

```sh
python3 tools/export-thunderbird-icons.py PALETTE_JSON /path/to/thunderbird/omni.ja
```

The glyphs come from the `@material-symbols/svg-400` npm package (Apache-2.0).

## Message dark mode switch

The sun/moon switch in the message header (`mail.dark-reader.enabled`) is followed:
with it on, messages use the Akyuu dark background; with it off, a light Akyuu
background (`#fbfaff`, text `#2a2340`, links `#7a5cc4`).

## What it does not change

- Colours that an email sets on its own HTML, such as coloured tables or banners,
  are shown as sent. Plain and lightly styled messages use the Akyuu background.
- The start page ("Welcome to Thunderbird") is a web page and keeps its own design.

## Regenerating

The files are generated from the Akyuu desktop palette JSON:

```sh
python3 tools/export-thunderbird.py PALETTE_JSON
```

The stylesheets remap Thunderbird's design tokens (`--color-gray-*`,
`--layout-background-*`, `--selected-item-color` and related variables) instead of
targeting individual widgets. If a Thunderbird update brings back grey or blue
surfaces, sample the colour from a screenshot and look up which token produces it in
Thunderbird's `omni.ja` (`chrome/classic/skin/classic/messenger/`).

## Uninstall

Delete `userChrome.css` and `userContent.css` from `<profile>/chrome/`, switch back to
the default theme in Add-ons and Themes, and restart Thunderbird.
