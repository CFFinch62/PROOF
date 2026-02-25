# proof/config/settings_dialog.py - Preferences dialog for PROOF

from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout,
    QGroupBox, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QSpinBox, QTabWidget, QVBoxLayout, QWidget,
)
from PyQt6.QtCore import Qt

from proof.config.settings import Settings
from proof.config.prolog_detector import (
    PrologInterpreter, detect_interpreters, validate_interpreter_path,
)


class SettingsDialog(QDialog):
    def __init__(self, parent=None, settings: Settings | None = None):
        super().__init__(parent)
        self.settings = settings or Settings()
        self.setWindowTitle("Preferences — PROOF")
        self.setMinimumWidth(500)
        self._build_ui()
        self._load_values()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self):
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self.tabs.addTab(self._editor_tab(), "Editor")
        self.tabs.addTab(self._interpreter_tab(), "Interpreter")
        self.tabs.addTab(self._appearance_tab(), "Appearance")

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _editor_tab(self) -> QWidget:
        w = QWidget()
        form = QFormLayout(w)
        self.font_family = QLineEdit()
        self.font_size = QSpinBox(); self.font_size.setRange(6, 72)
        self.tab_width = QSpinBox(); self.tab_width.setRange(1, 16)
        self.show_lines = QCheckBox("Show line numbers")
        form.addRow("Font family:", self.font_family)
        form.addRow("Font size:", self.font_size)
        form.addRow("Tab width:", self.tab_width)
        form.addRow(self.show_lines)
        return w

    def _interpreter_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)

        # Auto-detected interpreters
        group = QGroupBox("Detected Prolog Interpreters")
        g_layout = QVBoxLayout(group)
        self.interp_combo = QComboBox()
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self._refresh_interpreters)
        row = QHBoxLayout()
        row.addWidget(self.interp_combo, 1)
        row.addWidget(refresh_btn)
        g_layout.addLayout(row)
        self.interp_version_label = QLabel("")
        self.interp_version_label.setWordWrap(True)
        g_layout.addWidget(self.interp_version_label)
        self.interp_combo.currentIndexChanged.connect(self._on_interp_changed)
        layout.addWidget(group)

        # Custom path
        custom_group = QGroupBox("Custom Interpreter Path")
        cg_form = QFormLayout(custom_group)
        self.custom_interp = QLineEdit()
        self.custom_interp.setPlaceholderText("e.g. /usr/local/bin/swipl")
        self.test_btn = QPushButton("Test")
        self.test_result = QLabel("")
        self.test_btn.clicked.connect(self._test_custom_path)
        path_row = QHBoxLayout()
        path_row.addWidget(self.custom_interp, 1)
        path_row.addWidget(self.test_btn)
        cg_form.addRow("Path:", path_row)
        cg_form.addRow("", self.test_result)
        layout.addWidget(custom_group)

        # Extra args and startup goal
        extra_group = QGroupBox("Interpreter Options")
        eg_form = QFormLayout(extra_group)
        self.interp_args = QLineEdit()
        self.interp_args.setPlaceholderText("e.g. -q  (quiet mode)")
        self.startup_goal = QLineEdit()
        self.startup_goal.setPlaceholderText("e.g. use_module(library(lists)).")
        eg_form.addRow("Extra arguments:", self.interp_args)
        eg_form.addRow("Startup goal:", self.startup_goal)
        layout.addWidget(extra_group)
        layout.addStretch()
        return w

    def _appearance_tab(self) -> QWidget:
        w = QWidget()
        form = QFormLayout(w)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["dark", "light"])
        form.addRow("Theme:", self.theme_combo)
        return w

    # ------------------------------------------------------------------
    # Data loading / saving
    # ------------------------------------------------------------------

    def _load_values(self):
        # Editor
        self.font_family.setText(self.settings.get("editor", "font_family") or "Monospace")
        self.font_size.setValue(self.settings.get("editor", "font_size") or 14)
        self.tab_width.setValue(self.settings.get("editor", "tab_width") or 4)
        self.show_lines.setChecked(bool(self.settings.get("editor", "show_line_numbers")))

        # Interpreter
        self._refresh_interpreters()
        stored_path = self.settings.get("repl", "interpreter_path") or "swipl"
        self.custom_interp.setText(stored_path)
        self.interp_args.setText(self.settings.get("repl", "interpreter_args") or "")
        self.startup_goal.setText(self.settings.get("repl", "startup_goal") or "")

        # Appearance
        theme = self.settings.get("theme") or "dark"
        idx = self.theme_combo.findText(theme)
        if idx >= 0:
            self.theme_combo.setCurrentIndex(idx)

    def _refresh_interpreters(self):
        self._interpreters = detect_interpreters()
        self.interp_combo.clear()
        for interp in self._interpreters:
            self.interp_combo.addItem(f"{interp.name}  ({interp.path})", interp)
        if not self._interpreters:
            self.interp_combo.addItem("No interpreters found — install SWI-Prolog")

    def _on_interp_changed(self, idx: int):
        if not self._interpreters or idx >= len(self._interpreters):
            self.interp_version_label.setText("")
            return
        interp = self._interpreters[idx]
        self.interp_version_label.setText(interp.version or "version unknown")
        self.custom_interp.setText(interp.path)

    def _test_custom_path(self):
        path = self.custom_interp.text().strip()
        ok, msg = validate_interpreter_path(path)
        if ok:
            self.test_result.setText(f"✓ {msg}")
            self.test_result.setStyleSheet("color: green;")
        else:
            self.test_result.setText(f"✗ {msg}")
            self.test_result.setStyleSheet("color: red;")

    def _save_and_accept(self):
        # Editor
        self.settings.set("editor", "font_family", self.font_family.text())
        self.settings.set("editor", "font_size", self.font_size.value())
        self.settings.set("editor", "tab_width", self.tab_width.value())
        self.settings.set("editor", "show_line_numbers", self.show_lines.isChecked())

        # Interpreter
        interp_path = self.custom_interp.text().strip() or "swipl"
        self.settings.set("repl", "interpreter_path", interp_path)
        self.settings.set("repl", "interpreter_args", self.interp_args.text().strip())
        self.settings.set("repl", "startup_goal", self.startup_goal.text().strip())

        # Appearance
        self.settings.set("theme", self.theme_combo.currentText())
        self.settings.save()
        self.accept()
