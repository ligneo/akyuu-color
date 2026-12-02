# Akyuu colors

A dark purple color scheme with lavender accents and amber highlights.
Includes a KDE color scheme, palettes for qt5ct and qt6ct, OpenSCAD editor and
3D view schemes, a Thunderbird theme, and themes for Neovim, Claude Code and
terminals.

## Palette

![Akyuu terminal and editor palette](images/akyuu-palette.png)

## Qt preview

![Akyuu palette on Qt widgets](images/akyuu.png)

The Qt preview uses Qt Widgets with Fusion.

## Editors and terminals

Neovim (with a lualine theme), Claude Code, Ghostty, Kitty, Alacritty and a
TextMate theme for bat and Sublime Text. Each is a single file to copy; see
[Editors and terminals](docs/Editors-and-terminals.md).

## Install

Copy the KDE scheme to your user color-scheme directory:

```sh
install -Dm644 Akyuu.colors "${XDG_DATA_HOME:-$HOME/.local/share}/color-schemes/Akyuu.colors"
```

Select **Akyuu** in Plasma's Colors settings or in the application's color-scheme
menu. For Qt applications outside Plasma, follow the [Qt 5/6 guide](docs/Installation.md).

## Thunderbird

Run `tools/install-thunderbird.sh`, install `dist/akyuu-thunderbird.xpi` from
Add-ons and Themes, then quit and restart Thunderbird. See the
[Thunderbird guide](docs/Thunderbird.md).

## Documentation

- [Installation](docs/Installation.md)
- [Thunderbird](docs/Thunderbird.md)
- [Troubleshooting](docs/Troubleshooting.md)
- [Regenerating the Qt palettes](docs/Development.md)
- [Editors and terminals](docs/Editors-and-terminals.md)

## License

[GPL-3.0-or-later](LICENSE). See [COPYRIGHT](COPYRIGHT) for copyright information.
