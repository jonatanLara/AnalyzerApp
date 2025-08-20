import csv
import sqlite3
from tkinter import filedialog, messagebox
import datetime
import pandas as pd

class Exportador:
    def __init__(self, datos):
        """
        datos: lista de diccionarios con la información del reporte
        Ejemplo:
        [
            {"Nombre": "Archivo1", "Tamaño": 1234, "Fecha": "2025-08-18"},
            {"Nombre": "Archivo2", "Tamaño": 4321, "Fecha": "2025-08-17"}
        ]
        """
        self.datos = datos

    def exportar_csv(self):
        ruta = filedialog.asksaveasfilename(title="Guardar CSV", initialfile=f"Analizador_de_Longitud_{datetime.datetime.now().strftime('%Y%m%d')}.csv", defaultextension=".csv", filetypes=[("Archivo CSV", "*.csv")])
        if not ruta:
            return

        try:
            with open(ruta, mode="w", newline="", encoding="utf-8") as archivo:
                escritor = csv.DictWriter(archivo, fieldnames=self.datos[0].keys())
                escritor.writeheader()
                escritor.writerows(self.datos)
            messagebox.showinfo("Éxito", f"Reporte exportado a CSV en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a CSV:\n{e}")

    def exportar_sqlite(self):
        ruta = filedialog.asksaveasfilename(title="Guardar SQLite", initialfile=f"Analizador_de_Longitud_{datetime.datetime.now().strftime('%Y%m%d')}.sqlite", defaultextension=".sqlite", filetypes=[("Base de datos SQLite", "*.sqlite")])
        if not ruta:
            return

        try:
            conn = sqlite3.connect(ruta)
            cursor = conn.cursor()

            # Crear tabla con base en las llaves del primer diccionario
            columnas = ", ".join([f"{col} TEXT" for col in self.datos[0].keys()])
            cursor.execute(f"CREATE TABLE IF NOT EXISTS reporte ({columnas})")

            # Insertar datos
            for fila in self.datos:
                placeholders = ", ".join("?" * len(fila))
                cursor.execute(
                    f"INSERT INTO reporte VALUES ({placeholders})",
                    tuple(fila.values())
                )

            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", f"Reporte exportado a SQLite en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a SQLite:\n{e}")


    def exportar_excel(self):
        #Exporta a Excel con nombre sugerido Analizador_de_Longitud_YYYYMMDD.xlsx
        hoy = datetime.datetime.now().strftime("%Y%m%d")
        ruta = filedialog.asksaveasfilename(
            title="Guardar reporte Excel",
            initialfile=f"Analizador_de_Longitud_{hoy}.xlsx",
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")]
        )
        if not ruta:
            return
        try:
            df = pd.DataFrame(self.datos)
            with pd.ExcelWriter(ruta, engine="xlsxwriter") as writer:
                df.to_excel(writer, index=False, sheet_name="Reporte")
            messagebox.showinfo("Éxito", f"Reporte exportado a Excel en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a Excel:\n{e}")
