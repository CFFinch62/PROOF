# PROOF User Guide

Welcome to **PROOF** (PROlog Organized Fundamentals Environment), a beginner-friendly IDE for learning and writing Prolog. PROOF integrates directly with your Prolog interpreter's REPL, offering a consult-driven workflow that feels natural to Prolog programmers.

---

## 1. Installation and Running

### Prerequisites

- **Python 3.10+** — check with `python3 --version`
- **A Prolog interpreter** — SWI-Prolog is recommended:

  | Platform         | Command                       |
  | ---------------- | ----------------------------- |
  | Debian / Ubuntu  | `sudo apt install swi-prolog` |
  | Fedora / RHEL    | `sudo dnf install pl`         |
  | macOS (Homebrew) | `brew install swi-prolog`     |

### Starting PROOF

1. Open a terminal in the PROOF project directory.
2. Run the launch script:
   ```bash
   ./run.sh
   ```
   The script creates a Python virtual environment, installs all dependencies, and starts the application with SWI-Prolog running in the lower panel.

---

## 2. Interface Overview

PROOF has three panels:

1. **File Browser (Left)** — navigate directories; filtered to `.pl`, `.pro`, `.prolog`, `.plt`, `.qlf` files.
2. **Code Editor (Center/Top)** — multi-tab editor with Prolog syntax highlighting and line numbers.
3. **Prolog REPL (Bottom)** — a live interactive Prolog interpreter session.

### Menu Bar

| Menu       | Key actions                                                             |
| ---------- | ----------------------------------------------------------------------- |
| **File**   | New · Open · Save · Save As · Exit                                      |
| **Edit**   | Find/Replace · Preferences                                              |
| **View**   | Show/Hide File Browser · Show/Hide REPL                                 |
| **Prolog** | Consult File · Send Selection · Interrupt Goal · Halt · Restart · Clear |
| **Help**   | About PROOF                                                             |

---

## 3. Prolog REPL Workflow

Unlike compiled IDEs (FORTE, BLAZE, HOPPER), PROOF uses Prolog's **consult/interactive** model:

### Consult File (`Ctrl+L`)
Saves the current file and loads it into the running Prolog interpreter:
```prolog
?- consult('/path/to/yourfile.pl').
```
All predicates in the file become available immediately. Re-consult after edits to reload.

### Send Selection to REPL (`Ctrl+Return`)
Sends the **selected text** to the REPL. If nothing is selected, sends the **current line**. PROOF automatically appends `.` if the text doesn't end with one, so Prolog will evaluate it immediately.

**Workflow example:**
1. Write a predicate in the editor.
2. Select the call you want to test: `my_predicate(X)`
3. Press `Ctrl+Return` — PROOF sends `my_predicate(X).` to the REPL.
4. See the result in the REPL panel below.

### Interrupt Goal (`Ctrl+Shift+C`)
Sends Ctrl+C to stop an infinite loop or long-running Prolog goal.

### Halt Prolog
Sends `halt.` to terminate the current interpreter session.

### Restart Interpreter
Kills and relaunches the Prolog interpreter (useful if it gets into a bad state).

---

## 4. Code Editor

- **Syntax Highlighting** — Prolog-aware, case-sensitive highlighting:
  - **Functor heads** (yellow) — `foo(...)` — detected by look-ahead for `(`
  - **Variables** (teal bold) — start with `_` or uppercase: `X`, `MyList`, `_Anon`
  - **Atoms** (orange) — unquoted lowercase: `append`, `member`; quoted: `'Hello World'`
  - **Control keywords** (blue bold) — `is`, `call`, `findall`, `assert`, `write`, etc.
  - **Operators** (plain) — `:-`, `-->`, `->`, `\+`, `;`, `|`, `,`, `=`, `\==`, etc.
  - **Cut** (red bold) — `!`
  - **Numbers** (light green) — `42`, `3.14`, `0xff`, `0b1010`
  - **Strings** (green) — `"double quoted"`
  - **Comments** (grey italic) — `%` line comments and `/* block comments */`
