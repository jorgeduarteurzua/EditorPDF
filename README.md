# Editor de PDF

Aplicación de escritorio para Windows que permite abrir un PDF y editarlo: modificar textos, añadir texto nuevo, insertar imágenes, dibujar, resaltar y gestionar páginas. Todo se procesa en el equipo local, sin subir archivos a ningún servicio.

## Tecnologías

| Componente | Uso |
|---|---|
| [Python 3.10+](https://www.python.org/) | Lenguaje de la aplicación (probado con 3.14) |
| [PyMuPDF](https://pymupdf.readthedocs.io/) | Lectura, renderizado y edición del PDF (texto, imágenes, anotaciones, páginas) |
| [PySide6](https://doc.qt.io/qtforpython-6/) (Qt 6) | Interfaz gráfica: ventana, barra de herramientas y diálogos |
| `winreg` (librería estándar) | Localiza las fuentes instaladas en Windows para incrustarlas en el PDF |

## Instalación

1. Instala [Python](https://www.python.org/downloads/) 3.10 o superior y marca la opción "Add Python to PATH".
2. Abre una terminal en la carpeta del proyecto e instala las dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

3. Ejecuta la aplicación:

   ```powershell
   python main.py
   ```

   También puedes abrir un PDF directamente:

   ```powershell
   python main.py "C:\ruta\archivo.pdf"
   ```

## Cómo funciona

### Flujo básico

1. Abre un archivo con **Archivo > Abrir** (`Ctrl+O`).
2. Elige una herramienta en la barra y aplícala sobre la página.
3. Guarda con **Guardar** (`Ctrl+S`, sobrescribe el archivo) o **Guardar como…** (`Ctrl+Shift+S`, crea uno nuevo).

Un asterisco `*` en el título de la ventana indica cambios sin guardar. La aplicación pregunta antes de descartarlos.

### Herramientas

| Herramienta | Uso |
|---|---|
| **Seleccionar** | Modo de solo lectura, sin cambios |
| **Editar línea** | Clic sobre una línea de texto. Se abre un diálogo con el texto actual, y la fuente, el tamaño, el estilo y el color originales cuando se pueden leer del PDF |
| **Reemplazar selección** | Arrastra un rectángulo. Se borra todo lo que contiene y escribes el texto nuevo, que se ajusta al ancho del rectángulo |
| **Añadir texto** | Clic donde quieras escribir. Recuerda el último estilo usado |
| **Insertar imagen** | Arrastra el área y elige un archivo PNG, JPG, BMP, GIF o TIFF. Mantiene la proporción |
| **Rectángulo** | Arrastra para dibujar un rectángulo rojo |
| **Resaltar** | Arrastra sobre el texto para resaltarlo |

### Diálogo de texto

Permite elegir la fuente (cualquiera instalada en Windows), el tamaño, negrita, cursiva, subrayado y el color. Incluye una vista previa. Si la fuente existe en el equipo, se incrusta en el PDF para que se vea igual en otros equipos. Si no existe, se usa la fuente base del PDF más parecida (Helvetica, Times o Courier).

### Páginas

El menú **Página** permite rotar, eliminar e insertar una página en blanco. La barra incluye navegación entre páginas (`PgUp` / `PgDown`) y zoom (`Ctrl +` / `Ctrl -`).

### Deshacer

`Ctrl+Z` deshace hasta 30 cambios.

## Estructura del proyecto

```
EditorPDF/
├── main.py           # Interfaz gráfica (ventana, herramientas y diálogos)
├── pdf_ops.py        # Lógica de edición del PDF, sin dependencias de interfaz
├── fonts.py          # Búsqueda de fuentes instaladas en Windows
└── requirements.txt  # Dependencias
```

## Limitaciones

- El texto se edita por líneas completas. Si una línea mezcla estilos, se aplica el del primer fragmento.
- La fuente original de un PDF solo se conserva si está instalada en tu equipo. Si no, se propone una equivalente (por ejemplo, Helvetica pasa a Arial).
- Al borrar texto, el fondo se rellena con el color que hay junto al borde izquierdo del área. Funciona bien con fondos lisos, pero no sobre fotos o degradados.
- Los PDF escaneados (solo imagen) no tienen texto que editar. Haría falta OCR.
- Los PDF protegidos con contraseña no se pueden abrir.
- La búsqueda de fuentes usa el registro de Windows. En otros sistemas se usan solo las fuentes base del PDF.
