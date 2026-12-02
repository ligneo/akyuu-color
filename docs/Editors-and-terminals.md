# Editors and terminals

Every file here is plain configuration with no plugin or runtime dependency.

| Application | File | Install to |
|---|---|---|
| Neovim | `neovim/colors/akyuu.lua` | `~/.config/nvim/colors/akyuu.lua` |
| lualine | `neovim/lua/lualine/themes/akyuu.lua` | `~/.config/nvim/lua/lualine/themes/akyuu.lua` |
| Claude Code | `claude-code/akyuu.json` | `~/.claude/themes/akyuu.json` |
| Ghostty | `terminals/ghostty/Akyuu` | `~/.config/ghostty/themes/Akyuu` |
| Kitty | `terminals/kitty/akyuu.conf` | `~/.config/kitty/akyuu.conf` |
| Alacritty | `terminals/alacritty/akyuu.toml` | `~/.config/alacritty/akyuu.toml` |
| bat, Sublime Text, other TextMate hosts | `tmtheme/Akyuu.tmTheme` | see below |

## Neovim

```sh
install -Dm644 neovim/colors/akyuu.lua ~/.config/nvim/colors/akyuu.lua
```

Then `:colorscheme akyuu`, or `vim.cmd.colorscheme("akyuu")` in `init.lua`.
It uses true colours (`termguicolors`, on by default in recent Neovim). The scheme
covers the built-in UI, Tree-sitter, LSP, diagnostics, diffs and plugins such as
nvim-cmp, gitsigns, nvim-tree, lazy.nvim and mason.

For lualine, install the second file and set `options = { theme = "akyuu" }`:

```sh
install -Dm644 neovim/lua/lualine/themes/akyuu.lua ~/.config/nvim/lua/lualine/themes/akyuu.lua
```

## Claude Code

```sh
install -Dm644 claude-code/akyuu.json ~/.claude/themes/akyuu.json
```

Select **Akyuu** with `/theme`. It builds on the `dark-ansi` theme, so the text
colours follow the terminal palette; use it together with one of the terminal
themes below. It only overrides the mouse selection colour, which `dark-ansi` paints
in a way that leaves light text on a light background.

## Terminals

Ghostty:

```sh
install -Dm644 terminals/ghostty/Akyuu ~/.config/ghostty/themes/Akyuu
```

Add `theme = Akyuu` to `~/.config/ghostty/config`.

Kitty:

```sh
install -Dm644 terminals/kitty/akyuu.conf ~/.config/kitty/akyuu.conf
```

Add `include akyuu.conf` to `~/.config/kitty/kitty.conf`, then reload with
Ctrl+Shift+F5.

Alacritty (0.14 or newer):

```sh
install -Dm644 terminals/alacritty/akyuu.toml ~/.config/alacritty/akyuu.toml
```

Add to `~/.config/alacritty/alacritty.toml`:

```toml
[general]
import = ["~/.config/alacritty/akyuu.toml"]
```

## TextMate theme (bat, Sublime Text)

bat:

```sh
mkdir -p "$(bat --config-dir)/themes"
cp tmtheme/Akyuu.tmTheme "$(bat --config-dir)/themes/"
bat cache --build
```

Use it with `bat --theme=Akyuu`, or put `--theme="Akyuu"` in `$(bat --config-dir)/config`.
Sublime Text and other TextMate-compatible editors can load the same file directly.
`Akyuu.tmTheme` is maintained by hand rather than generated.

## Regenerating

```sh
python3 tools/export-editors-terminals.py PALETTE_JSON
```

The Neovim highlight groups live in `tools/akyuu_editor_themes.py`.

Checked with Neovim 0.12 (`:colorscheme akyuu` sets `Normal` to `#1b1726`),
`ghostty +validate-config`, Kitty's own config loader and `bat` with the theme cache.
The Alacritty file was checked as valid TOML; Alacritty itself was not run.
