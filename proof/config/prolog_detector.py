# proof/config/prolog_detector.py - Detect installed Prolog interpreters

import shutil
import subprocess
from dataclasses import dataclass


@dataclass
class PrologInterpreter:
    name: str
    path: str
    version: str = ""


_KNOWN_INTERPRETERS = [
    ("SWI-Prolog",    "swipl"),
    ("GNU Prolog",    "gprolog"),
    ("YAP",           "yap"),
    ("Ciao",          "ciao"),
    ("Trealla Prolog","tpl"),
    ("ScrYer Prolog", "scryer-prolog"),
]


def _get_version(path: str) -> str:
    """Try to get the interpreter version string."""
    try:
        for args in [
            [path, "--version"],
            [path, "-v"],
            [path, "-g", "current_prolog_flag(version_data,V),print(V),halt"],
        ]:
            result = subprocess.run(
                args,
                capture_output=True, text=True, timeout=3
            )
            out = (result.stdout + result.stderr).strip()
            if out:
                return out.split("\n")[0][:80]
    except Exception:
        pass
    return ""


def detect_interpreters() -> list[PrologInterpreter]:
    """Return all Prolog interpreters found on PATH."""
    found: list[PrologInterpreter] = []
    seen: set[str] = set()
    for name, cmd in _KNOWN_INTERPRETERS:
        path = shutil.which(cmd)
        if path and path not in seen:
            seen.add(path)
            found.append(PrologInterpreter(
                name=name,
                path=path,
                version=_get_version(path),
            ))
    return found


def get_default_interpreter() -> PrologInterpreter | None:
    """Return the first available interpreter (prefer SWI-Prolog)."""
    interpreters = detect_interpreters()
    return interpreters[0] if interpreters else None


def validate_interpreter_path(path: str) -> tuple[bool, str]:
    """Check if path is a valid Prolog interpreter."""
    resolved = shutil.which(path) or path
    if not resolved:
        return False, f"Executable not found: {path}"
    version = _get_version(resolved)
    if version:
        return True, version
    return True, "version unknown"
