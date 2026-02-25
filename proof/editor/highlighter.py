# proof/editor/highlighter.py - Prolog syntax highlighter
#
# Prolog is CASE-SENSITIVE:
#   - Atoms      start with lowercase or are quoted: 'hello'  hello  []
#   - Variables  start with uppercase or _:          X  MyList  _Anon
#   - Functors   are atoms used with arguments:       foo(1,2)
#   - Operators  :- --> = \+ ; | , -> etc.
#   - Directives :- module(...).  :- use_module(...).

import re
from PyQt6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat
from proof.config.themes import Theme, DARK_THEME


def _fmt(color: str, bold: bool = False, italic: bool = False) -> QTextCharFormat:
    f = QTextCharFormat()
    f.setForeground(QColor(color))
    if bold:
        f.setFontWeight(QFont.Weight.Bold)
    if italic:
        f.setFontItalic(True)
    return f


# -- Rules are (pattern, format_key). All patterns are compiled once. --------
_RULE_PATTERNS: list[tuple[str, str]] = [
    # Numbers (before general atoms so 1.0 doesn't match as atom)
    (r"\b\d+\.?\d*\b",                         "number"),
    (r"0'[a-zA-Z]|0b[01]+|0o[0-7]+|0x[\da-fA-F]+", "number"),

    # Block comment /* ... */ (handled in highlightBlock via state machine)

    # Line comment % ...
    (r"%[^\n]*",                                "comment"),

    # Quoted atoms 'like this'  (may contain \' escapes)
    (r"'(?:[^'\\]|\\.)*'",                      "atom"),

    # Double-quoted strings  "like this"
    (r'"(?:[^"\\]|\\.)*"',                      "string"),

    # Variables: uppercase or _ first char, then word chars
    # NOTE: case-sensitive — no re.IGNORECASE
    (r"\b[_A-Z][a-zA-Z0-9_]*\b",               "variable"),

    # Built-in control keywords (exact, case-sensitive)
    (r"\b(?:is|mod|rem|div|rdiv|xor|not|"
     r"true|fail|false|halt|"
     r"assert|asserta|assertz|retract|retractall|"
     r"functor|arg|copy_term|"
     r"atom|number|integer|float|compound|callable|"
     r"var|nonvar|atomic|is_list|"
     r"write|writeln|read|nl|tab|"
     r"format|print|"
     r"findall|bagof|setof|aggregate_all|forall|"
     r"call|once|ignore|catch|throw|"
     r"succ|plus|between|"
     r"length|append|member|memberchk|last|"
     r"msort|sort|permutation|nth0|nth1|"
     r"maplist|include|exclude|foldl|"
     r"string_codes|string_chars|atom_codes|atom_chars|"
     r"atom_length|atom_concat|sub_atom|"
     r"number_codes|number_chars|char_code|"
     r"upcase_atom|downcase_atom|"
     r"open|close|read_term|write_term|"
     r"working_directory|absolute_file_name)\b",
     "keyword"),

    # Directive heads (special form: :- something.)
    # We highlight the term after :-  only for known directives
    (r"(?<=:-\s)(?:module|use_module|ensure_loaded|"
     r"dynamic|discontiguous|multifile|module_transparent|"
     r"meta_predicate|mode|det|semidet|nondet|"
     r"if|elif|else|endif|"
     r"op|set_prolog_flag)\b",
     "keyword"),

    # Operators
    (r":-|-->|->|\\\\+|\\/\\\\|\\\\/|=\\.\\.|=\\.\\.=|"
     r"@<|@>|@<=|@>=|\\==|\\=|==|=\\.\\.|\\+|"
     r"\\*\\*|\\+|-|\\*|\\/|\\^|#=|#<|#>|#=<|#>=|"
     r"::|:|\\.",
     "operator"),

    # Pure operators: single char / short sequences not caught above
    (r"[=<>!{}\\|]",                            "operator"),

    # Cut !
    (r"\b!\b|(?<![a-zA-Z0-9_])!(?![a-zA-Z0-9_(])", "cut"),

    # Unquoted atoms (lowercase first char)
    (r"\b[a-z][a-zA-Z0-9_]*\b",                "atom"),
]

# Block comment state
_STATE_NORMAL   = 0
_STATE_BLOCK_CM = 1


class PrologHighlighter(QSyntaxHighlighter):
    def __init__(self, document, theme: Theme = DARK_THEME):
        super().__init__(document)
        self.theme = theme
        self._compiled = []
        self._build_rules()
        self._comment_fmt = _fmt(theme.comment, italic=True)
        self._block_cm_fmt = _fmt(theme.comment, italic=True)

    def set_theme(self, theme: Theme):
        self.theme = theme
        self._build_rules()
        self._comment_fmt = _fmt(theme.comment, italic=True)
        self._block_cm_fmt = _fmt(theme.comment, italic=True)
        self.rehighlight()

    def _make_fmt(self, key: str) -> QTextCharFormat:
        mapping = {
            "number":   (self.theme.number,   False, False),
            "comment":  (self.theme.comment,  False, True),
            "atom":     (self.theme.atom,     False, False),
            "string":   (self.theme.string,   False, False),
            "variable": (self.theme.variable, True,  False),
            "keyword":  (self.theme.keyword,  True,  False),
            "operator": (self.theme.operator, False, False),
            "cut":      (self.theme.cut,      True,  False),
            "functor":  (self.theme.functor,  True,  False),
        }
        return _fmt(*mapping.get(key, (self.theme.foreground, False, False)))

    def _build_rules(self):
        self._compiled = [
            (re.compile(pat), self._make_fmt(key))
            for pat, key in _RULE_PATTERNS
        ]
        # Functor rule: atom immediately followed by '(' — highlight atom part
        self._functor_re = re.compile(r"\b[a-z][a-zA-Z0-9_]*(?=\s*\()")
        self._functor_fmt = self._make_fmt("functor")

    def highlightBlock(self, text: str):
        prev_state = self.previousBlockState()

        # ── Block comment state machine (/* ... */) ──────────────────────
        if prev_state == _STATE_BLOCK_CM:
            end = text.find("*/")
            if end == -1:
                self.setFormat(0, len(text), self._block_cm_fmt)
                self.setCurrentBlockState(_STATE_BLOCK_CM)
                return
            else:
                self.setFormat(0, end + 2, self._block_cm_fmt)
                # continue parsing after the closing */
                text = text[end + 2:]
                offset = end + 2
                self.setCurrentBlockState(_STATE_NORMAL)
        else:
            offset = 0
            self.setCurrentBlockState(_STATE_NORMAL)

        # Check for block comment opening in this line
        bc_start = text.find("/*")
        if bc_start != -1:
            # Everything before /* gets normal highlighting
            before = text[:bc_start]
            self._apply_rules(before, offset)
            bc_end = text.find("*/", bc_start + 2)
            if bc_end == -1:
                self.setFormat(offset + bc_start, len(text) - bc_start, self._block_cm_fmt)
                self.setCurrentBlockState(_STATE_BLOCK_CM)
            else:
                self.setFormat(offset + bc_start, bc_end + 2 - bc_start, self._block_cm_fmt)
            return

        # Normal line
        self._apply_rules(text, offset)

    def _apply_rules(self, text: str, offset: int):
        # Functors first (so atom rule doesn't steal the color)
        for m in self._functor_re.finditer(text):
            self.setFormat(offset + m.start(), m.end() - m.start(), self._functor_fmt)
        # All other rules
        for pattern, fmt in self._compiled:
            for m in pattern.finditer(text):
                self.setFormat(offset + m.start(), m.end() - m.start(), fmt)
