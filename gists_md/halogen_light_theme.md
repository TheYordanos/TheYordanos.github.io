---
title: Halogen Light Theme (Focus & Zed)
date: 2026-12-06
language: yaml, json
---

## [Focus Editor](https://focus-editor.dev/)

```{.yaml file="halogen-light.focus-theme" label="Halogen Light"}
[28]  # Version number. Do not delete.

[colors]
background0:                            F6F6F6FF
background1:                            F6F6F6FF
background2:                            D2D2D2FF
background3:                            F6F6F6FB
background4:                            F6F6F6FB
selection_active:                       2A334226
selection_inactive:                     2A334226
selection_highlight:                    2A334214
search_result_active:                   E8C94FFF
search_result_inactive:                 2A334214
scrollbar:                              2A334230
scrollbar_hover:                        2A334260
scrollbar_background:                   F6F6F6FF
cursor:                                 2A3342FF
cursor_inactive:                        2A3342FF
paste_animation:                        B8DCE0FF
splitter:                               F6F6F6FF
splitter_hover:                         3D649430
letter_highlight:                       2A3342FF
list_cursor_lite:                       2A334226
list_cursor:                            2A334214
shadow_dark:                            2A334208
shadow_transparent:                     2A334200
text_input_label:                       A8B0BCFF

ui_default:                             2A3342FF
ui_dim:                                 5F6B7AFF
ui_neutral:                             A6A6A6FF
ui_warning:                             B87A10FF
ui_warning_dim:                         D8B88AFF
ui_error:                               E6A0A0FF
ui_error_bright:                        D11A1AFF
ui_success:                             F6F6F650

region_scope_export:                    F6F6F6FF
region_scope_file:                      F6F6F6FF
region_scope_module:                    F6F6F6FF
region_header:                          B8E0B8FF
region_success:                         B8E0B8FF
region_warning:                         B8E0B8FF
region_error:                           B8E0B8FF
region_heredoc:                         EBEBEBFF

build_panel_background:                 ECECECFF
build_panel_scrollbar:                  17878A19
build_panel_scrollbar_hover:            17878A4C
build_panel_scrollbar_background:       D8E4E84C
build_panel_title_bar:                  D2D2D2FF

code_default:                           2A3342FF
code_comment:                           8A96A5FF
code_type:                              3D6494FF
code_function:                          3D6494FF
code_punctuation:                       2A3342FF
code_operation:                         000000FF
code_string_literal:                    8A6F1CFF
code_value:                             1F7A5AFF
code_highlight:                         A65F2FFF
code_error:                             D11A1AFF
code_keyword:                           1F7A5AFF
code_warning:                           8A6F1CFF
code_invalid:                           D11A1AFF
code_multiline_string:                  8A6F1CFF
code_raw_string:                        8A6F1CFF
code_char_literal:                      8A6F1CFF
code_identifier:                        2A3342FF
code_note:                              A8682EFF
code_number:                            A24D7EFF
code_multiline_comment:                 5F6B7AFF
code_modifier:                          C0463CFF
code_attribute:                         C0463CFF
code_enum_variant:                      2A3342FF
code_macro:                             A8682EFF
code_builtin_variable:                  A24D7EFF
code_builtin_function:                  A8682EFF
code_builtin_exception:                 A8682EFF
code_directive:                         C0463CFF
code_directive_modifier:                C0463CFF
code_header1:                           C0463CFF
code_header2:                           A8682EFF
code_header3:                           A8682EFF
code_header4:                           A8682EFF
code_header5:                           A8682EFF
code_header6:                           A8682EFF

# Added after migration to version [8]
ruler:                                  2A3342FF
bracket_highlight:                      2A334214
indent_guide:                           2A334214

# Added after migration to version [25]
active_pane_border:                     2A3342FF
inactive_pane_dim_overlay:              E0E0E0FF
code_comment_highlight1:                A8682EFF
code_comment_highlight2:                D11A1AFF
code_comment_highlight3:                1F7A5AFF
code_comment_highlight4:                1F7A5AFF
cursor_line_highlight:                  EBEBEBFB
color_preview_title_bar:                F6F6F6FB
code_addition:                          1F8A3AFF
code_deletion:                          C93030FF
region_addition:                        33B3334C
region_deletion:                        E64D4D4C
```

