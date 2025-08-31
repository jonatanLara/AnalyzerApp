# Analizador de Longitud de Rutas (Windows/macOS)

Herramienta de escritorio (Tkinter) para **escanear una carpeta** y detectar rutas (archivos y directorios) que **exceden un límite de longitud** (por defecto 260 caracteres). Exporta resultados a **CSV** y **Excel (.xlsx)**.

## ✨ Características
- Escaneo recursivo de carpetas.
- Límite configurable (default 260).
- Filtro de elementos que superan el límite.
- Exportación a **CSV** (UTF‑8 con BOM) y **Excel** (openpyxl).
- Icono `.ico` en Windows y fallback a imagen en macOS.
- Paquete listo para PyInstaller (Windows y macOS).

## 📦 Requisitos
- Python 3.10+
- `pip install -r requirements.txt`

## ▶️ Uso en desarrollo
```bash
python -m venv .venv
# Activar venv (Windows)
.venv\Scripts\activate
# Activar venv (macOS/Linux)
source .venv/bin/activate

pip install -r requirements.txt
python src/main.py
```

## 📤 Exportar reportes
- **CSV:** Archivo `reporte_rutas.csv` con columnas: root, path, relative_path, kind, length, over_limit, over_by, component_max_len, component_over_255, name_length, size_bytes, modified.
- **Excel:** Hoja `Reporte` con las mismas columnas, encabezado congelado y auto‑ancho de columnas.

## 🖼 Icono y recursos
Coloca tus recursos en `assets/`:
- `assets/favicon.ico` (Windows).
- `assets/banner.png` (usado como icono de ventana en macOS/Linux y en “Acerca de…”).

> **PyInstaller** copiará estos recursos con `--add-data` (ver abajo).

## 🛠 Empaquetado con PyInstaller
> Asegúrate de tener `pyinstaller` instalado: `pip install pyinstaller`.

### Windows (.exe, ventana)
```bash
pyinstaller --onefile --windowed ^
  --name RutaAnalyzer ^
  --icon assets/favicon.ico ^
  --add-data "assets\favicon.ico;assets" ^
  --add-data "assets\banner.png;assets" ^
  src/main.py
```
El ejecutable quedará en `dist/RutaAnalyzer.exe`.

### macOS (.app, ventana)
> PyInstaller recomienda `.icns` como icono. Si no tienes uno, puedes omitir `--icon` (la app usará el icono de ventana por código). Para generar un `.icns`, en macOS:
```bash
# (desde un PNG cuadrado)
sips -s format icns assets/banner.png --out assets/app.icns
```
Luego:
```bash
pyinstaller --onefile --windowed   --name RutaAnalyzer   --icon assets/app.icns   --add-data "assets/banner.png:assets"   --add-data "assets/favicon.ico:assets"   src/main.py
```
El ejecutable quedará en `dist/RutaAnalyzer` y/o el bundle `.app` según configuración.

## 🧪 CLI mínima (opcional)
Puedes reusar el módulo `scanner` en tus scripts:
```python
from ruta_analyzer.scanner import scan
rows = scan("/ruta/a/carpeta", limit=260)
# rows es una lista de dataclasses convertibles a dict: [r.to_row() for r in rows]
```

## 🙌 Créditos
Desarrollado por Jonatan Jair Lara Ortiz. Refactor por ChatGPT (estructura modular, exportadores, UI mejorada).

## 📄 Licencia
MIT (ajústala si lo deseas).
