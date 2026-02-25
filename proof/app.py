# proof/app.py - MainWindow (full implementation with REPL integration)

import shlex
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QFileDialog, QLabel, QMainWindow, QMessageBox,
    QSplitter, QStatusBar, QToolBar, QVBoxLayout, QWidget,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction

from proof.browser.file_browser import FileBrowser
from proof.config.settings import Settings
from proof.config.settings_dialog import SettingsDialog
from proof.config.themes import apply_theme_to_app, get_theme
from proof.editor.find_replace import FindReplaceDialog
from proof.editor.tab_widget import EditorTabWidget
from proof.terminal.terminal_widget import TerminalWidget

_OPEN_FILTER = (
    "Prolog Files (*.pl *.pro *.prolog *.plt *.qlf);;"
    "All Files (*)"
)
_SAVE_FILTER = (
    "Prolog Source (*.pl);;"
    "Prolog Module (*.pro);;"
    "All Files (*)"
)


class MainWindow(QMainWindow):
    """PROOF main application window."""

    def __init__(self):
        super().__init__()
        self.settings = Settings()
        self.setWindowTitle("PROOF — Prolog Teaching Environment")
        self.resize(1024, 768)
        self._setup_ui()
        self._create_toolbar()
        self._load_settings()
        self.apply_theme()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _setup_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)

        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(self.main_splitter)

        self.file_browser = FileBrowser()
        self.file_browser.file_selected.connect(self.open_file_from_browser)
        self.main_splitter.addWidget(self.file_browser)

        self.right_splitter = QSplitter(Qt.Orientation.Vertical)
        self.main_splitter.addWidget(self.right_splitter)

        self.editor_tabs = EditorTabWidget()
        self.right_splitter.addWidget(self.editor_tabs)

        self.terminal = TerminalWidget()
        self.right_splitter.addWidget(self.terminal)

        self.main_splitter.setSizes([200, 800])
        self.right_splitter.setSizes([500, 268])

        self._create_menus()
        self._setup_status_bar()

    def _create_menus(self) -> None:
        mb = self.menuBar()

        # ── File ──────────────────────────────────────────────────────
        file_menu = mb.addMenu("&File")

        self.new_action = QAction("&New", self)
        self.new_action.setShortcut("Ctrl+N")
        self.new_action.triggered.connect(self.new_file)
        file_menu.addAction(self.new_action)

        self.open_action = QAction("&Open…", self)
        self.open_action.setShortcut("Ctrl+O")
        self.open_action.triggered.connect(self.open_file)
        file_menu.addAction(self.open_action)

        self.save_action = QAction("&Save", self)
        self.save_action.setShortcut("Ctrl+S")
        self.save_action.triggered.connect(self.save_file)
        file_menu.addAction(self.save_action)

        save_as_action = QAction("Save &As…", self)
        save_as_action.setShortcut("Ctrl+Shift+S")
        save_as_action.triggered.connect(self.save_file_as)
        file_menu.addAction(save_as_action)
        file_menu.addSeparator()

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # ── Edit ──────────────────────────────────────────────────────
        edit_menu = mb.addMenu("&Edit")

        find_action = QAction("&Find/Replace…", self)
        find_action.setShortcut("Ctrl+F")
        find_action.triggered.connect(self.show_find_replace)
        edit_menu.addAction(find_action)
        edit_menu.addSeparator()

        prefs_action = QAction("&Preferences…", self)
        prefs_action.triggered.connect(self.open_settings)
        edit_menu.addAction(prefs_action)

        # ── View ──────────────────────────────────────────────────────
        view_menu = mb.addMenu("&View")

        self.toggle_browser_action = QAction("Show &File Browser", self)
        self.toggle_browser_action.setCheckable(True)
        self.toggle_browser_action.setChecked(True)
        self.toggle_browser_action.triggered.connect(
            lambda checked: self.file_browser.setVisible(checked)
        )
        view_menu.addAction(self.toggle_browser_action)

        self.toggle_terminal_action = QAction("Show &REPL", self)
        self.toggle_terminal_action.setCheckable(True)
        self.toggle_terminal_action.setChecked(True)
        self.toggle_terminal_action.triggered.connect(
            lambda checked: self.terminal.setVisible(checked)
        )
        view_menu.addAction(self.toggle_terminal_action)

        # ── Prolog ─────────────────────────────────────────────────────
        prolog_menu = mb.addMenu("&Prolog")

        self.consult_action = QAction("&Consult Current File", self)
        self.consult_action.setShortcut("Ctrl+L")
        self.consult_action.setToolTip("Load current file into the Prolog interpreter")
        self.consult_action.triggered.connect(self.consult_current_file)
        prolog_menu.addAction(self.consult_action)

        self.send_sel_action = QAction("&Send Selection to REPL", self)
        self.send_sel_action.setShortcut("Ctrl+Return")
        self.send_sel_action.setToolTip("Send the selected text (or current line) to the Prolog REPL")
        self.send_sel_action.triggered.connect(self.send_selection_to_repl)
        prolog_menu.addAction(self.send_sel_action)
        prolog_menu.addSeparator()

        interrupt_action = QAction("&Interrupt Goal", self)
        interrupt_action.setShortcut("Ctrl+Shift+C")
        interrupt_action.triggered.connect(self.interrupt_goal)
        prolog_menu.addAction(interrupt_action)

        halt_action = QAction("&Halt Prolog", self)
        halt_action.triggered.connect(self.halt_repl)
        prolog_menu.addAction(halt_action)
        prolog_menu.addSeparator()

        restart_action = QAction("&Restart Interpreter", self)
        restart_action.triggered.connect(self.terminal.restart)
        prolog_menu.addAction(restart_action)

        clear_action = QAction("C&lear REPL Output", self)
        clear_action.triggered.connect(self.terminal.clear)
        prolog_menu.addAction(clear_action)

        # ── Help ──────────────────────────────────────────────────────
        help_menu = mb.addMenu("&Help")

        about_action = QAction("&About PROOF", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def _create_toolbar(self) -> None:
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(toolbar)
        toolbar.addAction(self.new_action)
        toolbar.addAction(self.open_action)
        toolbar.addAction(self.save_action)
        toolbar.addSeparator()
        toolbar.addAction(self.consult_action)
        toolbar.addAction(self.send_sel_action)

    def _setup_status_bar(self) -> None:
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.cursor_label = QLabel("Ln 1, Col 1")
        self.cursor_label.setMinimumWidth(100)
        self.interpreter_label = QLabel("")
        self.interpreter_label.setMinimumWidth(120)
        self.status_bar.addPermanentWidget(self.cursor_label)
        self.status_bar.addPermanentWidget(self.interpreter_label)
        self._update_interpreter_label()
        self.status_bar.showMessage("Ready")
        self.editor_tabs.currentChanged.connect(self._on_tab_changed)
        self._on_tab_changed(0)

    def _update_interpreter_label(self):
        interp = self.settings.get("repl", "interpreter_path") or "swipl"
        self.interpreter_label.setText(Path(interp).name.upper())

    # ------------------------------------------------------------------
    # Cursor tracking
    # ------------------------------------------------------------------

    def _on_tab_changed(self, index: int) -> None:
        editor = self.editor_tabs.get_current_editor()
        if editor:
            try:
                editor.cursorPositionChanged.disconnect(self.update_cursor_position)
            except (RuntimeError, TypeError):
                pass
            editor.cursorPositionChanged.connect(self.update_cursor_position)
            self.update_cursor_position()
        else:
            self.cursor_label.setText("")

    def update_cursor_position(self) -> None:
        editor = self.editor_tabs.get_current_editor()
        if not editor:
            return
        cursor = editor.textCursor()
        line = cursor.blockNumber() + 1
        col  = cursor.columnNumber() + 1
        self.cursor_label.setText(f"Ln {line}, Col {col}")

    # ------------------------------------------------------------------
    # File actions
    # ------------------------------------------------------------------

    def new_file(self) -> None:
        self.editor_tabs.new_file()

    def open_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Open Prolog File", "", _OPEN_FILTER)
        if not path:
            return
        try:
            p = Path(path)
            self.editor_tabs.open_file(p, p.read_text(encoding="utf-8"))
            self.status_bar.showMessage(f"Opened {p.name}")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Could not open file:\n{exc}")

    def open_file_from_browser(self, path: str) -> None:
        try:
            p = Path(path)
            self.editor_tabs.open_file(p, p.read_text(encoding="utf-8"))
            self.status_bar.showMessage(f"Opened {p.name}")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Could not open file:\n{exc}")

    def save_file(self) -> None:
        editor = self.editor_tabs.get_current_editor()
        if not editor:
            return
        file_path = editor.property("file_path")
        if file_path:
            self.save_file_to_path(editor, file_path)
        else:
            self.save_file_as()

    def save_file_as(self) -> None:
        editor = self.editor_tabs.get_current_editor()
        if not editor:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save Prolog File", "", _SAVE_FILTER)
        if path:
            self.save_file_to_path(editor, path)

    def save_file_to_path(self, editor, path: str) -> None:
        try:
            p = Path(path)
            p.write_text(editor.toPlainText(), encoding="utf-8")
            editor.setProperty("file_path", str(p))
            editor.document().setModified(False)
            idx = self.editor_tabs.indexOf(editor)
            self.editor_tabs.setTabText(idx, p.name)
            self.status_bar.showMessage(f"Saved {p.name}")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Could not save file:\n{exc}")

    # ------------------------------------------------------------------
    # Edit / preferences
    # ------------------------------------------------------------------

    def show_find_replace(self) -> None:
        editor = self.editor_tabs.get_current_editor()
        if editor:
            FindReplaceDialog(editor, self).show()

    def open_settings(self) -> None:
        dialog = SettingsDialog(self, self.settings)
        if dialog.exec():
            self._update_interpreter_label()
            self.apply_theme()

    def apply_theme(self) -> None:
        theme_name = self.settings.get("theme")
        theme = get_theme(theme_name)
        apply_theme_to_app(QApplication.instance(), theme)

    def show_about(self) -> None:
        QMessageBox.about(
            self, "About PROOF",
            "PROOF — PROlog Organized Fundamentals Environment\n"
            "Version 0.1.0\n\n"
            "A beginner-friendly IDE for learning Prolog.\n"
            "Supports SWI-Prolog, GNU Prolog, YAP, Ciao, and more.\n\n"
            "\u00a9 2025–2026 Chuck Finch — Fragillidae Software",
        )

    # ------------------------------------------------------------------
    # Phase 6 — REPL integration actions
    # ------------------------------------------------------------------

    def consult_current_file(self) -> None:
        """Save and consult (load) the current file into the Prolog REPL."""
        editor = self.editor_tabs.get_current_editor()
        if not editor:
            self.status_bar.showMessage("No file open.")
            return
        file_path = editor.property("file_path")
        if not file_path:
            ans = QMessageBox.question(
                self, "Save before consulting",
                "The file must be saved before it can be consulted.\nSave now?",
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Cancel,
            )
            if ans == QMessageBox.StandardButton.Save:
                self.save_file_as()
                file_path = editor.property("file_path")
            if not file_path:
                return
        if editor.document().isModified():
            self.save_file_to_path(editor, file_path)
        # Prolog uses forward slashes even on Windows
        safe_path = file_path.replace("\\", "/")
        consult_cmd = f"consult({shlex.quote(safe_path)}).\n"
        self.terminal.send_text(consult_cmd)
        p = Path(file_path)
        self.status_bar.showMessage(f"Consulted {p.name}")
        self.terminal.setFocus()

    def send_selection_to_repl(self) -> None:
        """Send selected text to the REPL; if nothing is selected, send the current line.

        Ensures the sent text ends with '.' and a newline so Prolog evaluates it.
        """
        editor = self.editor_tabs.get_current_editor()
        if not editor:
            return
        text = editor.selected_text()
        if not text:
            # Fall back to current line
            cursor = editor.textCursor()
            cursor.select(cursor.SelectionType.LineUnderCursor)
            text = cursor.selectedText()
        text = text.strip()
        if not text:
            return
        # Ensure it ends with '.'
        if not text.endswith("."):
            text += "."
        self.terminal.send_text(text + "\n")
        self.terminal.setFocus()
        self.status_bar.showMessage("Sent to REPL.")

    def interrupt_goal(self) -> None:
        """Interrupt a running Prolog goal (send Ctrl+C)."""
        self.terminal.interrupt()
        self.status_bar.showMessage("Interrupted.")

    def halt_repl(self) -> None:
        """Send halt. to the Prolog interpreter and restart it."""
        self.terminal.send_text("halt.\n")
        self.status_bar.showMessage("Halted Prolog interpreter.")

    # ------------------------------------------------------------------
    # Window state
    # ------------------------------------------------------------------

    def _load_settings(self) -> None:
        geometry = self.settings.get("window", "geometry")
        if geometry:
            self.restoreGeometry(bytes.fromhex(geometry))
        splitter_state = self.settings.get("window", "splitter_state")
        if splitter_state:
            self.main_splitter.restoreState(bytes.fromhex(splitter_state))
        right_state = self.settings.get("window", "right_splitter_state")
        if right_state:
            self.right_splitter.restoreState(bytes.fromhex(right_state))

    def closeEvent(self, event) -> None:  # noqa: N802
        self.settings.set("window", "geometry",
                          self.saveGeometry().toHex().data().decode())
        self.settings.set("window", "splitter_state",
                          self.main_splitter.saveState().toHex().data().decode())
        self.settings.set("window", "right_splitter_state",
                          self.right_splitter.saveState().toHex().data().decode())
        self.settings.save()
        self.terminal.pty.terminate_process()
        self.terminal.pty.wait(2000)
        event.accept()
