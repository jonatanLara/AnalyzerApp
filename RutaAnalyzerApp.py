import os
import sys
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, scrolledtext, Menu, Label, Toplevel,  Button
from PIL import Image, ImageTk
import webbrowser
import StreamExcelWriter
import Exportador
from export_csv import CSVExporter
from export_sqlite import SQLiteExporter

class RutaAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Analizador de Longitud de Rutas")
        self.root.iconbitmap(self.resource_path("favicon.ico"))
        # Estado
        self.longitud_max = tk.IntVar(value=260)
        self.carpeta = ""
        self.cancelar = False

        # Contadores
        self.c_total = 0
        self.c_ok = 0
        self.c_excede = 0
        self.c_invalidos = 0
        
        self.datos = [
            {"Nombre": "Archivo1", "Tamaño": 1234, "Fecha": "2025-08-18"},
            {"Nombre": "Archivo2", "Tamaño": 4321, "Fecha": "2025-08-17"}
        ]

        self._build_ui()
        self.crear_menu()
        
    def crear_menu(self):
        menubar = Menu(self.root)

        # Menú Ayuda
        ayuda_menu = tk.Menu(menubar, tearoff=0)
        ayuda_menu.add_command(label="Tutorial", command=self.mostrar_tutorial)
        ayuda_menu.add_command(label="Acerca de", command=self.mostrar_acerca_de)
        menubar.add_cascade(label="Ayuda", menu=ayuda_menu)

        # Menú Exportar
        exportar_menu = tk.Menu(menubar, tearoff=0)
        exportar_menu.add_command(label="Exportar a Excel (default)", command=self.exportar_excel)
        exportar_menu.add_command(label="Exportar a CSV", command=self.exportar_csv)
        exportar_menu.add_command(label="Exportar a SQLite", command=self.exportar_sqlite)
        menubar.add_cascade(label="Exportar", menu=exportar_menu)

        self.root.config(menu=menubar)

    def mostrar_tutorial(self):
        ventana_tutorial = Toplevel(self.root)
        ventana_tutorial.title("Tutorial de Uso")
        ventana_tutorial.resizable(True, True)
        try:
            ventana_tutorial.iconbitmap(self.resource_path("favicon.ico"))
        except Exception:
            pass

        frm = ttk.Frame(ventana_tutorial, padding=10)
        frm.pack(fill="both", expand=True)

        texto = scrolledtext.ScrolledText(frm, wrap=tk.WORD, font=("Arial", 11), width=70, height=20)
        texto.pack(expand=True, fill="both")

        tutorial =  r"""
        📘 Tutorial de uso

        1) Seleccione la carpeta a analizar.
        2) Configure la longitud máxima permitida (por defecto 260).
        3) Inicie el análisis y espere a que finalice.
        4) Revise el resumen y utilice el menú Exportar para guardar el reporte:
           - Excel (default)
           - CSV
           - SQLite

        Consejos:
        • Evite rutas con más de 260 caracteres en Windows/FTP.
        • Evite caracteres no permitidos: \ / : * ? \" < > |
        • Mantenga estructuras de carpetas poco profundas.
         """

        texto.insert(tk.END, tutorial.strip())
        texto.configure(state="disabled")


    def mostrar_acerca_de(self):
        ventana_about = Toplevel(self.root)
        ventana_about.title("Acerca de la aplicación")
        ventana_about.resizable(False, False)
        try:
            ventana_about.iconbitmap(self.resource_path("favicon.ico"))
        except Exception:
            pass

        cont = ttk.Frame(ventana_about, padding=10)
        cont.pack(fill="both", expand=True)

        # Cargar imagen (banner.png o header_3.png)
        img_path = None
        for cand in ["header_3.png", "banner.png"]:
            pth = self.resource_path(cand)
            if os.path.exists(pth):
                img_path = pth
                break

        if img_path:
            try:
                img = Image.open(img_path)
                # Redimensionar para que quepa (ancho máx 460)
                w, h = img.size
                max_w = 460
                if w > max_w:
                    ratio = max_w / float(w)
                    img = img.resize((int(w*ratio), int(h*ratio)), Image.Resampling.LANCZOS)
                img_tk = ImageTk.PhotoImage(img)
                lbl_img = ttk.Label(cont, image=img_tk)
                lbl_img.image = img_tk
                lbl_img.pack(pady=(0,10))
            except Exception:
                ttk.Label(cont, text="(No se pudo cargar la imagen)").pack()

        texto = (
            "Comparto este aporte con la esperanza de que pueda ser de utilidad. Siéntete libre de usarlo, mejorarlo o compartirlo. Recordemos que la fortaleza del código abierto está en sumar esfuerzos \n\n"
            "AnalyzerApp\n\n"
            "Desarrollado por:\n"
            "Jonatan Jair Lara Ortiz\n"
            "Subdirector del área de sistemas\n\n"
            "Repositorio en GitHub:"
        )
        ttk.Label(cont, text=texto, justify="center", wraplength=480).pack(pady=5)

        link = ttk.Label(cont, text="https://github.com/jonatanLara/AnalyzerApp", foreground="blue", cursor="hand2")
        link.pack()
        link.bind("<Button-1>", lambda e: webbrowser.open_new("https://github.com/jonatanLara/AnalyzerApp"))

        ttk.Button(cont, text="Cerrar", command=ventana_about.destroy).pack(pady=10, anchor="center")

    def resource_path(self, relative_path):
        """Obtiene la ruta absoluta del recurso, incluso dentro de un .exe PyInstaller"""
        try:
            # PyInstaller crea una carpeta temporal _MEIPASS
            base_path = sys._MEIPASS
        except AttributeError:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)
    

    def _build_ui(self):
        frame = tk.Frame(self.root, padx=20, pady=20)
        frame.pack()

        # Carpeta
        tk.Label(frame, text="Carpeta a analizar:").grid(row=0, column=0, sticky="w")
        self.entry_carpeta = tk.Entry(frame, width=70, state="readonly")
        self.entry_carpeta.grid(row=1, column=0, padx=5, pady=5, columnspan=2, sticky="we")
        tk.Button(frame, text="Seleccionar carpeta", command=self._seleccionar_carpeta).grid(row=1, column=2, padx=5)

        # Límite
        tk.Label(frame, text="Límite de caracteres:").grid(row=2, column=0, sticky="w", pady=5)
        tk.Entry(frame, textvariable=self.longitud_max, width=10).grid(row=2, column=1, sticky="w", pady=5)

        # Progreso
        self.progress = ttk.Progressbar(frame, orient="horizontal", mode="determinate", length=500)
        self.progress.grid(row=3, column=0, columnspan=3, pady=10, sticky="we")

        self.label_estado = tk.Label(frame, text="Esperando…")
        self.label_estado.grid(row=4, column=0, columnspan=3, sticky="w")

        # Botones
        btns = tk.Frame(frame)
        btns.grid(row=5, column=0, columnspan=3, pady=12)
        tk.Button(btns, text="Analizar y Exportar (Excel)", command=self._analizar_y_exportar, padx=15, pady=8).pack(side="left", padx=6)
        tk.Button(btns, text="Cancelar", command=self._detener, padx=15, pady=8).pack(side="left", padx=6)
        

    def _seleccionar_carpeta(self):
        carpeta = filedialog.askdirectory(title="Selecciona la carpeta a analizar")
        if carpeta:
            self.carpeta = carpeta
            self.entry_carpeta.config(state="normal")
            self.entry_carpeta.delete(0, tk.END)
            self.entry_carpeta.insert(0, carpeta)
            self.entry_carpeta.config(state="readonly")

    def _detener(self):
        self.cancelar = True
        self.label_estado.config(text="Cancelando...")

    def _contar_archivos(self, carpeta: str) -> int:
        total = 0
        for _, _, files in os.walk(carpeta):
            total += len(files)
        return total

    def _analizar_y_exportar(self):
        if not self.carpeta:
            messagebox.showwarning("Advertencia", "Selecciona una carpeta primero.")
            return

        limite = self.longitud_max.get()
        caracteres_prohibidos = set('\\/:*?"<>|')

        # 1) Conteo previo
        total_archivos = self._contar_archivos(self.carpeta)
        if total_archivos == 0:
            messagebox.showinfo("Resultado", "La carpeta seleccionada no contiene archivos.")
            return

        self.progress["maximum"] = total_archivos
        self.progress["value"] = 0
        self.cancelar = False
        self.c_total = self.c_ok = self.c_excede = self.c_invalidos = 0

        # 2) Selección nombre salida (sugerido)
        fecha = datetime.date.today().strftime("%Y-%m-%d")
        nombre_sugerido = f"Analizador_Longitud_{fecha}.xlsx"
        path_salida = filedialog.asksaveasfilename(
            initialfile=nombre_sugerido,
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Guardar informe como"
        )
        if not path_salida:
            return

        # 3) Preparar escritor streaming
        try:
            writer = StreamExcelWriter.StreamExcelWriter(path_salida)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el escritor de Excel:\n{e}")
            return

        # Hojas y encabezados
        writer.add_sheet("OK", ["Ruta", "Longitud", "Motivo"])
        writer.add_sheet("Excede", ["Ruta", "Longitud", "Motivo"])
        writer.add_sheet("Invalidos", ["Ruta", "Longitud", "Motivo"])
        # Resumen se escribe al final (después de conocer los totales)

        # 4) Recorrido + escritura en streaming (fila a fila)
        procesados = 0
        try:
            for root_dir, _, files in os.walk(self.carpeta):
                for nombre in files:
                    if self.cancelar:
                        self.label_estado.config(text="Análisis cancelado por el usuario.")
                        # Guardar al menos un resumen parcial
                        self._escribir_resumen(writer, limite, parcial=True)
                        writer.save()
                        messagebox.showinfo("Cancelado", "El análisis fue cancelado. Se guardó un resumen parcial.")
                        return

                    ruta_completa = os.path.join(root_dir, nombre)
                    longitud = len(ruta_completa)
                    self.c_total += 1

                    # Validar nombre
                    if any((c in caracteres_prohibidos) for c in nombre):
                        writer.append_row("Invalidos", [ruta_completa, longitud, "Caracteres no permitidos"])
                        self.c_invalidos += 1
                    elif longitud > limite:
                        writer.append_row("Excede", [ruta_completa, longitud, f"Excede {limite}"])
                        self.c_excede += 1
                    else:
                        writer.append_row("OK", [ruta_completa, longitud, "OK"])
                        self.c_ok += 1

                    # Progreso UI
                    procesados += 1
                    if (procesados % 200) == 0 or procesados == total_archivos:
                        self.progress["value"] = procesados
                        self.label_estado.config(text=f"Analizando {procesados}/{total_archivos} archivos…")
                        self.root.update_idletasks()
        except Exception as e:
            # En caso de error durante el recorrido, intentar guardar resumen
            try:
                self._escribir_resumen(writer, limite, parcial=True, error=str(e))
                writer.save()
            finally:
                messagebox.showerror("Error", f"Ocurrió un error durante el análisis:\n{e}")
            return

        # 5) Escribir hoja de Resumen y guardar
        self._escribir_resumen(writer, limite)
        try:
            writer.save()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo Excel:\n{e}")
            return

        self.progress["value"] = total_archivos
        self.label_estado.config(text="Análisis completado.")
        messagebox.showinfo("Listo", f"Informe guardado en:\n{path_salida}")

    def _escribir_resumen(self, writer: StreamExcelWriter, limite: int, parcial: bool=False, error: str|None=None):
        # Crear la hoja de resumen al final: como estamos en streaming,
        # simplemente añadimos una hoja extra con los totales actuales.
        titulo = "Resumen (Parcial)" if parcial else "Resumen"
        writer.add_sheet(titulo, ["Carpeta analizada",
                                  "Fecha análisis",
                                  "Límite usado",
                                  "Total archivos",
                                  "Correctos",
                                  "Exceden límite",
                                  "Nombres inválidos",
                                  "Estado",
                                  "Detalle error"])
        estado = "Cancelado" if parcial else "Completo"
        detalle = (error or "")
        writer.append_row(
            titulo,
            [
                self.carpeta,
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                limite,
                self.c_total,
                self.c_ok,
                self.c_excede,
                self.c_invalidos,
                estado,
                detalle
            ]
        )

    def exportar_csv(self):
        if self.datos:  # los datos del análisis real
            CSVExporter(self.datos).exportar()
        else:
            messagebox.showwarning("Exportar CSV", "Primero analiza una carpeta.")

    def exportar_sqlite(self):
        if self.datos:
            SQLiteExporter(self.datos).exportar()
        else:
            messagebox.showwarning("Exportar SQLite", "Primero analiza una carpeta.")

    def exportar_excel(self):
        #Exporta self.datos a Excel usando nombre sugerido Analizador_de_Longitud_YYYYMMDD.xlsx\"\"\"
        try:
            import pandas as pd
        except Exception as e:
            messagebox.showerror("Dependencia faltante", "Se requiere 'pandas' para exportar a Excel.\nInstala con: pip install pandas xlsxwriter")
            return

        if not hasattr(self, "datos") or not self.datos:
            messagebox.showwarning("Aviso", "No hay datos para exportar.")
            return

        hoy = datetime.datetime.now().strftime("%Y%m%d")
        sugerido = f"Analizador_de_Longitud_{hoy}.xlsx"
        ruta = filedialog.asksaveasfilename(
            title="Guardar reporte Excel",
            initialfile=sugerido,
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")]
        )
        if not ruta:
            return

        try:
            df = pd.DataFrame(self.datos)
            # usar xlsxwriter si está disponible para mejor compatibilidad
            with pd.ExcelWriter(ruta, engine="xlsxwriter") as writer:
                df.to_excel(writer, index=False, sheet_name="Reporte")
            messagebox.showinfo("Éxito", f"Reporte exportado a Excel en:\n{ruta}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar a Excel:\\n{e}")
