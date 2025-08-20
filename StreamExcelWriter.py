class StreamExcelWriter:
    """
    Abstracción para escritura en streaming:
    - Si hay openpyxl: usa Workbook(write_only=True)
    - Si no, intenta XlsxWriter con constant_memory
    """
    def __init__(self, path_salida: str):
        self.path = path_salida
        self.backend = None
        self._wb = None
        self._ws = {}
        self._row_idx = {}
        self._xlsxwriter_workbook = None  # referencia para cierre
        self._init_backend()

    def _init_backend(self):
        # Preferir openpyxl write_only (streaming real)
        try:
            import openpyxl
            from openpyxl import Workbook
            self.backend = "openpyxl"
            self._wb = Workbook(write_only=True)
            return
        except Exception:
            pass

        # Fallback a XlsxWriter con constant_memory
        try:
            import xlsxwriter  # noqa: F401
            from xlsxwriter import Workbook as XWWorkbook
            self.backend = "xlsxwriter"
            # constant_memory ayuda a reducir uso de RAM
            self._xlsxwriter_workbook = XWWorkbook(self.path, {'constant_memory': True})
            return
        except Exception:
            raise RuntimeError(
                "No se encontró un motor Excel válido. Instala 'openpyxl' o 'XlsxWriter'."
            )

    def add_sheet(self, name: str, headers: list[str]):
        if self.backend == "openpyxl":
            ws = self._wb.create_sheet(title=name)
            ws.append(headers)
            self._ws[name] = ws
        else:
            # xlsxwriter
            ws = self._xlsxwriter_workbook.add_worksheet(name)
            # Escribir encabezados
            for col, val in enumerate(headers):
                ws.write(0, col, val)
            self._ws[name] = ws
            self._row_idx[name] = 1  # próxima fila libre (0 fue headers)

    def append_row(self, sheet: str, row_vals: list):
        if sheet not in self._ws:
            raise KeyError(f"Hoja '{sheet}' no creada")
        if self.backend == "openpyxl":
            self._ws[sheet].append(row_vals)
        else:
            ws = self._ws[sheet]
            r = self._row_idx[sheet]
            for c, v in enumerate(row_vals):
                ws.write(r, c, v)
            self._row_idx[sheet] += 1

    def save(self):
        if self.backend == "openpyxl":
            self._wb.save(self.path)
        else:
            self._xlsxwriter_workbook.close()