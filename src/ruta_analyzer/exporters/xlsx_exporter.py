# src/ruta_analyzer/exporters/xlsx_exporter.py
from __future__ import annotations
from typing import Iterable, Mapping, Any, Sequence
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from openpyxl.worksheet.worksheet import Worksheet

DEFAULT_FIELDS: Sequence[str] = (
    "root","path","relative_path","kind","length","over_limit","over_by",
    "component_max_len","component_over_255","name_length",
    "size_bytes","modified"
)

def _autosize(ws: Worksheet) -> None:
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            val = cell.value
            ln = len(str(val)) if val is not None else 0
            if ln > max_len:
                max_len = ln
        ws.column_dimensions[col_letter].width = min(max_len + 2, 80)

def export_xlsx(rows: Iterable[Mapping[str, Any]], outfile: str, fields: Sequence[str] = DEFAULT_FIELDS) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Reporte"

    header_font = Font(bold=True)
    ws.append(list(fields))
    for cell in ws[1]:
        cell.font = header_font
        cell.alignment = Alignment(vertical="center")
    ws.freeze_panes = "A2"

    for row in rows:
        ws.append([row.get(k, "") for k in fields])

    _autosize(ws)
    wb.save(outfile)
