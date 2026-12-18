---
title: Halogen Theme (Focus, Zed, Sublime Text & Helix)
date: 2026-12-05
language: toml, yaml, json
---

![Halogen](../res/gists/halogen/screenshot.webp)

## [Focus Editor](https://focus-editor.dev/)

```{.yaml file="halogen.focus-theme" label="Halogen"}
[28]  # Version number. Do not delete.

[colors]
background0:                            181818FF
background1:                            181818FF
background2:                            383838FF
background3:                            181818FB
background4:                            181818FB
selection_active:                       BFC9DB38
selection_inactive:                     BFC9DB38
selection_highlight:                    FCEDFC26
search_result_active:                   8E772EFF
search_result_inactive:                 FCEDFC26
scrollbar:                              28282850
scrollbar_hover:                        282828FF
scrollbar_background:                   181818FF
cursor:                                 BFC9DBFF
cursor_inactive:                        BFC9DBFF
paste_animation:                        1C4449FF
splitter:                               181818FF
splitter_hover:                         8296c130
letter_highlight:                       BFC9DBFF
list_cursor_lite:                       BFC9DB38
list_cursor:                            FCEDFC26
shadow_dark:                            8296c103
shadow_transparent:                     0E161C00
text_input_label:                       3B4450FF

ui_default:                             BFC9DBFF
ui_dim:                                 87919DFF
ui_neutral:                             4C4C4CFF
ui_warning:                             F8AD34FF
ui_warning_dim:                         986032FF
ui_error:                               772222FF
ui_error_bright:                        FF0000FF
ui_success:                             18181850

region_scope_export:                    181818FF
region_scope_file:                      181818FF
region_scope_module:                    181818FF
region_header:                          227722FF
region_success:                         227722FF
region_warning:                         227722FF
region_error:                           227722FF
region_heredoc:                         101010FF

build_panel_background:                 202020FF
build_panel_scrollbar:                  33CCCC19
build_panel_scrollbar_hover:            33CCCC4C
build_panel_scrollbar_background:       10191F4C
build_panel_title_bar:                  383838FF

code_default:                           BFC9DBFF
code_comment:                           536371FF
code_type:                              6e8eb8FF
code_function:                          6e8eb8FF
code_punctuation:                       BFC9DBFF
code_operation:                         FFFFFFFF
code_string_literal:                    D4BC7DFF
code_value:                             3aa982FF
code_highlight:                         D89B75FF
code_error:                             FF0000FF
code_keyword:                           3AA982FF
code_warning:                           E4D97DFF
code_invalid:                           FF0000FF
code_multiline_string:                  D4BC7DFF
code_raw_string:                        D4BC7DFF
code_char_literal:                      D4BC7DFF
code_identifier:                        BFC9DBFF
code_note:                              E0AD82FF
code_number:                            D699B5FF
code_multiline_comment:                 87919DFF
code_modifier:                          E67D74FF
code_attribute:                         E67D74FF
code_enum_variant:                      BFC9DBFF
code_macro:                             E0AD82FF
code_builtin_variable:                  D699B5FF
code_builtin_function:                  E0AD82FF
code_builtin_exception:                 E0AD82FF
code_directive:                         E67D74FF
code_directive_modifier:                E67D74FF
code_header1:                           E67D74FF
code_header2:                           E0AD82FF
code_header3:                           E0AD82FF
code_header4:                           E0AD82FF
code_header5:                           E0AD82FF
code_header6:                           E0AD82FF

# Added after migration to version [8]
ruler:                                  BFC9DBFF
bracket_highlight:                      FCEDFC26
indent_guide:                           FCEDFC26

# Added after migration to version [25]
active_pane_border:                     BFC9DBFF
inactive_pane_dim_overlay:              050505FF
code_comment_highlight1:                E0AD82FF
code_comment_highlight2:                FF0000FF
code_comment_highlight3:                3AA982FF
code_comment_highlight4:                3aa982FF
cursor_line_highlight:                  181818FB
color_preview_title_bar:                181818FB
code_addition:                          33B333FF
code_deletion:                          E64D4DFF
region_addition:                        2260224C
region_deletion:                        7722224C
```

