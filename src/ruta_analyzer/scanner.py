# src/ruta_analyzer/scanner.py
from __future__ import annotations
import os
import sys
import datetime as _dt
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable, List, Dict, Any, Optional, Tuple

MAX_PATH_LIMIT = 260
MAX_COMPONENT_LIMIT = 255  # common per-segment limit on Windows

@dataclass
class PathRecord:
    root: str
    path: str
    relative_path: str
    kind: str  # "file" | "dir"
    length: int
    over_limit: bool
    over_by: int
    component_max_len: int
    component_over_255: bool
    name_length: int
    size_bytes: int
    modified: str

    def to_row(self) -> Dict[str, Any]:
        return asdict(self)

def _effective_length(p: Path) -> int:
    abs_str = str(p.resolve())
    return len(abs_str)

def _component_max(p: Path) -> Tuple[int, bool]:
    parts = [len(part) for part in p.parts if part not in (p.anchor,)]
    max_len = max(parts) if parts else 0
    return max_len, max_len > MAX_COMPONENT_LIMIT

def _modified_iso(p: Path) -> str:
    try:
        ts = p.stat().st_mtime
        return _dt.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return ""

def _size_bytes(p: Path) -> int:
    try:
        return p.stat().st_size if p.is_file() else 0
    except Exception:
        return 0

def scan(root: str | os.PathLike, limit: int = MAX_PATH_LIMIT) -> List[PathRecord]:
    root_path = Path(root).resolve()
    rows: List[PathRecord] = []

    def add_path(p: Path, kind: str):
        length = _effective_length(p)
        over = length > limit
        over_by = max(length - limit, 0)
        comp_max, comp_over = _component_max(p)
        rec = PathRecord(
            root=str(root_path),
            path=str(p),
            relative_path=str(p.relative_to(root_path)) if p != root_path else ".",
            kind=kind,
            length=length,
            over_limit=over,
            over_by=over_by,
            component_max_len=comp_max,
            component_over_255=comp_over,
            name_length=len(p.name),
            size_bytes=_size_bytes(p),
            modified=_modified_iso(p),
        )
        rows.append(rec)

    # Include root
    add_path(root_path, "dir")

    for dirpath, dirnames, filenames in os.walk(root_path, onerror=lambda e: None):
        d = Path(dirpath)
        for dirname in dirnames:
            add_path(d / dirname, "dir")
        for fname in filenames:
            add_path(d / fname, "file")

    return rows
