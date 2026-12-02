#!/bin/sh
# SPDX-FileCopyrightText: 2026 cenky <cenkkgl@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
# Install the Akyuu Thunderbird stylesheets and build the theme package.
#
# Usage: tools/install-thunderbird.sh [--icons] [PROFILE_DIR]
#
# --icons also installs the optional Material Symbols icon set (thunderbird/icons.css).
#
# Without PROFILE_DIR the default profile is read from installs.ini or
# profiles.ini in the usual native, Flatpak and Snap locations.
# Existing userChrome.css / userContent.css files are kept as *.bak-<timestamp>.
set -eu

repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
src="$repo/thunderbird"

find_profile() {
    for root in \
        "$HOME/.thunderbird" \
        "$HOME/.var/app/org.mozilla.Thunderbird/.thunderbird" \
        "$HOME/.var/app/org.mozilla.thunderbird_esr/.thunderbird" \
        "$HOME/snap/thunderbird/common/.thunderbird"; do
        [ -d "$root" ] || continue
        rel=""
        if [ -f "$root/installs.ini" ]; then
            rel=$(sed -n 's/^Default=//p' "$root/installs.ini" | head -n 1)
        fi
        if [ -z "$rel" ] && [ -f "$root/profiles.ini" ]; then
            rel=$(awk -F= '/^\[/{p=""} /^Path=/{p=$2} /^Default=1/{if(p!=""){print p; exit}}' "$root/profiles.ini")
        fi
        if [ -n "$rel" ] && [ -d "$root/$rel" ]; then
            echo "$root/$rel"
            return 0
        fi
    done
    return 1
}

icons=0
if [ "${1:-}" = "--icons" ]; then
    icons=1
    shift
fi

profile=${1:-}
if [ -z "$profile" ]; then
    profile=$(find_profile) || {
        echo "No Thunderbird profile found. Pass the profile directory as an argument." >&2
        exit 1
    }
fi
[ -d "$profile" ] || { echo "Not a directory: $profile" >&2; exit 1; }

stamp=$(date +%Y%m%d-%H%M%S)
mkdir -p "$profile/chrome"
for f in userChrome.css userContent.css; do
    if [ -f "$profile/chrome/$f" ] && ! cmp -s "$src/$f" "$profile/chrome/$f"; then
        cp "$profile/chrome/$f" "$profile/chrome/$f.bak-$stamp"
        echo "Backed up $f to $f.bak-$stamp"
    fi
    cp "$src/$f" "$profile/chrome/$f"
done

if [ "$icons" = 1 ]; then
    cp "$src/icons.css" "$profile/chrome/akyuu-icons.css"
    { echo '@import url("akyuu-icons.css");'; cat "$src/userChrome.css"; } > "$profile/chrome/userChrome.css"
    echo "Installed Material icons"
else
    rm -f "$profile/chrome/akyuu-icons.css"
fi

pref='user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);'
if ! grep -qF 'toolkit.legacyUserProfileCustomizations.stylesheets' "$profile/user.js" 2>/dev/null; then
    printf '%s\n' "$pref" >> "$profile/user.js"
fi

mkdir -p "$repo/dist"
xpi="$repo/dist/akyuu-thunderbird.xpi"
rm -f "$xpi"
(cd "$src/theme" && zip -q -X "$xpi" manifest.json)

echo "Installed stylesheets into $profile/chrome"
echo "Theme package: $xpi"
echo "Next: Add-ons and Themes > gear > Install Add-on From File, pick the .xpi,"
echo "then quit Thunderbird completely (Ctrl+Q) and start it again."
