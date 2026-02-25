# proof/editor/find_replace.py - Find / Replace dialog

from PyQt6.QtWidgets import (
    QCheckBox, QDialog, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QVBoxLayout,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QTextDocument, QTextCursor


class FindReplaceDialog(QDialog):
    def __init__(self, editor, parent=None):
        super().__init__(parent)
        self.editor = editor
        self.setWindowTitle("Find / Replace")
        self.setWindowFlags(
            Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint
        )
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        find_row = QHBoxLayout()
        find_row.addWidget(QLabel("Find:"))
        self.find_input = QLineEdit()
        find_row.addWidget(self.find_input)
        layout.addLayout(find_row)

        replace_row = QHBoxLayout()
        replace_row.addWidget(QLabel("Replace:"))
        self.replace_input = QLineEdit()
        replace_row.addWidget(self.replace_input)
        layout.addLayout(replace_row)

        self.case_check = QCheckBox("Case sensitive")
        layout.addWidget(self.case_check)

        btn_row = QHBoxLayout()
        for label, slot in [
            ("Find Next",    self.find_next),
            ("Replace",      self.replace_one),
            ("Replace All",  self.replace_all),
            ("Close",        self.close),
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(slot)
            btn_row.addWidget(btn)
        layout.addLayout(btn_row)

        self.status_label = QLabel("")
        layout.addWidget(self.status_label)

    def _find_flags(self) -> QTextDocument.FindFlag:
        flags = QTextDocument.FindFlag(0)
        if self.case_check.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        return flags

    def find_next(self) -> bool:
        text = self.find_input.text()
        if not text:
            return False
        flags = self._find_flags()
        found = self.editor.find(text, flags)
        if not found:
            cursor = self.editor.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            self.editor.setTextCursor(cursor)
            found = self.editor.find(text, flags)
        self.status_label.setText("" if found else "Not found.")
        return found

    def replace_one(self):
        if self.editor.textCursor().hasSelection():
            self.editor.textCursor().insertText(self.replace_input.text())
        self.find_next()

    def replace_all(self):
        text    = self.find_input.text()
        replace = self.replace_input.text()
        if not text:
            return
        cursor = self.editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.Start)
        self.editor.setTextCursor(cursor)
        flags = self._find_flags()
        count = 0
        while self.editor.find(text, flags):
            self.editor.textCursor().insertText(replace)
            count += 1
        self.status_label.setText(f"Replaced {count} occurrence(s).")
