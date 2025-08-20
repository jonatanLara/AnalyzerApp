import csv
from tkinter import filedialog, messagebox

class CSVExporter:
    def __init__(self, datos):
        self.datos = datos  # recibe la lista real de diccionarios

    def exportar(self):
        if not self.datos:
            messagebox.showwarning("Exportar CSV", "No hay datos para exportar.")
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Guardar como CSV"
        )
        if not ruta:
            return

        try:
            with open(ruta, mode="w", newline="", encoding="utf-8") as archivo:
                writer = csv.DictWriter(archivo, fieldnames=self.datos[0].keys())
                writer.writeheader()
                writer.writerows(self.datos)
            messagebox.showinfo("Exportar CSV", f"Datos exportados correctamente a {ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a CSV: {e}")