# PROOF Implementation Plan
## PROlog Organized Fundamentals Environment (Prolog IDE)

**Author:** Chuck Finch — Fragillidae Software  
**Reference Design:** LITHP (Lisp IDE) — see `../LITHP`  
**Stack:** Python 3.10+, PyQt6, ptyprocess, pyte  
**Target:** Linux-first, portable to macOS/Windows

---

## Architecture Overview

```
PROOF/
├── proof/
│   ├── main.py                  # Entry point
│   ├── app.py                   # MainWindow (QMainWindow)
│   ├── browser/
│   │   └── file_browser.py      # Left-panel file tree
│   ├── config/
│   │   ├── prolog_detector.py   # Detect swipl/gprolog/yap
│   │   ├── settings.py          # JSON settings (~/.config/proof/)
│   │   ├── settings_dialog.py   # Tabbed preferences dialog
│   │   └── themes.py            # Dark/Light theme dataclasses + QSS
│   ├── editor/
│   │   ├── code_editor.py       # QPlainTextEdit + line number gutter
│   │   ├── find_replace.py      # Find/Replace dialog
│   │   ├── highlighter.py       # Prolog syntax highlighter
│   │   └── tab_widget.py        # Multi-tab editor container
│   └── terminal/
│       ├── pty_process.py       # PTY process wrapper (QThread)
│       └── terminal_widget.py   # pyte-based terminal display widget
├── examples/                    # Sample .pl programs
├── images/                      # proof_icon.png
├── requirements.txt
├── run.sh / setup.sh
└── IMPLEMENTATION_PLAN.md
```

### Key Design Decisions vs LITHP / FORTE

| Aspect | LITHP | FORTE | PROOF |
|--------|-------|-------|-------|
| Runtime model | REPL (persistent interpreter) | Compile → Run | REPL (persistent interpreter) |
| Terminal default cmd | sbcl / mit-scheme | bash | swipl |
| "Consult file" | load/Ctrl+L (REPL concept) | N/A | consult('file.pl'). via REPL |
| "Query" | Ctrl+Enter | N/A | Ctrl+Enter (send selection) |
| Interpreter detector | lisp_detector | fortran_detector | prolog_detector |
| Paren matcher | Yes | No | No (Prolog uses `( )` but not nested like Lisp) |
| File extensions | .lisp .lsp .cl / .scm .ss | .f90 .f .for | .pl .pro .prolog |
| Tab width default | 2 | 3 | 4 (SWI-Prolog convention) |
| Settings dir | ~/.config/lithp | ~/.config/forte | ~/.config/proof |
| Build system | N/A | BuildManager | N/A (consult-based) |
| Comment style | `;` | `!` | `%` line + `/* */` block |

---

## Phase Checklist

| Phase | Title | Status |
|-------|-------|--------|
| 1 | Project Bootstrap | ☐ |
| 2 | Config Layer | ☐ |
| 3 | File Browser | ☐ |
| 4 | Editor Layer | ☐ |
| 5 | Terminal Widget | ☐ |
| 6 | REPL Integration | ☐ |
| 7 | Main Window | ☐ |
| 8 | Examples & Polish | ☐ |
| 9 | Packaging | ☐ |

Mark each phase ☑ when all tasks pass acceptance criteria.

---

## Phase 1 — Project Bootstrap

**Goal:** The project runs and shows a placeholder window.

### Tasks

- [ ] 1.1 Verify `proof/main.py` launches cleanly with `python3 -m proof.main`
- [ ] 1.2 Confirm `setup.sh` creates venv and installs `requirements.txt` without errors
- [ ] 1.3 Confirm `run.sh` activates venv and launches the app
- [ ] 1.4 Placeholder `MainWindow` appears (title "PROOF - Prolog Teaching Environment", 1024×768)
- [ ] 1.5 Create `images/` directory; add placeholder `proof_icon.png`

### Files

