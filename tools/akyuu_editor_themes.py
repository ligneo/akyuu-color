# SPDX-FileCopyrightText: 2026 cenky <cenkkgl@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate the Neovim, lualine and Claude Code themes from the Akyuu desktop palette.

Every color comes from the palette file: the `terminal`, `ansi`, `editor` and
`syntax` blocks. The generated Lua files have no dependencies; copy them into
~/.config/nvim (colors/akyuu.lua, lua/lualine/themes/akyuu.lua) and run
`:colorscheme akyuu`.
"""
import json

ANSI_NAMES = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
              "brblack", "brred", "brgreen", "bryellow", "brblue", "brmagenta", "brcyan", "brwhite"]


def colors(palette):
    """Flat name -> hex map: ANSI names, editor shades, terminal and syntax roles."""
    c = dict(zip(ANSI_NAMES, palette["ansi"]))
    c.update(palette["editor"])
    term = palette["terminal"]
    c.update(bg=term["background"], fg=term["foreground"], cursor=term["cursor"],
             softSelection=term["softSelection"], primary=palette["dark"]["primary"])
    for role, value in palette["syntax"].items():
        c[role] = value if value.startswith("#") else c[value]
    return c


def highlight_groups(c):
    g = {}

    def hl(name, fg=None, bg=None, **style):
        spec = {k: v for k, v in (("fg", fg), ("bg", bg)) if v}
        spec.update(style)
        g[name] = spec

    def link(name, target):
        g[name] = {"link": target}

    # Editor UI
    hl("Normal", c["fg"], c["bg"])
    hl("NormalNC", c["fg"], c["bg"])
    hl("NormalFloat", c["fg"], c["float"])
    hl("FloatBorder", c["border"], c["float"])
    hl("FloatTitle", c["primary"], c["float"], bold=True)
    hl("Cursor", c["bg"], c["cursor"])
    hl("CursorLine", bg=c["cursorLine"])
    link("CursorColumn", "CursorLine")
    link("ColorColumn", "CursorLine")
    hl("CursorLineNr", c["lineNrActive"], bold=True)
    hl("LineNr", c["lineNr"])
    link("LineNrAbove", "LineNr")
    link("LineNrBelow", "LineNr")
    hl("SignColumn", bg=c["bg"])
    hl("FoldColumn", c["lineNr"], c["bg"])
    hl("Folded", c["comment"], c["cursorLine"])
    hl("NonText", c["nonText"])
    link("Whitespace", "NonText")
    link("EndOfBuffer", "NonText")
    hl("SpecialKey", c["nonText"])
    hl("Visual", bg=c["visual"])
    link("VisualNOS", "Visual")
    hl("Search", c["bryellow"], c["searchBg"])
    hl("IncSearch", c["bg"], c["yellow"])
    link("CurSearch", "IncSearch")
    hl("Substitute", c["bg"], c["red"])
    hl("MatchParen", c["bryellow"], c["popupSelect"], bold=True)
    hl("WinSeparator", c["border"])
    link("VertSplit", "WinSeparator")
    hl("StatusLine", c["fg"], c["float"])
    hl("StatusLineNC", c["comment"], c["float"])
    hl("WinBar", c["fg"], c["bg"], bold=True)
    hl("WinBarNC", c["comment"], c["bg"])
    hl("TabLine", c["comment"], c["float"])
    hl("TabLineFill", bg=c["bg"])
    hl("TabLineSel", c["fg"], c["popupSelect"], bold=True)
    hl("Pmenu", c["fg"], c["float"])
    hl("PmenuSel", c["fg"], c["popupSelect"], bold=True)
    hl("PmenuSbar", bg=c["float"])
    hl("PmenuThumb", bg=c["border"])
    hl("PmenuKind", c["magenta"], c["float"])
    hl("PmenuExtra", c["comment"], c["float"])
    hl("WildMenu", c["fg"], c["popupSelect"])
    hl("Title", c["primary"], bold=True)
    hl("Directory", c["blue"])
    hl("Question", c["green"])
    hl("MoreMsg", c["green"])
    hl("OkMsg", c["green"])
    hl("ModeMsg", c["fg"], bold=True)
    hl("ErrorMsg", c["red"], bold=True)
    hl("WarningMsg", c["yellow"])
    hl("Conceal", c["comment"])
    hl("SpellBad", sp=c["red"], undercurl=True)
    hl("SpellCap", sp=c["yellow"], undercurl=True)
    hl("SpellRare", sp=c["magenta"], undercurl=True)
    hl("SpellLocal", sp=c["cyan"], undercurl=True)
    hl("QuickFixLine", bg=c["popupSelect"], bold=True)

    # Syntax
    hl("Comment", c["comment"], italic=True)
    hl("Constant", c["constant"])
    hl("String", c["string"])
    link("Character", "String")
    hl("Number", c["number"])
    link("Boolean", "Number")
    link("Float", "Number")
    hl("Identifier", c["fg"])
    hl("Function", c["function"])
    hl("Statement", c["keyword"])
    link("Conditional", "Statement")
    link("Repeat", "Statement")
    link("Label", "Statement")
    link("Keyword", "Statement")
    link("Exception", "Statement")
    hl("Operator", c["operator"])
    hl("PreProc", c["preproc"])
    link("Include", "PreProc")
    link("Define", "PreProc")
    link("Macro", "PreProc")
    link("PreCondit", "PreProc")
    hl("Type", c["type"])
    link("StorageClass", "Type")
    link("Structure", "Type")
    link("Typedef", "Type")
    hl("Special", c["special"])
    link("SpecialChar", "Special")
    hl("Tag", c["tag"])
    hl("Delimiter", c["punctuation"])
    hl("SpecialComment", c["comment"], bold=True)
    hl("Debug", c["red"])
    hl("Underlined", c["blue"], underline=True)
    hl("Error", c["red"])
    hl("Todo", c["bg"], c["yellow"], bold=True)
    hl("Added", c["green"])
    hl("Changed", c["blue"])
    hl("Removed", c["red"])

    # Tree-sitter captures that differ from their default links
    hl("@variable", c["fg"])
    hl("@variable.builtin", c["builtin"], italic=True)
    hl("@variable.parameter", c["white"], italic=True)
    hl("@variable.member", c["property"])
    link("@property", "@variable.member")
    hl("@constant.builtin", c["number"])
    hl("@function.builtin", c["function"], italic=True)
    link("@constructor", "Type")
    hl("@module", c["white"])
    hl("@keyword.function", c["keyword"], italic=True)
    hl("@keyword.return", c["keyword"], italic=True)
    hl("@punctuation.bracket", c["punctuation"])
    hl("@punctuation.delimiter", c["punctuation"])
    hl("@string.escape", c["brcyan"])
    hl("@string.regexp", c["brcyan"])
    hl("@tag", c["tag"])
    hl("@tag.attribute", c["property"], italic=True)
    hl("@tag.delimiter", c["comment"])
    hl("@markup.heading", c["primary"], bold=True)
    hl("@markup.strong", bold=True)
    hl("@markup.italic", italic=True)
    hl("@markup.strikethrough", strikethrough=True)
    hl("@markup.link", c["blue"], underline=True)
    hl("@markup.link.label", c["brblue"])
    hl("@markup.raw", c["brgreen"])
    hl("@markup.list", c["magenta"])
    hl("@markup.quote", c["comment"], italic=True)
    link("@diff.plus", "Added")
    link("@diff.minus", "Removed")
    link("@diff.delta", "Changed")
    link("@lsp.type.parameter", "@variable.parameter")
    link("@lsp.type.property", "@property")
    link("@lsp.type.namespace", "@module")

    # Diagnostics
    for kind, color in (("Error", "red"), ("Warn", "yellow"), ("Info", "blue"),
                        ("Hint", "cyan"), ("Ok", "green")):
        hl(f"Diagnostic{kind}", c[color])
        hl(f"DiagnosticUnderline{kind}", sp=c[color], undercurl=True)
        hl(f"DiagnosticVirtualText{kind}", c[color], c["cursorLine"])
        link(f"DiagnosticSign{kind}", f"Diagnostic{kind}")
        link(f"DiagnosticFloating{kind}", f"Diagnostic{kind}")
    hl("DiagnosticUnnecessary", c["comment"])
    hl("DiagnosticDeprecated", sp=c["comment"], strikethrough=True)
    hl("LspReferenceText", bg=c["illuminate"])
    link("LspReferenceRead", "LspReferenceText")
    link("LspReferenceWrite", "LspReferenceText")
    hl("LspInlayHint", c["lineNr"], italic=True)
    hl("LspSignatureActiveParameter", c["bryellow"], bold=True)

    # Diff
    hl("DiffAdd", bg=c["diffAdd"])
    hl("DiffDelete", c["red"], c["diffDelete"])
    hl("DiffChange", bg=c["diffChange"])
    hl("DiffText", bg=c["diffText"], bold=True)

    # Plugins used in the Akyuu Neovim setup
    hl("GitSignsAdd", c["green"])
    hl("GitSignsChange", c["blue"])
    hl("GitSignsDelete", c["red"])
    for name in ("IlluminatedWordText", "IlluminatedWordRead", "IlluminatedWordWrite"):
        hl(name, bg=c["illuminate"])
    hl("IblIndent", c["nonText"], nocombine=True)
    hl("IblScope", c["border"], nocombine=True)
    hl("TelescopeBorder", c["border"], c["float"])
    hl("TelescopeNormal", c["fg"], c["float"])
    hl("TelescopeTitle", c["primary"], bold=True)
    hl("TelescopeSelection", c["fg"], c["popupSelect"], bold=True)
    hl("TelescopeMatching", c["bryellow"], bold=True)
    hl("TelescopePromptPrefix", c["primary"])
    hl("NvimTreeNormal", c["fg"], c["bg"])
    hl("NvimTreeFolderName", c["blue"])
    hl("NvimTreeOpenedFolderName", c["brblue"], bold=True)
    hl("NvimTreeFolderIcon", c["primary"])
    hl("NvimTreeRootFolder", c["magenta"], bold=True)
    hl("NvimTreeGitDirty", c["yellow"])
    hl("NvimTreeGitNew", c["green"])
    hl("NvimTreeGitDeleted", c["red"])
    hl("NvimTreeIndentMarker", c["nonText"])
    hl("NvimTreeWinSeparator", c["border"], c["bg"])
    hl("NvimTreeWindowPicker", c["bg"], c["primary"], bold=True)
    hl("WhichKey", c["magenta"])
    hl("WhichKeyGroup", c["blue"])
    hl("WhichKeyDesc", c["fg"])
    hl("WhichKeySeparator", c["comment"])
    hl("WhichKeyNormal", bg=c["float"])
    hl("CmpItemAbbrMatch", c["bryellow"], bold=True)
    hl("CmpItemAbbrMatchFuzzy", c["yellow"])
    hl("CmpItemAbbrDeprecated", c["comment"], strikethrough=True)
    hl("CmpItemKind", c["magenta"])
    hl("CmpItemMenu", c["comment"])
    # barbar: current, visible and inactive buffers
    for state, fg, bg in (("Current", c["fg"], c["popupSelect"]),
                          ("Visible", c["white"], c["float"]),
                          ("Inactive", c["comment"], c["float"])):
        hl(f"Buffer{state}", fg, bg)
        hl(f"Buffer{state}Sign", c["border"], bg)
        hl(f"Buffer{state}Mod", c["yellow"], bg)
        hl(f"Buffer{state}Index", c["comment"], bg)
        hl(f"Buffer{state}Target", c["red"], bg, bold=True)
        hl(f"Buffer{state}Icon", fg, bg)
    hl("BufferTabpageFill", bg=c["bg"])
    hl("LazyNormal", c["fg"], c["float"])
    hl("MasonNormal", c["fg"], c["float"])
    hl("TroubleNormal", c["fg"], c["bg"])
    hl("ToggleTermBorder", c["border"])
    hl("RenderMarkdownCode", bg=c["float"])
    hl("RenderMarkdownCodeInline", c["brgreen"], c["float"])
    for level, color in enumerate(("primary", "blue", "green", "yellow", "cyan", "magenta"), 1):
        hl(f"RenderMarkdownH{level}", c[color], bold=True)
        hl(f"RenderMarkdownH{level}Bg", bg=c["cursorLine"])
    return g


def lua_value(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    return json.dumps(value)


def nvim_colorscheme(palette):
    c = colors(palette)
    lines = [
        "-- Akyuu for Neovim. Generated by tools/export-editors-terminals.py;",
        "-- edit the palette and rebuild instead of editing this file.",
        "-- Set vim.g.akyuu_transparent = true before loading to keep the terminal background.",
        'vim.cmd("highlight clear")',
        'if vim.g.syntax_on then vim.cmd("syntax reset") end',
        'vim.o.background = "dark"',
        'vim.g.colors_name = "akyuu"',
        "",
        "local groups = {",
    ]
    for name, spec in highlight_groups(c).items():
        body = ", ".join(f"{k} = {lua_value(v)}" for k, v in spec.items())
        lines.append(f'  [{json.dumps(name)}] = {{ {body} }},')
    lines += [
        "}",
        "",
        "if vim.g.akyuu_transparent then",
        '  for _, name in ipairs({ "Normal", "NormalNC", "SignColumn", "FoldColumn", "NvimTreeNormal",',
        '                          "TroubleNormal", "WinBar", "WinBarNC", "TabLineFill", "BufferTabpageFill" }) do',
        "    if groups[name] then groups[name].bg = nil end",
        "  end",
        "end",
        "",
        "for name, spec in pairs(groups) do",
        "  vim.api.nvim_set_hl(0, name, spec)",
        "end",
        "",
    ]
    lines += [f"vim.g.terminal_color_{i} = {json.dumps(color)}" for i, color in enumerate(palette["ansi"])]
    return "\n".join(lines) + "\n"


def lualine_theme(palette):
    c = colors(palette)
    sections = {
        "normal": c["primary"], "insert": c["green"], "visual": c["magenta"],
        "replace": c["red"], "command": c["yellow"], "terminal": c["cyan"],
    }
    lines = ["-- Akyuu lualine theme. Generated by tools/export-editors-terminals.py.",
             "return {"]
    for mode, accent in sections.items():
        lines.append(f"  {mode} = {{")
        lines.append(f'    a = {{ fg = "{c["bg"]}", bg = "{accent}", gui = "bold" }},')
        lines.append(f'    b = {{ fg = "{accent}", bg = "{c["popupSelect"]}" }},')
        lines.append(f'    c = {{ fg = "{c["white"]}", bg = "{c["float"]}" }},')
        lines.append("  },")
    lines.append("  inactive = {")
    for section in "abc":
        lines.append(f'    {section} = {{ fg = "{c["comment"]}", bg = "{c["float"]}" }},')
    lines += ["  },", "}"]
    return "\n".join(lines) + "\n"


def claude_theme(palette):
    """Claude Code custom theme (~/.claude/themes/akyuu.json).

    dark-ansi already follows the terminal palette. Only mouse selection is
    overridden: dark-ansi paints it with ANSI blue and keeps the text colors,
    which leaves light text on a light background.
    """
    theme = {
        "name": "Akyuu",
        "base": "dark-ansi",
        "overrides": {"selectionBg": palette["terminal"]["softSelection"]},
    }
    return json.dumps(theme, indent=2) + "\n"
