Crear el ejecutable:
```bash
pyinstaller --onefile --windowed main.py
```

--onefile → genera un solo .exe.

--windowed → evita abrir consola negra extra (útil para apps Tkinter).

El .exe se generará en la carpeta:
```bash
dist/main.exe
```

(Opcional) Personalizar icono:
```bash
pyinstaller --onefile --windowed --icon=="D:\Documentos\@Python\longitud_ruta\icono.ico" main.py
```

```bash
pyinstaller --onefile --windowed --icon=favicon.ico --add-data "favicon.ico;." main.py
```