| File | Action |
|------|--------|
| `proof/main.py` | Create — copy LITHP/lithp/main.py; rename lithp→proof |
| `proof/app.py` | Create — stub placeholder window |
| `proof/__init__.py` | Create — `__version__ = "0.1.0"` |
| `setup.sh` | Create — copy LITHP/setup.sh; rename lithp→proof, sbcl→swipl |
| `run.sh` | Create — copy LITHP/run.sh; rename lithp→proof |
| `requirements.txt` | Create — PyQt6, ptyprocess, pyte, pyinstaller |
| `images/proof_icon.png` | Create (64×64 PNG placeholder) |

### Acceptance Criteria

- `./run.sh` shows a window titled "PROOF - Prolog Teaching Environment"
- No import errors in the terminal

---

## Phase 2 — Config Layer

**Goal:** Settings, themes, and interpreter detection all work correctly.

### Tasks

#### 2a — `proof/config/settings.py`
- [ ] 2a.1 Copy `LITHP/lithp/config/settings.py` as starting point
- [ ] 2a.2 Change config dir to `~/.config/proof/`
- [ ] 2a.3 Replace "terminal" section with "repl" section:
  ```python
  "repl": {
      "interpreter_path": "/usr/bin/swipl",
      "interpreter_args": "-g true",
      "startup_goal": ""
  }
  ```
- [ ] 2a.4 Change `"lisp_filter"` → `"prolog_filter": True`
- [ ] 2a.5 Set default `"tab_width": 4`
- [ ] 2a.6 Write unit test: settings load/save round-trip, defaults applied

#### 2b — `proof/config/themes.py`
- [ ] 2b.1 Copy `LITHP/lithp/config/themes.py` as starting point
- [ ] 2b.2 Remove `matched_paren` field (no paren matching needed)
- [ ] 2b.3 Add Prolog-appropriate color fields:
  - `atom` color (unquoted atoms: `foo`, `bar`, `likes`)
  - `variable` color (capitalized/underscore: `X`, `_Var`, `_`)
  - `functor` color (functors with arity: `member/2`, head terms)
  - `directive` color (`:-`, `:- use_module`, `:- dynamic`)
- [ ] 2b.4 Dark theme: atom `#a6e3a1`, variable `#89b4fa`, functor `#cba6f7`,
  directive `#f5c2e7`, keyword `#f38ba8`, string `#a6e3a1`, comment `#6c7086`
- [ ] 2b.5 Light theme: analogous lighter palette
- [ ] 2b.6 Update `apply_theme_to_app()` QSS

#### 2c — `proof/config/prolog_detector.py`
- [ ] 2c.1 Copy `LITHP/lithp/config/lisp_detector.py` as starting point
- [ ] 2c.2 Rename: `PrologInterpreter` dataclass with `name`, `path`, `version`
- [ ] 2c.3 `KNOWN_INTERPRETERS` in preference order:
  ```python
  ("swipl",   "SWI-Prolog",         ["--version"], <parser>),
  ("gprolog", "GNU Prolog",         ["--version"], <parser>),
  ("yap",     "YAP Prolog",         ["--version"], <parser>),
  ("ciao",    "Ciao Prolog",        ["--version"], <parser>),
  ("sicstus", "SICStus Prolog",     ["--version"], <parser>),
  ```
- [ ] 2c.4 Implement `detect_prolog_interpreters()`, `get_default_interpreter()`, `is_valid_interpreter()`
- [ ] 2c.5 Write unit test: mock `shutil.which`, verify detection list

#### 2d — `proof/config/settings_dialog.py`
- [ ] 2d.1 Copy `LITHP/lithp/config/settings_dialog.py` as starting point
- [ ] 2d.2 Rename all "lisp" → "prolog", update imports
- [ ] 2d.3 **Editor tab:** font family, font size, tab width (default 4), show line numbers
- [ ] 2d.4 **Interpreter tab** (replaces "REPL" tab from LITHP):
  - Interpreter dropdown (from `prolog_detector`)
  - Custom path checkbox + text field
  - Interpreter args text field
  - Startup goal text field (goal run on launch, e.g. `set_prolog_flag(double_quotes,atom)`)
- [ ] 2d.5 **Appearance tab:** dark/light theme combo
- [ ] 2d.6 Keep `restart_repl_requested` signal (Prolog has a persistent REPL like Lisp)

### Acceptance Criteria