## [Zed Editor](https://zed.dev/)

```{.json file="halogen-light.json" label="Halogen Light"}
{
	"$schema": "https://zed.dev/schema/themes/v0.2.0.json",
	"name": "Halogen Light",
	"author": "Light variant of the Halogen theme (converted from the Focus editor theme)",
	"themes": [
		{
			"name": "Halogen Light",
			"appearance": "light",
			"style": {
				"background": "#f6f6f6ff",
				"surface.background": "#ecececff",
				"elevated_surface.background": "#ecececff",
				"border": "#d2d2d2ff",
				"border.variant": "#d2d2d2ff",
				"border.focused": "#5f6b7aff",
				"border.selected": "#5f6b7aff",
				"element.background": "#ecececff",
				"element.hover": "#2a334214",
				"element.active": "#2a334226",
				"element.selected": "#2a334226",
				"ghost_element.hover": "#2a334214",
				"ghost_element.active": "#2a334226",
				"ghost_element.selected": "#2a334226",
				"text": "#2a3342ff",
				"text.muted": "#5f6b7aff",
				"text.placeholder": "#a6a6a6ff",
				"text.disabled": "#a6a6a6ff",
				"text.accent": "#3d6494ff",
				"icon": "#2a3342ff",
				"icon.muted": "#5f6b7aff",
				"icon.accent": "#3d6494ff",
				"title_bar.background": "#f6f6f6ff",
				"status_bar.background": "#f6f6f6ff",
				"toolbar.background": "#f6f6f6ff",
				"tab_bar.background": "#ecececff",
				"tab.inactive_background": "#ecececff",
				"tab.active_background": "#f6f6f6ff",
				"panel.background": "#f6f6f6ff",
				"pane.focused_border": "#2a3342ff",
				"search.match_background": "#e8c94f80",
				"scrollbar.thumb.background": "#2a334230",
				"scrollbar.thumb.hover_background": "#2a334250",
				"scrollbar.track.background": "#f6f6f6ff",
				"editor.background": "#f6f6f6ff",
				"editor.foreground": "#2a3342ff",
				"editor.gutter.background": "#f6f6f6ff",
				"editor.subheader.background": "#ecececff",
				"editor.active_line.background": "#ebebebff",
				"editor.line_number": "#a6a6a6ff",
				"editor.active_line_number": "#2a3342ff",
				"editor.invisible": "#c4c4c4ff",
				"editor.wrap_guide": "#d2d2d2ff",
				"editor.active_wrap_guide": "#b8b8b8ff",
				"editor.indent_guide": "#2a334214",
				"editor.indent_guide_active": "#2a334240",
				"editor.document_highlight.read_background": "#2a334214",
				"editor.document_highlight.write_background": "#2a334220",
				"link_text.hover": "#3d6494ff",
				"created": "#1f8a3aff",
				"created.background": "#33b33326",
				"deleted": "#c93030ff",
				"deleted.background": "#e64d4d26",
				"modified": "#b87a10ff",
				"modified.background": "#f8ad3433",
				"conflict": "#a65f2fff",
				"ignored": "#a6a6a6ff",
				"hidden": "#a6a6a6ff",
				"error": "#d11a1aff",
				"error.background": "#ff00001a",
				"error.border": "#e6a0a0ff",
				"warning": "#8a6f1cff",
				"warning.background": "#e4d97d40",
				"warning.border": "#d8b88aff",
				"info": "#3d6494ff",
				"info.background": "#6e8eb826",
				"hint": "#5f6b7aff",
				"hint.background": "#ecececff",
				"predictive": "#8a96a5ff",
				"terminal.background": "#f6f6f6ff",
				"terminal.foreground": "#2a3342ff",
				"terminal.ansi.black": "#2a3342ff",
				"terminal.ansi.bright_black": "#5f6b7aff",
				"terminal.ansi.red": "#c0463cff",
				"terminal.ansi.bright_red": "#d65a50ff",
				"terminal.ansi.green": "#1f7a5aff",
				"terminal.ansi.bright_green": "#2a9470ff",
				"terminal.ansi.yellow": "#8a6f1cff",
				"terminal.ansi.bright_yellow": "#a88a2aff",
				"terminal.ansi.blue": "#3d6494ff",
				"terminal.ansi.bright_blue": "#5580b0ff",
				"terminal.ansi.magenta": "#a24d7eff",
				"terminal.ansi.bright_magenta": "#b8659aff",
				"terminal.ansi.cyan": "#17878aff",
				"terminal.ansi.bright_cyan": "#22a0a3ff",
				"terminal.ansi.white": "#b4bac4ff",
				"terminal.ansi.bright_white": "#ffffffff",
				"players": [
					{
						"cursor": "#2a3342ff",
						"background": "#2a3342",
						"selection": "#2a334226"
					},
					{
						"cursor": "#1f7a5aff",
						"background": "#1f7a5a",
						"selection": "#1f7a5a26"
					},
					{
						"cursor": "#a24d7eff",
						"background": "#a24d7e",
						"selection": "#a24d7e26"
					},
					{
						"cursor": "#a8682eff",
						"background": "#a8682e",
						"selection": "#a8682e26"
					},
					{
						"cursor": "#3d6494ff",
						"background": "#3d6494",
						"selection": "#3d649426"
					},
					{
						"cursor": "#8a6f1cff",
						"background": "#8a6f1c",
						"selection": "#8a6f1c26"
					}
				],
				"syntax": {
					"comment": {
						"color": "#8a96a5ff"
					},
					"comment.doc": {
						"color": "#5f6b7aff"
					},
					"type": {
						"color": "#3d6494ff"
					},
					"function": {
						"color": "#3d6494ff"
					},
					"constructor": {
						"color": "#3d6494ff"
					},
					"tag": {
						"color": "#3d6494ff"
					},
					"keyword": {
						"color": "#1f7a5aff"
					},
					"constant": {
						"color": "#1f7a5aff"
					},
					"boolean": {
						"color": "#1f7a5aff"
					},
					"string": {
						"color": "#8a6f1cff"
					},
					"text.literal": {
						"color": "#8a6f1cff"
					},
					"string.escape": {
						"color": "#a65f2fff"
					},
					"string.regex": {
						"color": "#a65f2fff"
					},
					"string.special": {
						"color": "#a65f2fff"
					},
					"string.special.symbol": {
						"color": "#a65f2fff"
					},
					"number": {
						"color": "#a24d7eff"
					},
					"variable.special": {
						"color": "#a24d7eff"
					},
					"attribute": {
						"color": "#c0463cff"
					},
					"preproc": {
						"color": "#c0463cff"
					},
					"label": {
						"color": "#a8682eff"
					},
					"function.builtin": {
						"color": "#a8682eff"
					},
					"function.macro": {
						"color": "#a8682eff"
					},
					"title": {
						"color": "#a8682eff"
					},
					"variable": {
						"color": "#2a3342ff"
					},
					"property": {
						"color": "#2a3342ff"
					},
					"punctuation": {
						"color": "#2a3342ff"
					},
					"punctuation.bracket": {
						"color": "#2a3342ff"
					},
					"punctuation.delimiter": {
						"color": "#2a3342ff"
					},
					"embedded": {
						"color": "#2a3342ff"
					},
					"primary": {
						"color": "#2a3342ff"
					},
					"variant": {
						"color": "#2a3342ff"
					},
					"enum": {
						"color": "#2a3342ff"
					},
					"operator": {
						"color": "#000000ff"
					},
					"link_text": {
						"color": "#3d6494ff"
					},
					"link_uri": {
						"color": "#8a6f1cff"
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
