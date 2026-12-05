---
title: Zed Editor Custom Keymaps
date: 2026-12-05
language: json
source: https://zed.dev/
---

```{.json file="keymap.json" label="Keymaps"}
[
	// App-wide
	{
		"context": "Workspace",
		"bindings": {
			"alt-f4": "zed::Quit",
			"ctrl-shift-p": "command_palette::Toggle",
			"ctrl-alt-p": "projects::OpenRecent",
			"ctrl-f": "buffer_search::Deploy",
			"ctrl-shift-f": "pane::DeploySearch",
			"ctrl-p": "file_finder::Toggle",
			"ctrl-o": "workspace::OpenFiles",
			"ctrl-shift-o": "workspace::Open",
			"alt-u": "tab_switcher::ToggleAll",
			"ctrl-w": ["pane::CloseActiveItem", { "close_pinned": false }],
			"ctrl-e": "workspace::ToggleZoom",
			"alt-`": "terminal_panel::Toggle",
			"f11": "zed::ToggleFullScreen",
			"ctrl-=": ["zed::IncreaseBufferFontSize", { "persist": false }],
			"ctrl-+": ["zed::IncreaseBufferFontSize", { "persist": false }],
			"ctrl--": ["zed::DecreaseBufferFontSize", { "persist": false }],
			"ctrl-0": ["zed::ResetBufferFontSize", { "persist": false }],
			"ctrl-s": "workspace::Save",
			"ctrl-shift-s": "workspace::SaveAs",
			"alt--": "pane::GoBack",
			"alt-=": "pane::GoForward",
			"alt-+": "pane::GoForward",
			"ctrl-shift-tab": "pane::ActivatePreviousItem",
			"ctrl-tab": "pane::ActivateNextItem",
			"ctrl-<": "pane::SplitLeft",
			"ctrl->": "pane::SplitRight",
			"ctrl-n": "workspace::NewFile",
			"ctrl-alt-n": ["workspace::NewFileSplit", "right"],
			"ctrl-shift-n": "workspace::NewWindow",
			"ctrl-shift-t": "pane::ReopenClosedItem",
			"ctrl-shift-q": "pane::JoinAll",
			"alt-h": "workspace::ActivatePaneLeft",
			"alt-l": "workspace::ActivatePaneRight",
			"alt-k": "workspace::ActivatePaneUp",
			"alt-j": "workspace::ActivatePaneDown",
			"ctrl-1": ["workspace::ActivatePane", 0],
			"ctrl-2": ["workspace::ActivatePane", 1],
			"ctrl-3": ["workspace::ActivatePane", 2],
			"ctrl-4": ["workspace::ActivatePane", 3],
			"ctrl-5": ["workspace::ActivatePane", 4],
			"ctrl-6": ["workspace::ActivatePane", 5],
			"ctrl-7": ["workspace::ActivatePane", 6],
			"ctrl-8": ["workspace::ActivatePane", 7],
			"ctrl-9": ["workspace::ActivatePane", 8],
			"alt-s enter": "pane::TogglePreviewTab",
		},
	},
	// Common
	{
		"context": "Editor",
		"bindings": {
			"ctrl-d": ["editor::SelectNext", { "replace_newest": false }],
			"ctrl-a": "editor::SelectAll",
			"ctrl-y": "editor::Redo",
			"ctrl-shift-z": "editor::Redo",
			"ctrl-k ctrl-k": "editor::CutToEndOfLine",
			"ctrl-k ctrl-backspace": [
				"action::Sequence",
				["editor::SelectToBeginningOfLine", "editor::Cut"],
			],
			"ctrl-shift-delete": "editor::DeleteToEndOfLine",
			"ctrl-shift-backspace": "editor::DeleteToBeginningOfLine",
			"ctrl-up": "editor::MoveToStartOfParagraph",
			"ctrl-down": "editor::MoveToEndOfParagraph",
			"ctrl-shift-up": "editor::SelectToStartOfParagraph",
			"ctrl-shift-down": "editor::SelectToEndOfParagraph",
			"alt-q": "editor::MovePageUp",
			"alt-shift-q": "editor::SelectPageUp",
			"alt-e": "editor::MovePageDown",
			"alt-shift-e": "editor::SelectPageDown",
			"alt-shift-d": "editor::SelectPageDown",
			"alt-left": "editor::MoveToPreviousSubwordStart",
			"alt-right": "editor::MoveToNextSubwordEnd",
			"alt-shift-left": "editor::SelectToPreviousSubwordStart",
			"alt-shift-right": "editor::SelectToNextSubwordEnd",
			"ctrl-left": "editor::MoveToPreviousWordStart",
			"ctrl-right": "editor::MoveToNextWordEnd",
			"ctrl-shift-left": "editor::SelectToPreviousWordStart",
			"ctrl-shift-right": "editor::SelectToNextWordEnd",
			"ctrl-alt-left": [
				"editor::MoveToBeginningOfLine",
				{ "stop_at_soft_wraps": true, "stop_at_indent": true },
			],
			"ctrl-alt-right": [
				"editor::MoveToEndOfLine",
				{ "stop_at_soft_wraps": true },
			],
			"ctrl-alt-shift-left": [
				"editor::SelectToBeginningOfLine",
				{ "stop_at_soft_wraps": true, "stop_at_indent": true },
			],
			"ctrl-alt-shift-right": [
				"editor::SelectToEndOfLine",
				{ "stop_at_soft_wraps": true },
			],
			"alt-p": "editor::MoveToBeginning",
			"alt-shift-p": "editor::SelectToBeginning",
			"alt-n": "editor::MoveToEnd",
			"alt-shift-n": "editor::SelectToEnd",
			"ctrl-shift-m": "editor::MoveToEnclosingBracket",
			"shift-delete": "editor::Delete",
			"alt-backspace": "editor::DeleteToPreviousSubwordStart",
			"alt-delete": "editor::DeleteToNextSubwordEnd",
			"ctrl-backspace": [
				"editor::DeleteToPreviousWordStart",
				{ "ignore_newlines": false, "ignore_brackets": false },
			],
			"ctrl-delete": [
				"editor::DeleteToNextWordEnd",
				{ "ignore_newlines": false, "ignore_brackets": false },
			],
		},
	},
	// Editors
	{
		"context": "Editor && mode == full",
		"bindings": {
			"ctrl-d": ["editor::SelectNext", { "replace_newest": false }],
			"ctrl-u": "editor::UndoSelection",
			"ctrl-k ctrl-d": ["editor::SelectNext", { "replace_newest": true }],
			"ctrl-shift-a": "editor::SelectAllMatches",
			"ctrl-shift-d": "editor::DuplicateLineDown",
			"alt-up": "editor::MoveLineUp",
			"alt-down": "editor::MoveLineDown",
			"ctrl-j": "editor::JoinLines",
			"ctrl-t": "editor::ToggleCase",
			"ctrl-]": "editor::Indent",
			"ctrl-[": "editor::Outdent",
			"ctrl-i": "editor::AutoIndent",
			"ctrl-/": ["editor::ToggleComments", { "advance_downwards": false }],
			"ctrl-?": "editor::ToggleBlockComments",
			"ctrl-l": "editor::SelectLine",
			"pageup": "editor::LineUp",
			"pagedown": "editor::LineDown",
			"shift-pageup": "editor::HalfPageUp",
			"shift-pagedown": "editor::HalfPageDown",
			"alt-[": "editor::LineUp",
			"alt-]": "editor::LineDown",
			"alt-{": "editor::HalfPageUp",
			"alt-}": "editor::HalfPageDown",
			"ctrl-shift-l": "editor::SplitSelectionIntoLines",
			"alt-c": "editor::ScrollCursorCenter",
			"ctrl-enter": "editor::NewlineBelow",
			"ctrl-shift-enter": "editor::NewlineAbove",
			"ctrl-alt-up": ["editor::AddSelectionAbove", { "skip_soft_wrap": true }],
			"ctrl-alt-down": [
				"editor::AddSelectionBelow",
				{ "skip_soft_wrap": true },
			],
			"alt-a": "editor::AlignSelections",
			"alt-z": "editor::ToggleSoftWrap",
			"alt-shift-l": "editor::ToggleLineNumbers",
			"ctrl-g": "go_to_line::Toggle",
			"alt-m": "pane::RevealInProjectPanel",
			"alt-b": [
				"editor::GoToDiagnostic",
				{ "severity": { "min": "error", "max": "error" } },
			],
			"alt-g": [
				"editor::GoToPreviousDiagnostic",
				{ "severity": { "min": "error", "max": "error" } },
			],

			// LSP
			"ctrl-k ctrl-f": "editor::GoToDefinitionSplit",
			"ctrl-k ctrl-j": "editor::GoToImplementationSplit",
			"alt-f": "editor::Format",
			"alt-shift-f": "editor::FormatSelections",
			"alt-r": "editor::Rename",
			"alt-d": "diagnostics::Deploy",
			"ctrl->": "pane::SplitRight",
		},
	},
	{
		"context": "Editor && edit_prediction",
		"bindings": {
			"alt-h": "workspace::ActivatePaneLeft",
			"alt-l": "workspace::ActivatePaneRight",
			"alt-k": "workspace::ActivatePaneUp",
			"alt-j": "workspace::ActivatePaneDown",
		},
	},
	{
		"context": "Pane",
		"bindings": {
			"ctrl-shift-f": "pane::DeploySearch",
		},
	},
	// Search dialog
	{
		"context": "BufferSearchBar > Editor",
		"bindings": {
			"alt-c": "search::ToggleCaseSensitive",
			"alt-w": "search::ToggleWholeWord",
			"alt-r": "search::ToggleRegex",
			"shift-enter": "search::SelectPreviousMatch",
			"ctrl-f": "search::FocusSearch",
		},
	},
	{
		"context": "ProjectSearchBar > Editor",
		"bindings": {
			"alt-c": "search::ToggleCaseSensitive",
			"alt-w": "search::ToggleWholeWord",
			"alt-r": "search::ToggleRegex",
			"ctrl-enter": "editor::OpenExcerptsSplit",
		},
	},
	// Project search results
	{
		"context": "ProjectSearchView > Editor && mode == full",
		"bindings": {
			"ctrl-enter": "editor::OpenExcerptsSplit",
		},
	},
	// Open file dialog
	{
		"context": "FileFinder || (FileFinder > Picker > Editor)",
		"bindings": {
			"ctrl-enter": "pane::SplitRight",
			"ctrl-p": "file_finder::Toggle",
		},
	},
]
```