- `Settings()` creates `~/.config/proof/settings.json` with correct defaults
- `get_theme("dark")` returns a `Theme` with Prolog color fields
- `detect_prolog_interpreters()` returns `swipl` if installed
- Preferences dialog opens; all tabs render; settings save/load correctly

---

## Phase 3 — File Browser

**Goal:** Left-panel file tree filters Prolog files; double-click opens in editor.

### Tasks

- [ ] 3.1 Copy `LITHP/lithp/browser/file_browser.py` as starting point
- [ ] 3.2 Rename filter class `PrologFileFilterProxy`
- [ ] 3.3 Accepted extensions: `.pl`, `.pro`, `.prolog`, `.plt` (test files), `.qlf`
- [ ] 3.4 Setting key: `browser → prolog_filter`
- [ ] 3.5 Context menu: New File → default name `untitled.pl`
- [ ] 3.6 Emit `file_selected(str)` signal on double-click
- [ ] 3.7 Persist `last_directory` in settings

### Acceptance Criteria

- File tree opens to last-used directory on startup
- Non-Prolog files hidden when filter is enabled
- Double-clicking a `.pl` file emits `file_selected`
- Context menu: New File, New Folder, Rename, Delete all functional

---

## Phase 4 — Editor Layer

**Goal:** Syntax-highlighted, multi-tab code editor with line numbers and find/replace.

### Tasks

#### 4a — `proof/editor/highlighter.py`
- [ ] 4a.1 Copy `LITHP/lithp/editor/highlighter.py` structure as starting point
- [ ] 4a.2 Name class `PrologHighlighter(QSyntaxHighlighter)`
- [ ] 4a.3 Prolog is case-SENSITIVE — do NOT use CaseInsensitiveOption
- [ ] 4a.4 Implement rule groups (order matters — later overrides earlier):
  1. **Numbers** — integers `42`, floats `3.14`, hex `0xff`, chars `0'a`
  2. **Variables** — `\b[A-Z_][A-Za-z0-9_]*\b` → variable color
  3. **Built-in operators/directives** — `:-`, `-->`, `?-` → directive color
  4. **Built-in predicates** — `assert`, `asserta`, `assertz`, `retract`,
     `retractall`, `functor`, `arg`, `copy_term`, `numbervars`,
     `write`, `writeln`, `read`, `nl`, `tab`, `get_char`, `put_char`,
     `atom`, `number`, `integer`, `float`, `compound`, `callable`,
     `var`, `nonvar`, `is_list`, `length`, `append`, `member`,
     `memberchk`, `select`, `nth0`, `nth1`, `last`, `flatten`,
     `msort`, `sort`, `permutation`, `between`, `succ`, `plus`,
     `atom_chars`, `atom_codes`, `atom_length`, `atom_concat`,
     `number_chars`, `number_codes`, `char_code`, `upcase_atom`,
     `downcase_atom`, `sub_atom`, `atom_string`, `string_concat`,
     `findall`, `bagof`, `setof`, `aggregate_all`,
     `forall`, `ignore`, `once`, `call`, `apply`,
     `is`, `=:=`, `=\=`, `<`, `>`, `=<`, `>=`,
     `=`, `\=`, `==`, `\==`, `@<`, `@>`,
     `not`, `\+`, `true`, `fail`, `false`, `halt`,
     `use_module`, `module`, `ensure_loaded`, `dynamic`,
     `discontiguous`, `multifile`, `meta_predicate`,
     `succ_or_zero`, `msort`, `predsort` → keyword color (bold)
  5. **Atoms (quoted)** — `'[^']*'` → atom color
  6. **Strings (double-quoted)** — `"[^"]*"` → string color
  7. **Block comments** — `\/\*.*?\*\/` (multiline-aware) → comment color
  8. **Line comments** — `%.*` *(last, overrides everything)* → comment color
- [ ] 4a.5 `highlightBlock()` with multiline support for `/* */` using
  `previousBlockState()` / `setCurrentBlockState()`
- [ ] 4a.6 Manual test: open a `.pl` file; confirm coloring

