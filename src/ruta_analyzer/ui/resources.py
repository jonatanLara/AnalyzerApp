# src/ruta_analyzer/ui/resources.py
from __future__ import annotations
import sys
from pathlib import Path

def resource_path(relative: str) -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / relative
    return Path(__file__).resolve().parents[2] / relative

def get_icon_ico() -> Path:
    return resource_path("assets/favicon.ico")

def get_banner_png() -> Path:
    return resource_path("assets/banner.png")
