# Empaquetado rápido (PyInstaller)

## Instalar
```bash
pip install -r requirements.txt
pip install pyinstaller
```

## Windows
```bash
pyinstaller --onefile --windowed --name RutaAnalyzer --icon assets/favicon.ico --add-data "assets\favicon.ico;assets" --add-data "assets\banner.png;assets" src/main.py
```

## macOS
Genera un `.icns` (opcional):
```bash
sips -s format icns assets/banner.png --out assets/app.icns
```

Empaqueta:
```bash
pyinstaller --onefile --windowed   --name RutaAnalyzer   --icon assets/app.icns   --add-data "assets/banner.png:assets"   --add-data "assets/favicon.ico:assets"   src/main.py
```