- **Block Comment State Machine** — `/* ... */` comments are correctly tracked across multiple lines.
- **Line Numbers** — displayed in the left gutter.
- **Find & Replace** — `Ctrl+F`.

---

## 5. File Browser

- **Filtered view** — shows only Prolog files: `.pl`, `.pro`, `.prolog`, `.plt`, `.qlf`.
- **Open files** — double-click to open in a new editor tab.
- **Context menu** — right-click to create new file (default: `untitled.pl`), new folder, rename, or delete.

---

## 6. Preferences

Open with **Edit → Preferences**.

### Editor Tab
| Setting           | Description                    |
| ----------------- | ------------------------------ |
| Font family       | Monospace font                 |
| Font size         | Point size (default: 14)       |
| Tab width         | Spaces per indent (default: 4) |
| Show line numbers | Toggle the gutter              |

### Interpreter Tab
| Setting               | Description                                                                            |
| --------------------- | -------------------------------------------------------------------------------------- |
| Detected interpreters | Auto-detected Prolog installations; click Refresh                                      |
| Custom path           | Path to a non-standard interpreter binary                                              |
| Extra arguments       | Additional flags (e.g., `-q` for quiet mode)                                           |
| Startup goal          | A Prolog goal to run when the interpreter starts (e.g., `use_module(library(lists)).`) |

### Appearance Tab
| Setting | Description                     |
| ------- | ------------------------------- |
| Theme   | **Dark** (default) or **Light** |

---

## 7. Example Programs

PROOF ships with eight ready-to-run programs in `examples/`. Open one, press `Ctrl+L` to consult it, then query at the `?-` prompt.

| File             | Topic                                    | Example query                |
| ---------------- | ---------------------------------------- | ---------------------------- |
| `hello_world.pl` | Basic output, `format/2`                 | `?- greet.`                  |
| `facts.pl`       | Knowledge base, parent/grandparent       | `?- ancestor(tom, X).`       |
| `rules.pl`       | Rules, unification, cut                  | `?- max_of(7, 3, M).`        |
| `lists.pl`       | List recursion, append, reverse          | `?- my_reverse([1,2,3], R).` |
| `arithmetic.pl`  | `is/2`, factorial, Fibonacci, GCD        | `?- factorial(6, F).`        |
| `control.pl`     | Cut, if-then-else, `\+`, findall, assert | `?- demo_findall.`           |
| `io.pl`          | Output, file I/O, `term_to_atom`         | `?- demo_file_io.`           |
| `dcg.pl`         | Definite Clause Grammars                 | `?- demo_grammar.`           |

---

## 8. Keyboard Shortcuts

| Action                     | Shortcut                 |
| -------------------------- | ------------------------ |
| New file                   | `Ctrl+N`                 |
| Open file                  | `Ctrl+O`                 |
| Save                       | `Ctrl+S`                 |
| Save As                    | `Ctrl+Shift+S`           |
| Find / Replace             | `Ctrl+F`                 |
| **Consult current file**   | `Ctrl+L`                 |
| **Send selection to REPL** | `Ctrl+Return`            |
| **Interrupt goal**         | `Ctrl+Shift+C`           |
| Copy selection (terminal)  | `Ctrl+C` (text selected) |
| Send SIGINT                | `Ctrl+C` (no selection)  |

---

## 9. Troubleshooting

**No interpreter found**
Install SWI-Prolog: `sudo apt install swi-prolog`. Click **Refresh** in Interpreter preferences. Use Custom Path if installed in a non-standard location.

**`consult` gives file-not-found errors**
Ensure the file has been saved (tab shows no `*`). The file path must not contain backslashes on Windows — PROOF converts them automatically.

**Infinite loop / REPL frozen**
Press `Ctrl+Shift+C` (Interrupt Goal) to send a break signal. If that fails, use **Prolog → Restart Interpreter**.

**Window layout not restored**
Delete `~/.config/proof/settings.json` — PROOF creates it fresh on next launch.

---

*PROOF — PROlog Organized Fundamentals Environment*
*© 2026 Chuck Finch — Fragillidae Software*
