# src/ruta_analyzer/exporters/csv_exporter.py
from __future__ import annotations
import csv
from typing import Iterable, Dict, Any, Sequence, Union, Mapping, IO

DEFAULT_FIELDS: Sequence[str] = (
    "root","path","relative_path","kind","length","over_limit","over_by",
    "component_max_len","component_over_255","name_length",
    "size_bytes","modified"
)

def export_csv(rows: Iterable[Mapping[str, Any]], outfile: Union[str, IO], fields: Sequence[str] = DEFAULT_FIELDS, encoding: str = "utf-8-sig") -> None:
    need_close = False
    f = outfile
    if isinstance(outfile, str):
        f = open(outfile, "w", newline="", encoding=encoding)
        need_close = True
    try:
        writer = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    finally:
        if need_close and f:
            f.close()