## [Zed Editor](https://zed.dev/)

```{.json file="halogen.json" label="Halogen"}
{
	"$schema": "https://zed.dev/schema/themes/v0.2.0.json",
	"name": "Halogen",
	"author": "Converted from the Focus editor theme",
	"themes": [
		{
			"name": "Halogen",
			"appearance": "dark",
			"style": {
				"background": "#181818ff",
				"surface.background": "#202020ff",
				"elevated_surface.background": "#202020ff",
				"border": "#383838ff",
				"border.variant": "#383838ff",
				"border.focused": "#87919dff",
				"border.selected": "#87919dff",
				"element.background": "#202020ff",
				"element.hover": "#fcedfc26",
				"element.active": "#bfc9db38",
				"element.selected": "#bfc9db38",
				"ghost_element.hover": "#fcedfc26",
				"ghost_element.active": "#bfc9db38",
				"ghost_element.selected": "#bfc9db38",
				"text": "#bfc9dbff",
				"text.muted": "#87919dff",
				"text.placeholder": "#4c4c4cff",
				"text.disabled": "#4c4c4cff",
				"text.accent": "#6e8eb8ff",
				"icon": "#bfc9dbff",
				"icon.muted": "#87919dff",
				"icon.accent": "#6e8eb8ff",
				"title_bar.background": "#181818ff",
				"status_bar.background": "#181818ff",
				"toolbar.background": "#181818ff",
				"tab_bar.background": "#202020ff",
				"tab.inactive_background": "#202020ff",
				"tab.active_background": "#181818ff",
				"panel.background": "#181818ff",
				"pane.focused_border": "#bfc9dbff",
				"search.match_background": "#8e772e99",
				"scrollbar.thumb.background": "#bfc9db30",
				"scrollbar.thumb.hover_background": "#bfc9db50",
				"scrollbar.track.background": "#181818ff",
				"editor.background": "#181818ff",
				"editor.foreground": "#bfc9dbff",
				"editor.gutter.background": "#181818ff",
				"editor.subheader.background": "#202020ff",
				"editor.active_line.background": "#101010ff",
				"editor.line_number": "#4c4c4cff",
				"editor.active_line_number": "#bfc9dbff",
				"editor.invisible": "#4c4c4cff",
				"editor.wrap_guide": "#383838ff",
				"editor.active_wrap_guide": "#4c4c4cff",
				"editor.indent_guide": "#fcedfc26",
				"editor.indent_guide_active": "#4c4c4cff",
				"editor.document_highlight.read_background": "#fcedfc26",
				"editor.document_highlight.write_background": "#fcedfc26",
				"link_text.hover": "#6e8eb8ff",
				"created": "#33b333ff",
				"created.background": "#2260224c",
				"deleted": "#e64d4dff",
				"deleted.background": "#7722224c",
				"modified": "#f8ad34ff",
				"modified.background": "#f8ad3426",
				"conflict": "#d89b75ff",
				"ignored": "#4c4c4cff",
				"hidden": "#4c4c4cff",
				"error": "#ff0000ff",
				"error.background": "#ff00001a",
				"error.border": "#772222ff",
				"warning": "#e4d97dff",
				"warning.background": "#e4d97d1a",
				"warning.border": "#986032ff",
				"info": "#6e8eb8ff",
				"info.background": "#6e8eb81a",
				"hint": "#87919dff",
				"hint.background": "#202020ff",
				"predictive": "#536371ff",
				"terminal.background": "#181818ff",
				"terminal.foreground": "#bfc9dbff",
				"terminal.ansi.black": "#383838ff",
				"terminal.ansi.bright_black": "#4c4c4cff",
				"terminal.ansi.red": "#e67d74ff",
				"terminal.ansi.bright_red": "#e67d74ff",
				"terminal.ansi.green": "#3aa982ff",
				"terminal.ansi.bright_green": "#3aa982ff",
				"terminal.ansi.yellow": "#d4bc7dff",
				"terminal.ansi.bright_yellow": "#d4bc7dff",
				"terminal.ansi.blue": "#6e8eb8ff",
				"terminal.ansi.bright_blue": "#6e8eb8ff",
				"terminal.ansi.magenta": "#d699b5ff",
				"terminal.ansi.bright_magenta": "#d699b5ff",
				"terminal.ansi.cyan": "#33cccc",
				"terminal.ansi.bright_cyan": "#33cccc",
				"terminal.ansi.white": "#bfc9dbff",
				"terminal.ansi.bright_white": "#ffffffff",
				"players": [
					{
						"cursor": "#bfc9dbff",
						"background": "#bfc9db",
						"selection": "#bfc9db38"
					},
					{
						"cursor": "#3aa982ff",
						"background": "#3aa982",
						"selection": "#3aa98238"
					},
					{
						"cursor": "#d699b5ff",
						"background": "#d699b5",
						"selection": "#d699b538"
					},
					{
						"cursor": "#e0ad82ff",
						"background": "#e0ad82",
						"selection": "#e0ad8238"
					},
					{
						"cursor": "#6e8eb8ff",
						"background": "#6e8eb8",
						"selection": "#6e8eb838"
					},
					{
						"cursor": "#d4bc7dff",
						"background": "#d4bc7d",
						"selection": "#d4bc7d38"
					}
				],
				"syntax": {
					"comment": {
						"color": "#536371ff"
					},
					"comment.doc": {
						"color": "#87919dff"
					},
					"type": {
						"color": "#6e8eb8ff"
					},
					"function": {
						"color": "#6e8eb8ff"
					},
					"constructor": {
						"color": "#6e8eb8ff"
					},
					"tag": {
						"color": "#6e8eb8ff"
					},
					"keyword": {
						"color": "#3aa982ff"
					},
					"constant": {
						"color": "#3aa982ff"
					},
					"boolean": {
						"color": "#3aa982ff"
					},
					"string": {
						"color": "#d4bc7dff"
					},
					"text.literal": {
						"color": "#d4bc7dff"
					},
					"string.escape": {
						"color": "#d89b75ff"
					},
					"string.regex": {
						"color": "#d89b75ff"
					},
					"string.special": {
						"color": "#d89b75ff"
					},
					"string.special.symbol": {
						"color": "#d89b75ff"
					},
					"number": {
						"color": "#d699b5ff"
					},
					"variable.special": {
						"color": "#d699b5ff"
					},
					"attribute": {
						"color": "#e67d74ff"
					},
					"preproc": {
						"color": "#e67d74ff"
					},
					"label": {
						"color": "#e0ad82ff"
					},
					"function.builtin": {
						"color": "#e0ad82ff"
					},
					"function.macro": {
						"color": "#e0ad82ff"
					},
					"title": {
						"color": "#e0ad82ff"
					},
					"variable": {
						"color": "#bfc9dbff"
					},
					"property": {
						"color": "#bfc9dbff"
					},
					"punctuation": {
						"color": "#bfc9dbff"
					},
					"punctuation.bracket": {
						"color": "#bfc9dbff"
					},
					"punctuation.delimiter": {
						"color": "#bfc9dbff"
					},
					"embedded": {
						"color": "#bfc9dbff"
					},
					"primary": {
						"color": "#bfc9dbff"
					},
					"variant": {
						"color": "#bfc9dbff"
					},
					"enum": {
						"color": "#bfc9dbff"
					},
					"operator": {
						"color": "#ffffffff"
					},
					"link_text": {
						"color": "#6e8eb8ff"
					},
					"link_uri": {
						"color": "#d4bc7dff"
					},
					"emphasis": {
						"font_style": "italic"
					},
					"emphasis.strong": {
						"font_weight": 700
					}
				}
			}
		}
	]
}
```