#### 4b — `proof/editor/code_editor.py`
- [ ] 4b.1 Copy `LITHP/lithp/editor/code_editor.py` as starting point
- [ ] 4b.2 Replace `LispHighlighter` → `PrologHighlighter`
- [ ] 4b.3 Remove `ParenMatcher` (not needed for Prolog)
- [ ] 4b.4 Default tab width 4 from settings
- [ ] 4b.5 Auto-indent on Return (same leading whitespace)
- [ ] 4b.6 Line number gutter: copy verbatim

#### 4c — `proof/editor/tab_widget.py`
- [ ] 4c.1 Copy `LITHP/lithp/editor/tab_widget.py`
- [ ] 4c.2 Import `from proof.editor.code_editor import CodeEditor`
- [ ] 4c.3 `new_file()`: default tab label `"untitled.pl"`

#### 4d — `proof/editor/find_replace.py`
- [ ] 4d.1 Copy `LITHP/lithp/editor/find_replace.py` verbatim
- [ ] 4d.2 Update imports to use `proof.*` namespace

### Acceptance Criteria

- Variables in CAPS colored differently from atoms in lowercase
- `%` comments colored; `/* */` block comments work (including multiline)
- Quoted atoms `'like_this'` and strings `"like this"` both colored correctly
- Built-in predicates highlighted; case-SENSITIVE matching
- Line numbers, multi-tab, auto-indent, Find/Replace all functional

---

## Phase 5 — Terminal Widget

**Goal:** Working PTY terminal running SWI-Prolog REPL in the lower panel.

### Tasks

- [ ] 5.1 Copy `LITHP/lithp/terminal/pty_process.py` verbatim → `proof/terminal/pty_process.py`
- [ ] 5.2 Copy `LITHP/lithp/terminal/terminal_widget.py` → `proof/terminal/terminal_widget.py`
- [ ] 5.3 Change default command to SWI-Prolog:
  ```python
  interpreter_path = settings.get("repl", {}).get("interpreter_path", "/usr/bin/swipl")
  interpreter_args = settings.get("repl", {}).get("interpreter_args", "-g true")
  cmd = [interpreter_path] + interpreter_args.split()
  ```
- [ ] 5.4 Update imports throughout to use `proof.*` namespace
- [ ] 5.5 `restart()` kills and restarts the SWI-Prolog REPL process

### Acceptance Criteria

- Terminal panel shows SWI-Prolog `?-` prompt on startup
- Keyboard input, Ctrl+C (interrupt goal), Ctrl+D (exit) all work
- Terminal resizes correctly; `clear()` and `restart()` work

---

## Phase 6 — REPL Integration

**Goal:** Consult, query, and interrupt workflow integrated with the editor.

### Design

