# src/ruta_analyzer/ui/app.py
from __future__ import annotations
import os
import threading
import webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, Toplevel
from typing import List, Dict, Any

from ..scanner import scan, MAX_PATH_LIMIT
from ..exporters.csv_exporter import export_csv
from ..exporters.xlsx_exporter import export_xlsx
from .resources import get_icon_ico, get_banner_png

try:
    from PIL import Image, ImageTk
except Exception:
    Image = None
    ImageTk = None

APP_TITLE = "Analizador de Longitud de Rutas"

class RutaAnalyzerApp(ttk.Frame):
    def __init__(self, master: tk.Tk):
        super().__init__(master)
        self.master.title(APP_TITLE)
        self.pack(fill="both", expand=True)
        self._rows: List[Dict[str, Any]] = []
        self._only_over = tk.BooleanVar(value=False)
        self._limit = tk.IntVar(value=MAX_PATH_LIMIT)
        self._root_path = tk.StringVar(value="")
        self._build_icon()
        self._build_ui()

    def _build_icon(self):
        try:
            ico = get_icon_ico()
            if os.name == "nt" and ico.exists():
                self.master.iconbitmap(ico)
            else:
                if Image and ImageTk:
                    b = get_banner_png()
                    img_path = b if b.exists() else ico
                    if img_path.exists():
                        im = Image.open(img_path)
                        ph = ImageTk.PhotoImage(im.resize((64,64)))
                        self.master.iconphoto(True, ph)
        except Exception:
            pass

    def _build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=10)

        ttk.Label(top, text="Carpeta raíz:").pack(side="left")
        entry = ttk.Entry(top, textvariable=self._root_path, width=60)
        entry.pack(side="left", padx=6)
        ttk.Button(top, text="Buscar…", command=self._choose_folder).pack(side="left")
        ttk.Label(top, text="Límite:").pack(side="left", padx=(12,0))
        sp = ttk.Spinbox(top, from_=100, to=1000, textvariable=self._limit, width=6)
        sp.pack(side="left", padx=4)
        ttk.Checkbutton(top, text="Solo > límite", variable=self._only_over, command=self._refresh_table).pack(side="left", padx=(12,0))
        self._scan_btn = ttk.Button(top, text="Escanear", command=self._scan_async)
        self._scan_btn.pack(side="right")

        self._progress = ttk.Progressbar(self, mode="indeterminate")
        self._progress.pack(fill="x", padx=10, pady=(0,10))

        cols = ("relative_path","kind","length","over_by")
        self._tree = ttk.Treeview(self, columns=cols, show="headings", height=18)
        self._tree.heading("relative_path", text="Ruta relativa")
        self._tree.heading("kind", text="Tipo")
        self._tree.heading("length", text="Longitud")
        self._tree.heading("over_by", text="Excede por")
        self._tree.column("relative_path", width=500, anchor="w")
        self._tree.column("kind", width=80, anchor="center")
        self._tree.column("length", width=100, anchor="center")
        self._tree.column("over_by", width=100, anchor="center")
        self._tree.pack(fill="both", expand=True, padx=10, pady=10)

        bottom = ttk.Frame(self)
        bottom.pack(fill="x", padx=10, pady=(0,10))
        ttk.Button(bottom, text="Exportar CSV", command=self._export_csv).pack(side="left")
        ttk.Button(bottom, text="Exportar Excel", command=self._export_xlsx).pack(side="left", padx=(6,0))
        ttk.Button(bottom, text="Acerca de…", command=self._about).pack(side="right")

        self._status = ttk.Label(self, anchor="w")
        self._status.pack(fill="x", padx=10, pady=(0,8))
        self._set_status("Listo. Selecciona una carpeta y presiona Escanear.")

    def _set_status(self, text: str):
        self._status.config(text=text)

    def _choose_folder(self):
        path = filedialog.askdirectory(title="Selecciona la carpeta raíz")
        if path:
            self._root_path.set(path)

    def _scan_async(self):
        if not self._root_path.get():
            messagebox.showwarning("Falta carpeta", "Selecciona una carpeta raíz primero.")
            return
        self._scan_btn.config(state="disabled")
        self._progress.start(12)
        t = threading.Thread(target=self._scan, daemon=True)
        t.start()

    def _scan(self):
        try:
            rows = scan(self._root_path.get(), limit=int(self._limit.get()))
            self._rows = [r.to_row() for r in rows]
            self.master.after(0, self._refresh_table)
        except Exception as e:
            self.master.after(0, lambda: messagebox.showerror("Error", f"No se pudo escanear:\n{e}"))
        finally:
            self.master.after(0, lambda: (self._progress.stop(), self._scan_btn.config(state="normal")))

    def _refresh_table(self):
        self._tree.delete(*self._tree.get_children())
        show = self._rows
        if self._only_over.get():
            show = [r for r in self._rows if r.get("over_limit")]
        for r in show:
            self._tree.insert("", "end", values=(r["relative_path"], r["kind"], r["length"], r["over_by"]))
        total = len(self._rows)
        over = sum(1 for r in self._rows if r.get("over_limit"))
        self._set_status(f"Elementos: {total} | Sobre límite: {over} | Límite actual: {self._limit.get()}")

    def _export_csv(self):
        if not self._rows:
            messagebox.showinfo("Sin datos", "Primero realiza un escaneo.")
            return
        path = filedialog.asksaveasfilename(title="Guardar CSV", defaultextension=".csv", filetypes=[("CSV","*.csv")], initialfile="reporte_rutas.csv")
        if not path: return
        try:
            export_csv(self._rows, path)
            messagebox.showinfo("Éxito", f"CSV exportado en:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar CSV:\n{e}")

    def _export_xlsx(self):
        if not self._rows:
            messagebox.showinfo("Sin datos", "Primero realiza un escaneo.")
            return
        path = filedialog.asksaveasfilename(title="Guardar Excel", defaultextension=".xlsx", filetypes=[("Excel","*.xlsx")], initialfile="reporte_rutas.xlsx")
        if not path: return
        try:
            export_xlsx(self._rows, path)
            messagebox.showinfo("Éxito", f"Excel exportado en:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar Excel:\n{e}")

    def _about(self):
        win = Toplevel(self)
        win.title("Acerca de")
        win.transient(self.master)
        win.resizable(False, False)
        frm = ttk.Frame(win, padding=12)
        frm.pack(fill="both", expand=True)
        if Image and ImageTk:
            try:
                b = get_banner_png()
                if b.exists():
                    img = Image.open(b)
                    ph = ImageTk.PhotoImage(img)
                    lbl = ttk.Label(frm, image=ph)
                    lbl.image = ph
                    lbl.pack(pady=(0,8))
            except Exception:
                pass
        ttk.Label(frm, text=APP_TITLE, font=("Segoe UI", 12, "bold")).pack()
        ttk.Label(frm, text="Herramienta para detectar rutas que exceden los límites de longitud.\nCompatibilidad: Windows/macOS.", justify="center").pack(pady=6)
        link = ttk.Label(frm, text="Repositorio (GitHub)", foreground="#2563eb", cursor="hand2")
        link.pack()
        def open_url(*_):
            webbrowser.open_new("https://github.com/jonatanLara")
        link.bind("<Button-1>", open_url)
        ttk.Button(frm, text="Cerrar", command=win.destroy).pack(pady=(10,0))

def main():
    root = tk.Tk()
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except Exception:
        pass
    app = RutaAnalyzerApp(root)
    root.minsize(800, 520)
    root.mainloop()

if __name__ == "__main__":
    main()