## [Sublime Text](https://www.sublimetext.com/)

```{.json file="Halogen.sublime-color-scheme" label="Halogen"}
{
	"name": "Halogen",
	"variables": {
		"bg0": "#181818FF",
		"bg1": "#181818FB",
		"sel": "#BFC9DB38",
		"sel_hl": "#FCEDFC26",
		"cursor": "#BFC9DBFF",

		"code_default": "#BFC9DBFF",
		"code_comment": "#536371FF",
		"code_type": "#6E8EB8FF",
		"code_function": "#6E8EB8FF",
		"code_punc": "#BFC9DBFF",
		"code_op": "#FFFFFFFF",
		"code_string": "#D4BC7DFF",
		"code_value": "#3AA982FF",
		"code_highlight": "#D89B75FF",
		"code_error": "#FF0000FF",
		"code_keyword": "#3AA982FF",
		"code_warning": "#E4D97DFF",
		"code_invalid": "#FF0000FF",
		"code_multiline_comment": "#87919DFF",
		"code_modifier": "#E67D74FF",
		"code_attribute": "#E67D74FF",
		"code_enum": "#BFC9DBFF",
		"code_macro": "#BFC9DBFF",
		"code_builtin_var": "#D699B5FF",
		"code_builtin_fn": "#6E8EB8FF",
		"code_directive": "#E67D74FF",
		"code_header": "#E67D74FF",
		"code_header2": "#E0AD82FF",

		"code_diff_add": "#3AA982FF",
		"code_diff_remove": "#E67D74FF",
		"code_diff_header": "#87919DFF"
	},

	"globals": {
		"background": "var(bg0)",
		"foreground": "var(code_default)",
		"caret": "var(cursor)",
		"selection": "var(sel)",
		// "selection_foreground": "var(code_default)",
		"selection_border": "var(sel)",
		"inactive_selection": "var(sel)",
		"inactive_selection_foreground": "var(code_default)",
		"find_highlight": "var(sel_hl)",
		"find_highlight_foreground": "var(code_default)",
		"gutter": "var(bg0)",
		"gutter_foreground": "var(code_comment)",
		"line_highlight": "var(bg1)",
		"brackets_options": "underline",
		"brackets_foreground": "var(sel_hl)",
		"bracket_contents_options": "underline",
		"bracket_contents_foreground": "var(sel_hl)",
		"tags_options": "underline",
		"tags_foreground": "var(code_default)",
		"guide": "var(sel_hl)",
		"active_guide": "var(code_default)",
		"stack_guide": "var(sel_hl)",
		"highlight": "var(sel_hl)",
		"misspelling": "var(code_error)",
		"shadow": "#00000055",
		"line_diff_added": "var(code_diff_add)",
		"line_diff_modified": "var(code_warning)",
		"line_diff_deleted": "var(code_diff_remove)",
		"minimap_border": "var(bg1)",
		"popup_css": "background-color: color(var(bg1));"
	},

	"rules": [
		// Comments
		{
			"scope": "comment",
			"foreground": "var(code_comment)"
		},
		{
			"scope": "comment.block",
			"foreground": "var(code_multiline_comment)"
		},
		{
			"scope": "punctuation.definition.comment",
			"foreground": "var(code_comment)"
		},

		// Strings
		{
			"scope": "string",
			"foreground": "var(code_string)"
		},
		{
			"scope": "string.quoted",
			"foreground": "var(code_string)"
		},
		{
			"scope": "string.raw",
			"foreground": "var(code_string)"
		},
		{
			"scope": "string.char",
			"foreground": "var(code_string)"
		},
		{
			"scope": "string.unquoted",
			"foreground": "var(code_string)"
		},
		{
			"scope": "string.interpolated, punctuation.section.interpolation",
			"foreground": "var(code_op)"
		},
		{
			"scope": "constant.character.escape, constant.character.escape.backslash",
			"foreground": "var(code_highlight)"
		},

		// Numbers
		{
			"scope": "constant.numeric",
			"foreground": "var(code_builtin_var)"
		},

		// Language constants (true/false/nil/null) and language variables (self/this/super)
		{
			"scope": "constant.language",
			"foreground": "var(code_value)"
		},
		{
			"scope": "variable.language",
			"foreground": "var(code_builtin_var)",
			"font_style": "italic"
		},

		// Keywords
		{
			"scope": "keyword, storage.type",
			"foreground": "var(code_keyword)"
		},
		{
			"scope": "keyword.control",
			"foreground": "var(code_keyword)"
		},
		{
			"scope": "keyword.operator.word",
			"foreground": "var(code_keyword)"
		},
		{
			"scope": "storage.modifier",
			"foreground": "var(code_modifier)"
		},
		{
			"scope": "storage.directive",
			"foreground": "var(code_directive)"
		},
		{
			"scope": "storage.header",
			"foreground": "var(code_header)"
		},
		{
			"scope": "storage.macro",
			"foreground": "var(code_macro)"
		},
		{
			"scope": "storage.type.function, keyword.declaration.function, meta.function keyword",
			"foreground": "var(code_keyword)"
		},

		// Functions / Methods
		{
			"scope": "entity.name.function",
			"foreground": "var(code_function)"
		},
		{
			"scope": "variable.function, meta.function-call entity.name.function",
			"foreground": "var(code_function)"
		},

		// Types / Classes
		{
			"scope": "entity.name.type, support.type",
			"foreground": "var(code_type)"
		},
		{
			"scope": "entity.name.class, entity.name.struct, entity.name.enum, entity.name.union, entity.name.trait, entity.name.interface",
			"foreground": "var(code_type)"
		},
		{
			"scope": "entity.other.inherited-class",
			"foreground": "var(code_type)",
			"font_style": "italic"
		},
		{
			"scope": "support.class, support.module",
			"foreground": "var(code_type)"
		},

		// Variables / Identifiers
		{
			"scope": "variable, identifier",
			"foreground": "var(code_default)"
		},
		{
			"scope": "variable.parameter",
			"foreground": "var(code_default)",
			"font_style": "italic"
		},
		{
			"scope": "variable.other.constant, variable.other.enummember",
			"foreground": "var(code_value)"
		},

		// Builtins
		{
			"scope": "support.function",
			"foreground": "var(code_builtin_fn)"
		},
		{
			"scope": "support.variable",
			"foreground": "var(code_builtin_var)"
		},
		{
			"scope": "support.constant",
			"foreground": "var(code_value)"
		},

		// Attributes
		{
			"scope": "entity.other.attribute-name",
			"foreground": "var(code_attribute)"
		},

		// Macros
		{
			"scope": "entity.name.function.preprocessor, meta.preprocessor",
			"foreground": "var(code_macro)"
		},

		// Directives
		{
			"scope": "keyword.control.directive",
			"foreground": "var(code_directive)"
		},

		// Punctuation
		{
			"scope": "punctuation",
			"foreground": "var(code_punc)"
		},
		{
			"scope": "punctuation.separator, punctuation.terminator, punctuation.accessor",
			"foreground": "var(code_punc)"
		},
		{
			"scope": "punctuation.section.block, punctuation.section.group, punctuation.section.parens, punctuation.section.brackets",
			"foreground": "var(code_punc)"
		},

		// Operators
		{
			"scope": "keyword.operator",
			"foreground": "var(code_op)"
		},

		// Invalid / Errors
		{
			"scope": "invalid",
			"foreground": "var(code_invalid)",
			"background": "#00000000"
		},
		{
			"scope": "invalid.illegal",
			"foreground": "var(code_error)"
		},
		{
			"scope": "invalid.deprecated",
			"foreground": "var(code_warning)",
			"font_style": "italic"
		},

		// Markdown / Markup
		{
			"scope": "markup.heading",
			"foreground": "var(code_header)"
		},
		{
			"scope": "markup.heading.2",
			"foreground": "var(code_header2)"
		},
		{
			"scope": "markup.bold",
			"foreground": "var(code_default)",
			"font_style": "bold"
		},
		{
			"scope": "markup.italic",
			"foreground": "var(code_default)",
			"font_style": "italic"
		},
		{
			"scope": "markup.underline.link",
			"foreground": "var(code_type)",
			"font_style": "underline"
		},
		{
			"scope": "markup.list, markup.list.unnumbered, markup.list.numbered",
			"foreground": "var(code_modifier)"
		},
		{
			"scope": "markup.quote",
			"foreground": "var(code_comment)",
			"font_style": "italic"
		},
		{
			"scope": "markup.raw, markup.raw.inline, markup.raw.block",
			"foreground": "var(code_string)"
		},
		{
			"scope": "meta.link",
			"foreground": "var(code_string)"
		},

		// Diff / Version control
		{
			"scope": "diff.inserted, markup.inserted",
			"foreground": "var(code_diff_add)"
		},
		{
			"scope": "diff.deleted, markup.deleted",
			"foreground": "var(code_diff_remove)"
		},
		{
			"scope": "diff.header, diff.range",
			"foreground": "var(code_diff_header)"
		},

		// Constants / Values
		{
			"scope": "constant",
			"foreground": "var(code_value)"
		},

		// Preprocessor keywords
		{
			"scope": "meta.preprocessor keyword",
			"foreground": "var(code_directive)"
		},

		// CSS properties/units (kept close to defaults, not overly colorful)
		{
			"scope": "meta.property-name.css, support.type.property-name.css",
			"foreground": "var(code_attribute)"
		},
		{
			"scope": "keyword.other.unit",
			"foreground": "var(code_value)"
		},

		// JSON keys
		{
			"scope": "meta.mapping.key string, string.quoted.double.json meta.mapping.key",
			"foreground": "var(code_type)"
		},

		// Html Tags
		{
			"scope": "entity.name.tag",
			"foreground": "var(code_keyword)"
		},
		{
			"scope": "punctuation.definition.tag",
			"foreground": "var(code_type)"
		},
		{
			"scope": "entity.other.attribute-name",
			"foreground": "var(code_type)",
			"font_style": "italic"
		},
		{
			"scope": "meta.tag",
			"foreground": "var(code_default)"
		}
	]
}
```