PROOF uses a **consult-based** workflow (like LITHP's load workflow), not a compile workflow.
No `BuildManager` is needed. Instead, we add:
- **Consult File** — sends `consult('path/to/file.pl').` + newline to the REPL PTY
- **Send Selection** — sends selected text + newline to the REPL PTY (Ctrl+Enter)

These are thin wrappers around `terminal_widget.write()`, not a separate `build/` module.

### Tasks

- [ ] 6.1 In `app.py`, implement `consult_current_file()`:
  ```python
  path = self.editor_tabs.current_file_path()
  self.terminal.write(f"consult('{path}').\n".encode())
  ```
- [ ] 6.2 In `app.py`, implement `send_selection_to_repl()`:
  - Get selected text from current editor
  - Ensure it ends with `.` and newline before sending
  - Write to `terminal.write()`
- [ ] 6.3 Add `interrupt_goal()` → send Ctrl+C to REPL PTY:
  `self.terminal.write(b'\x03')`
- [ ] 6.4 Add `halt_repl()` → send `halt.\n` to REPL PTY
- [ ] 6.5 Ensure `_ensure_consulted()` auto-saves file before consult
- [ ] 6.6 Unit test: verify `consult_current_file()` produces correct PTY string (deferred)

### Menu items (wired in Phase 7):

| Action | Shortcut | Calls |
|--------|----------|-------|
| Consult File | Ctrl+L | `consult_current_file()` |
| Send Selection to REPL | Ctrl+Enter | `send_selection_to_repl()` |
| Interrupt Goal | Ctrl+Shift+C | `interrupt_goal()` |
| Halt Prolog | — | `halt_repl()` |

### Acceptance Criteria

- Ctrl+L sends `consult('/path/to/file.pl').\n` to the SWI-Prolog REPL
- Ctrl+Enter sends selected text (with `.` terminator) to the REPL
- Ctrl+Shift+C sends interrupt (Ctrl+C byte) to stop a running query
- A running query can be interrupted without killing the REPL

---

## Phase 7 — Main Window

**Goal:** Fully wired `MainWindow` with all panels, menus, toolbar, and status bar.

### Tasks

- [ ] 7.1 Copy `LITHP/lithp/app.py` as starting point
- [ ] 7.2 Replace all "lisp" / "REPL" / "Scheme" → "prolog" / "PROOF" equivalents
- [ ] 7.3 Update all imports to `proof.*` namespace
- [ ] 7.4 Wire REPL integration methods from Phase 6
- [ ] 7.5 **Layout:** identical to LITHP — horizontal + vertical splitters,
  default sizes `[200,800]`/`[500,268]`
- [ ] 7.6 **File Menu:** New/Open/Save/Save As/Exit
  - Open filter: `"Prolog Files (*.pl *.pro *.prolog *.plt);;All Files (*)"`
  - Save As filter: `"Prolog Source (*.pl);;Prolog Program (*.pro);;All Files (*)"`
- [ ] 7.7 **Edit Menu:** Find/Replace (Ctrl+F), Preferences
- [ ] 7.8 **View Menu:** Show File Browser (checkable), Show Terminal (checkable)
- [ ] 7.9 **Prolog Menu** (replaces "Terminal" or "Build" menu):
  - Consult File (Ctrl+L)
  - Send Selection to REPL (Ctrl+Enter)
  - Separator
  - Interrupt Goal (Ctrl+Shift+C)
  - Halt Prolog
  - Separator
  - Clear Terminal Output
  - Restart REPL
- [ ] 7.10 **Help Menu:** About PROOF
- [ ] 7.11 **Toolbar:** New, Open, Save | Consult File, Send Selection
- [ ] 7.12 **Status bar:** "Ready" + cursor position (Ln/Col)
- [ ] 7.13 Wire `file_browser.file_selected` → `open_file_from_browser()`
- [ ] 7.14 Wire `editor_tabs.currentChanged` → `update_cursor_position()`
- [ ] 7.15 `apply_theme()` on startup and after preferences save
- [ ] 7.16 `closeEvent()`: save geometry, splitter state, terminate PTY
- [ ] 7.17 **About dialog:** "PROOF — PROlog Organized Fundamentals Environment"

### Acceptance Criteria

- All menus present and functional; full Prolog REPL workflow works
- Window geometry / splitter positions persist across restarts
- Theme applies correctly; About dialog shows correct information

---

## Phase 8 — Examples & Polish

**Goal:** Include beginner-friendly Prolog example files; fix rough edges.

### Example Programs (`examples/`)
- [ ] 8a.1 `hello_world.pl` — `:- initialization(main). main :- writeln('Hello, World!').`
- [ ] 8a.2 `facts.pl` — Simple fact database (family/likes predicates)
- [ ] 8a.3 `rules.pl` — Rules built on facts (ancestor/2, grandparent/2)
- [ ] 8a.4 `lists.pl` — Common list predicates (member, append, length, reverse)
- [ ] 8a.5 `arithmetic.pl` — `is/2`, comparison operators, factorial
- [ ] 8a.6 `control.pl` — Cut (`!`), negation (`\+`), if-then-else (`->;`)
- [ ] 8a.7 `io.pl` — `read/1`, `write/1`, `format/2`, file I/O with `open/3`, `close/1`
- [ ] 8a.8 `dcg.pl` — Definite Clause Grammars: simple sentence grammar example

### Polish Tasks
- [ ] 8b.1 Create proper `images/proof_icon.png` (64×64 and 256×256)
- [ ] 8b.2 Ensure no hardcoded theme colors in `code_editor.py`
- [ ] 8b.3 Add `--version` CLI flag to `main.py`
- [ ] 8b.4 SWI-Prolog error parsing — detect `ERROR:` lines, color them (stretch goal)
- [ ] 8b.5 Status bar REPL indicator: "REPL Ready" / "Consulting…" / "Goal running…"
- [ ] 8b.6 Auto-save before consult

### Acceptance Criteria

- All 8 example files load cleanly with `swipl -l file.pl`
- No hardcoded colors; REPL status visible in status bar

---

## Phase 9 — Packaging

**Goal:** Distributable standalone binary via PyInstaller.

### Tasks

- [ ] 9.1 Create `PROOF.spec` (reference: `FORTE/FORTE.spec`)
- [ ] 9.2 Include `images/` and `examples/` in datas
- [ ] 9.3 Test `pyinstaller PROOF.spec` produces a working binary
- [ ] 9.4 Create `build.py` helper script (reference: `FORTE/build.py`)
- [ ] 9.5 Test built binary: window opens, --version works, assets in _internal/
- [ ] 9.6 Bare-machine test (deferred)

### Acceptance Criteria

- `python3 build.py` produces `dist/PROOF` executable
- Binary runs standalone; all assets accessible

---

## Prolog-Specific Notes

### SWI-Prolog Invocation
```bash
swipl                          # Interactive REPL
swipl -g true                  # Start with goal (suppress startup banner)
swipl -l file.pl               # Load file then enter REPL
swipl -g "consult('file.pl')"  # Load via goal
```

### Consult from within REPL
```prolog
?- consult('/path/to/file.pl').
true.
?- member(X, [1,2,3]).
X = 1 ;
X = 2 ;
X = 3.
```

### SWI-Prolog Error Format
```
ERROR: Unknown procedure: foo/1
ERROR: /home/user/file.pl:5:
ERROR:    Syntax error: Operator priority clash
```

### Case Sensitivity
- Prolog is case-SENSITIVE. `foo` (atom) ≠ `Foo` (variable).
- Variables start with uppercase or `_`. Atoms start with lowercase or are quoted.
- The highlighter MUST NOT use CaseInsensitiveOption.

### Multiline Block Comments
`/* */` comments can span lines. Use `previousBlockState()` / `setCurrentBlockState()`
in `highlightBlock()` to track open block comment state.

---

## Reference Files (by phase)

| Phase | Primary Reference | Notes |
|-------|------------------|-------|
| 1 | `LITHP/lithp/main.py`, `setup.sh`, `run.sh` | Rename lithp→proof |
| 2a | `LITHP/lithp/config/settings.py` | prolog_filter, tab_width=4, repl section |
| 2b | `LITHP/lithp/config/themes.py` | New color fields: atom, variable, functor, directive |
| 2c | `LITHP/lithp/config/lisp_detector.py` | Adapt for swipl/gprolog/yap |
| 2d | `LITHP/lithp/config/settings_dialog.py` | Rename lisp→prolog; keep restart signal |
| 3 | `LITHP/lithp/browser/file_browser.py` | .pl extensions |
| 4a | `LITHP/lithp/editor/highlighter.py` | Structure only; all rules new (case-sensitive!) |
| 4b | `LITHP/lithp/editor/code_editor.py` | Remove ParenMatcher; tab_width=4 |
| 4c–4d | `LITHP/lithp/editor/` | Copy; swap import namespaces |
| 5 | `LITHP/lithp/terminal/` | Copy; change default cmd to swipl |
| 6 | — (new methods in app.py) | No direct reference — consult/query wrappers |
| 7 | `LITHP/lithp/app.py` | Adapt menus: "Prolog" menu replaces "Terminal" |
| 9 | `FORTE/FORTE.spec`, `FORTE/build.py` | Copy & adapt |

---

## Progress Log

| Date | Phase | Notes |
|------|-------|-------|
| 2026-02-23 | 0 | Implementation plan created (adapted from LITHP/FORTE) |

---

*PROOF — PROlog Organized Fundamentals Environment (Prolog IDE)*  
*(c) Fragillidae Software — Chuck Finch*
