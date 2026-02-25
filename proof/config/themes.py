# proof/config/themes.py - Theme definitions for PROOF

from dataclasses import dataclass
from PyQt6.QtWidgets import QApplication


@dataclass
class Theme:
    name: str
    background: str
    foreground: str
    line_number_bg: str
    line_number_fg: str
    selection_bg: str
    keyword: str           # built-in control: if, is, =, \+, etc.
    atom: str              # lowercase atoms (facts, functors)
    variable: str          # uppercase/underscore variables
    string: str            # double-quoted strings
    comment: str           # % line comments, /* */ block comments
    number: str            # numeric literals
    functor: str           # functor heads in clauses
    operator: str          # :- --> ; | , \+ -> = etc.
    cut: str               # ! (cut)
    app_background: str
    app_foreground: str
    widget_background: str
    border: str
    button_background: str
    button_foreground: str
    highlight: str
    tab_background: str


DARK_THEME = Theme(
    name="dark",
    background="#1e1e1e",
    foreground="#d4d4d4",
    line_number_bg="#252526",
    line_number_fg="#858585",
    selection_bg="#264f78",
    keyword="#569cd6",       # control keywords
    atom="#ce9178",          # atoms — warm orange
    variable="#4ec9b0",      # variables — teal
    string="#6a9955",        # strings — muted green
    comment="#6a9955",       # comments — same green
    number="#b5cea8",        # numbers — light green
    functor="#dcdcaa",       # functor heads — yellow
    operator="#d4d4d4",      # operators — plain
    cut="#f44747",           # cut (!) — red
    app_background="#1e1e1e",
    app_foreground="#d4d4d4",
    widget_background="#252526",
    border="#3c3c3c",
    button_background="#3a3d41",
    button_foreground="#cccccc",
    highlight="#569cd6",
    tab_background="#2d2d2d",
)

LIGHT_THEME = Theme(
    name="light",
    background="#ffffff",
    foreground="#1e1e1e",
    line_number_bg="#f3f3f3",
    line_number_fg="#6e6e6e",
    selection_bg="#add6ff",
    keyword="#0000ff",
    atom="#a31515",
    variable="#267f99",
    string="#008000",
    comment="#008000",
    number="#098658",
    functor="#795e26",
    operator="#000000",
    cut="#d7221f",
    app_background="#f5f5f5",
    app_foreground="#1e1e1e",
    widget_background="#ffffff",
    border="#cccccc",
    button_background="#e8e8e8",
    button_foreground="#1e1e1e",
    highlight="#0078d4",
    tab_background="#ececec",
)


def get_theme(name: str | None) -> Theme:
    if name == "light":
        return LIGHT_THEME
    return DARK_THEME


def apply_theme_to_app(app: QApplication, theme: Theme) -> None:
    if app is None:
        return
    app.setStyleSheet(f"""
        QMainWindow, QDialog, QWidget {{
            background-color: {theme.app_background};
            color: {theme.app_foreground};
        }}
        QMenuBar {{
            background-color: {theme.widget_background};
            color: {theme.app_foreground};
        }}
        QMenuBar::item:selected {{ background-color: {theme.highlight}; color: white; }}
        QMenu {{ background-color: {theme.widget_background}; color: {theme.app_foreground};
                 border: 1px solid {theme.border}; }}
        QMenu::item:selected {{ background-color: {theme.highlight}; color: white; }}
        QToolBar {{
            background-color: {theme.widget_background};
            border-bottom: 1px solid {theme.border};
        }}
        QStatusBar {{
            background-color: {theme.widget_background};
            color: {theme.app_foreground};
        }}
        QTabWidget::pane {{ border: 1px solid {theme.border}; }}
        QTabBar::tab {{
            background-color: {theme.tab_background};
            color: {theme.app_foreground};
            padding: 5px 10px;
            border: 1px solid {theme.border};
        }}
        QTabBar::tab:selected {{ background-color: {theme.background}; }}
        QTreeView, QListView {{
            background-color: {theme.widget_background};
            color: {theme.app_foreground};
            border: none;
        }}
        QTreeView::item:selected {{ background-color: {theme.highlight}; color: white; }}
        QSplitter::handle {{ background-color: {theme.border}; }}
        QPushButton {{
            background-color: {theme.button_background};
            color: {theme.button_foreground};
            border: 1px solid {theme.border};
            padding: 4px 12px;
            border-radius: 3px;
        }}
        QPushButton:hover {{ background-color: {theme.highlight}; color: white; }}
        QLineEdit, QTextEdit, QPlainTextEdit {{
            background-color: {theme.background};
            color: {theme.foreground};
            border: 1px solid {theme.border};
        }}
        QScrollBar:vertical {{
            background: {theme.widget_background};
            width: 12px;
        }}
        QScrollBar::handle:vertical {{
            background: {theme.border};
            min-height: 20px;
            border-radius: 4px;
        }}
        QScrollBar:horizontal {{
            background: {theme.widget_background};
            height: 12px;
        }}
        QScrollBar::handle:horizontal {{
            background: {theme.border};
            min-width: 20px;
            border-radius: 4px;
        }}
        QLabel {{ color: {theme.app_foreground}; }}
        QCheckBox, QRadioButton {{ color: {theme.app_foreground}; }}
        QComboBox {{
            background-color: {theme.widget_background};
            color: {theme.app_foreground};
            border: 1px solid {theme.border};
        }}
    """)