## [Helix Editor](https://helix-editor.com/)

```{.toml file="halogen.toml" label="Halogen"}
# Halogen for Helix, converted from the Focus editor theme

# Syntax highlighting
"attribute" = "red"
"type" = "blue"
"type.enum.variant" = "text"
"constructor" = "blue"
"constant" = "green"
"constant.builtin" = "green"
"constant.character" = "yellow"
"constant.character.escape" = "orange"
"constant.numeric" = "pink"
"string" = "yellow"
"string.regexp" = "orange"
"string.special" = "orange"
"comment" = "comment"
"comment.block" = "comment_light"
"comment.block.documentation" = "comment_light"
"comment.line.documentation" = "comment_light"
"variable" = "text"
"variable.parameter" = "text"
"variable.builtin" = "pink"
"variable.other.member" = "text"
"label" = "peach"
"punctuation" = "text"
"operator" = "white"
"keyword" = "green"
"keyword.operator" = "white"
"keyword.directive" = "red"
"keyword.storage.modifier" = "red"
"function" = "blue"
"function.builtin" = "peach"
"function.macro" = "peach"
"tag" = "blue"
"namespace" = "blue"
"special" = "orange"

"markup.heading" = "peach"
"markup.heading.1" = "red"
"markup.list" = "green"
"markup.bold" = { modifiers = ["bold"] }
"markup.italic" = { modifiers = ["italic"] }
"markup.link.url" = { fg = "yellow", modifiers = ["underlined"] }
"markup.link.text" = "blue"
"markup.raw" = { fg = "yellow", bg = "heredoc" }
"markup.quote" = "comment_light"

"diff.plus" = "added"
"diff.minus" = "removed"
"diff.delta" = "amber"

# User interface
"ui.background" = { fg = "text", bg = "background" }
"ui.linenr" = "neutral"
"ui.linenr.selected" = "text"
"ui.statusline" = { fg = "text", bg = "raised" }
"ui.statusline.inactive" = { fg = "dim", bg = "panel" }
"ui.statusline.normal" = { fg = "background", bg = "text", modifiers = ["bold"] }
"ui.statusline.insert" = { fg = "background", bg = "green", modifiers = ["bold"] }
"ui.statusline.select" = { fg = "background", bg = "pink", modifiers = ["bold"] }
"ui.popup" = { fg = "text", bg = "panel" }
"ui.info" = { fg = "text", bg = "panel" }
"ui.help" = { fg = "text", bg = "panel" }
"ui.window" = "raised"
"ui.bufferline" = { fg = "dim", bg = "panel" }
"ui.bufferline.active" = { fg = "text", bg = "raised" }
"ui.bufferline.background" = { bg = "background" }
"ui.text" = "text"
"ui.text.focus" = { fg = "white", bg = "highlight", modifiers = ["bold"] }
"ui.text.inactive" = "neutral"
"ui.text.directory" = "blue"
"ui.virtual" = "neutral"
"ui.virtual.ruler" = { bg = "raised" }
"ui.virtual.whitespace" = "muted"
"ui.virtual.indent-guide" = "highlight"
"ui.virtual.inlay-hint" = "comment"
"ui.virtual.jump-label" = { fg = "amber", modifiers = ["bold"] }
"ui.selection" = { bg = "selection" }
"ui.cursor" = { fg = "background", bg = "dim" }
"ui.cursor.primary" = { fg = "background", bg = "text" }
"ui.cursor.match" = { bg = "highlight", modifiers = ["bold"] }
"ui.cursorline.primary" = { bg = "heredoc" }
"ui.highlight" = { bg = "search" }
"ui.menu" = { fg = "text", bg = "panel" }
"ui.menu.selected" = { fg = "white", bg = "selection" }

"diagnostic.error" = { underline = { color = "error", style = "curl" } }
"diagnostic.warning" = { underline = { color = "warning", style = "curl" } }
"diagnostic.info" = { underline = { color = "blue", style = "dotted" } }
"diagnostic.hint" = { underline = { color = "dim", style = "dotted" } }
"diagnostic.unnecessary" = { modifiers = ["dim"] }
"error" = "error"
"warning" = "warning"
"info" = "blue"
"hint" = "dim"

[palette]
background = "#181818"
text = "#bfc9db"
white = "#ffffff"
dim = "#87919d"
neutral = "#4c4c4c"
comment = "#536371"
comment_light = "#87919d"
blue = "#6e8eb8"
green = "#3aa982"
yellow = "#d4bc7d"
pink = "#d699b5"
red = "#e67d74"
peach = "#e0ad82"
orange = "#d89b75"
error = "#ff0000"
warning = "#e4d97d"
amber = "#f8ad34"
panel = "#202020"
raised = "#383838"
heredoc = "#101010"
selection = "#3d3f43"
highlight = "#3a383a"
search = "#8e772e"
muted = "#3b4450"
added = "#33b333"
removed = "#e64d4d"
delta = "#986032"
```
