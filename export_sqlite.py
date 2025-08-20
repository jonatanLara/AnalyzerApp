import sqlite3
from tkinter import filedialog, messagebox

class SQLiteExporter:
    def __init__(self, datos):
        self.datos = datos  # recibe la lista real de diccionarios

    def exportar(self):
        if not self.datos:
            messagebox.showwarning("Exportar SQLite", "No hay datos para exportar.")
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".sqlite",
            filetypes=[("SQLite DB", "*.sqlite")],
            title="Guardar como SQLite"
        )
        if not ruta:
            return

        try:
            conn = sqlite3.connect(ruta)
            cursor = conn.cursor()

            # Usamos claves dinámicas (según las columnas que genere el analizador)
            columnas = ", ".join([f"'{k}' TEXT" for k in self.datos[0].keys()])
            cursor.execute(f"CREATE TABLE IF NOT EXISTS analisis ({columnas})")

            placeholders = ", ".join(["?"] * len(self.datos[0]))
            cursor.executemany(
                f"INSERT INTO analisis VALUES ({placeholders})",
                [tuple(item.values()) for item in self.datos]
            )

            conn.commit()
            conn.close()
            messagebox.showinfo("Exportar SQLite", f"Datos exportados correctamente a {ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a SQLite: {e}")