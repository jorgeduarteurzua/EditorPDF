# Manual de usuario - Editor de PDF

Este manual explica, paso a paso y con imágenes, cómo instalar y usar el Editor de PDF para modificar textos, insertar imágenes, dibujar, resaltar y gestionar páginas.

En las imágenes, las marcas numeradas de color magenta indican dónde hacer clic o qué mirar. El número de cada marca coincide con el número del paso.

## Contenido

1. [Instalación](#1-instalación)
2. [La ventana principal](#2-la-ventana-principal)
3. [Abrir y guardar archivos](#3-abrir-y-guardar-archivos)
4. [Moverse por el documento](#4-moverse-por-el-documento)
5. [Editar el texto de una línea](#5-editar-el-texto-de-una-línea)
6. [Reemplazar una zona de texto](#6-reemplazar-una-zona-de-texto)
7. [Añadir texto nuevo](#7-añadir-texto-nuevo)
8. [Insertar una imagen](#8-insertar-una-imagen)
9. [Dibujar un rectángulo y resaltar](#9-dibujar-un-rectángulo-y-resaltar)
10. [Gestión de páginas](#10-gestión-de-páginas)
11. [Deshacer](#11-deshacer)
12. [Atajos de teclado](#12-atajos-de-teclado)
13. [Consejos y solución de problemas](#13-consejos-y-solución-de-problemas)
14. [Acerca de](#14-acerca-de)

---

## 1. Instalación

1. Ejecuta `EditorPDF_Setup_1.0.0.exe`.
2. Si Windows muestra **"Windows protegió su PC"**, pulsa **Más información** y luego **Ejecutar de todas formas**. Aparece porque el instalador no tiene firma digital.
3. Sigue el asistente. Puedes elegir la carpeta de instalación y si quieres un acceso directo en el escritorio.
4. Al terminar, deja marcada la casilla **Abrir Editor de PDF**, o búscalo en el menú Inicio.

No necesitas instalar Python ni permisos de administrador. Para desinstalarlo, ve a **Configuración > Aplicaciones > Aplicaciones instaladas**, busca "Editor de PDF" y elige **Desinstalar**.

## 2. La ventana principal

Al abrir la aplicación verás esto:

![Ventana principal sin archivo](docs/img/01_ventana_inicial.png)

| N.º | Zona | Contenido |
|---|---|---|
| 1 | **Barra de menús** | Archivo, Editar, Página y Acerca de |
| 2 | **Barra de herramientas** | Abrir, Guardar, Deshacer, herramientas de edición, navegación de páginas y zoom |
| 3 | **Área central** | Aquí se muestra la página del PDF |
| 4 | **Barra de estado** | Indicaciones sobre la herramienta activa y mensajes de la aplicación |

Hasta que abras un archivo, casi todos los botones aparecen en gris porque están desactivados.

> **Nota:** el aspecto (colores claros u oscuros) depende del tema de tu Windows.

## 3. Abrir y guardar archivos

### Abrir un PDF

1. Pulsa **Abrir** en la barra de herramientas, o usa `Ctrl+O`.

   ![Botón Abrir](docs/img/02_boton_abrir.png)

2. En la ventana que aparece, elige el archivo `.pdf` y pulsa **Abrir**.

Cuando el archivo se abre, se muestra la primera página y se activan los botones:

![PDF abierto](docs/img/03_pdf_abierto.png)

| N.º | Elemento |
|---|---|
| 1 | **Guardar**, ya activo |
| 2 | Número de página actual y total de páginas |
| 3 | Botones de zoom |

Si el PDF está protegido con contraseña, la aplicación avisa y no lo abre.

### Guardar los cambios

| Opción | Atajo | Qué hace |
|---|---|---|
| **Guardar** | `Ctrl+S` | Sobrescribe el archivo abierto |
| **Guardar como…** (menú Archivo) | `Ctrl+Shift+S` | Crea un archivo nuevo. Propone el nombre original con el sufijo `_editado` |

**Recomendación:** usa **Guardar como…** la primera vez para no perder el original.

Un asterisco `*` junto al nombre en el título de la ventana indica que hay cambios sin guardar. Si intentas abrir otro archivo o cerrar la aplicación en ese estado, se pide confirmación antes de descartarlos.

## 4. Moverse por el documento

- **Página anterior / siguiente:** botones **◀ Anterior** y **Siguiente ▶**, o las teclas `Re Pág` y `Av Pág`.
- **Ir a una página:** escribe el número en el cuadro de la barra y pulsa `Enter`.
- **Zoom:** **Zoom +** (`Ctrl` y `+`) y **Zoom −** (`Ctrl` y `-`). Va del 30 % al 500 %.
- **Desplazamiento:** usa la rueda del ratón o la barra lateral cuando la página es más grande que la ventana.

## 5. Editar el texto de una línea

Sirve para corregir el texto de una sola línea, conservando su posición.

**Paso 1.** En la barra de herramientas, pulsa **Editar línea**. La barra de estado explica qué hacer.

![Herramienta Editar línea](docs/img/04_herramienta_editar_linea.png)

**Paso 2.** Haz clic sobre la línea de texto que quieres cambiar.

![Clic sobre la línea](docs/img/05_clic_sobre_linea.png)

**Paso 3.** Se abre el diálogo de texto, que ya trae el texto y el estilo originales de la línea. Modifica lo que necesites:

![Diálogo de texto](docs/img/06_dialogo_editar_linea.png)

| N.º | Control | Función |
|---|---|---|
| 1 | **Fuente** | Lista con las fuentes instaladas en tu Windows |
| 2 | **Tamaño** | Tamaño en puntos, de 4 a 300 |
| 3 | **Negrita / Cursiva / Subrayado** | Casillas de estilo, combinables |
| 4 | **Color** | Abre el selector de color. El botón muestra el color actual |
| 5 | **Área de texto** | Escribe aquí el contenido. Se muestra con la fuente, el tamaño, el estilo y el color elegidos |

**Paso 4.** Pulsa **OK**. La línea original se borra y se escribe la nueva en el mismo lugar:

![Resultado de editar la línea](docs/img/07_resultado_editar_linea.png)

> En este ejemplo se cambió el texto y se puso en negrita.

Si no hay texto en el punto donde hiciste clic, aparece un aviso en la barra de estado. Esto ocurre con los PDF escaneados.

### Sobre las fuentes

- Si la fuente elegida está instalada en tu equipo, se **incrusta en el PDF**. El texto se verá igual en cualquier otro equipo.
- Si no se encuentra, se usa la fuente base del PDF más parecida: Helvetica (sin serifa), Times (con serifa) o Courier (monoespaciada).
- Cuando una línea usa una fuente que no tienes, como Helvetica, el diálogo propone una equivalente, como Arial.
- Para que el tamaño de letra se vea igual al original, deja el valor que propone el diálogo.

## 6. Reemplazar una zona de texto

Sirve para cambiar un párrafo o varias líneas de una vez. Todo lo que está dentro del rectángulo se borra y se escribe el texto nuevo.

**Paso 1.** Pulsa **Reemplazar selección** en la barra de herramientas.

**Paso 2.** Arrastra el ratón sobre la página para dibujar un rectángulo que cubra el texto a cambiar. Mientras arrastras, se ve un recuadro azul.

![Rectángulo de selección](docs/img/08_reemplazar_seleccion_rectangulo.png)

> **Consejo:** empieza el rectángulo justo en el borde izquierdo del texto. El texto nuevo se escribe desde el borde izquierdo del rectángulo.

**Paso 3.** Al soltar el botón se abre el diálogo con el texto actual de esa zona. Edítalo o escribe uno nuevo, y ajusta fuente, tamaño y estilo si quieres.

![Diálogo de reemplazo](docs/img/09_dialogo_reemplazar_seleccion.png)

**Paso 4.** Pulsa **OK**. El texto nuevo se ajusta al ancho del rectángulo, con saltos de línea automáticos:

![Resultado del reemplazo](docs/img/10_resultado_reemplazar_seleccion.png)

> En este ejemplo se usó cursiva, subrayado y color verde.

Si el texto nuevo es más largo que la zona, se desborda hacia abajo. En ese caso, dibuja un rectángulo más alto.

## 7. Añadir texto nuevo

**Paso 1.** Pulsa **Añadir texto** y haz clic en el punto donde quieres que empiece el texto. Ese punto será la esquina superior izquierda.

![Clic para añadir texto](docs/img/11_anadir_texto_clic.png)

**Paso 2.** Escribe el texto en el diálogo y elige su estilo. El diálogo recuerda el último estilo que usaste.

![Diálogo para añadir texto](docs/img/12_dialogo_anadir_texto.png)

**Paso 3.** Pulsa **OK**. El texto aparece en la página:

![Texto añadido](docs/img/13_resultado_anadir_texto.png)

## 8. Insertar una imagen

**Paso 1.** Pulsa **Insertar imagen**.

**Paso 2.** Arrastra un rectángulo en el lugar donde quieres la imagen.

![Área para la imagen](docs/img/14_insertar_imagen_area.png)

**Paso 3.** Al soltar el botón se abre una ventana para elegir el archivo. Se aceptan PNG, JPG, BMP, GIF y TIFF.

**Paso 4.** Selecciona la imagen y pulsa **Abrir**. La imagen se coloca dentro del rectángulo:

![Imagen insertada](docs/img/15_resultado_insertar_imagen.png)

La imagen mantiene su proporción y se ajusta dentro del rectángulo. Si el rectángulo tiene otra forma, quedan márgenes vacíos.

## 9. Dibujar un rectángulo y resaltar

![Rectángulo y resaltado](docs/img/16_rectangulo_y_resaltado.png)

| N.º | Herramienta | Cómo usarla |
|---|---|---|
| 1 | **Rectángulo** | Pulsa el botón y arrastra sobre la página. Dibuja el contorno de un rectángulo rojo (marca 3 en la imagen). Sirve para enmarcar una zona |
| 2 | **Resaltar** | Pulsa el botón y arrastra sobre el texto. Lo marca con un resaltador amarillo (marca 4 en la imagen) |

## 10. Gestión de páginas

Abre el menú **Página** de la barra de menús:

![Menú Página](docs/img/17_menu_pagina.png)

| Opción | Qué hace |
|---|---|
| **Rotar página** | Gira la página actual 90° en sentido horario. Repite para 180° o 270° |
| **Eliminar página** | Quita la página actual, tras pedir confirmación. No se puede eliminar la única página del documento |
| **Insertar página en blanco** | Añade una página en blanco después de la actual, con el mismo tamaño |

## 11. Deshacer

Pulsa **Deshacer** o usa `Ctrl+Z` para revertir el último cambio.

![Botón Deshacer](docs/img/18_boton_deshacer.png)

- Se pueden deshacer hasta 30 cambios, incluidos los de páginas.
- El historial se vacía al abrir otro archivo.
- Guardar no borra el historial.

## 12. Atajos de teclado

| Acción | Atajo |
|---|---|
| Abrir | `Ctrl+O` |
| Guardar | `Ctrl+S` |
| Guardar como | `Ctrl+Shift+S` |
| Deshacer | `Ctrl+Z` |
| Página anterior | `Re Pág` |
| Página siguiente | `Av Pág` |
| Acercar | `Ctrl` + `+` |
| Alejar | `Ctrl` + `-` |

## 13. Consejos y solución de problemas

**Buenas prácticas**
- Trabaja siempre sobre una copia, o usa **Guardar como…** antes de editar.
- Revisa el resultado con zoom alto antes de guardar.
- Si un cambio no te gusta, deshazlo con `Ctrl+Z` y vuelve a intentarlo.
- Cuando no quieras modificar nada por accidente, activa la herramienta **Seleccionar**.

**Problemas frecuentes**

| Problema | Causa y solución |
|---|---|
| Aviso "No hay texto editable en ese punto" | El PDF es una imagen escaneada, o hiciste clic fuera de una línea. Los PDF escaneados no se pueden editar como texto |
| Al editar, queda una mancha de otro color | El fondo se rellena con el color que hay junto al borde izquierdo del área. Funciona bien con fondos lisos, pero no sobre fotos o degradados. Deshaz y prueba con un rectángulo más ajustado |
| La fuente se ve distinta a la original | La fuente original no está instalada en tu equipo. Elige una parecida en el diálogo |
| Una línea con varios estilos se edita con un solo estilo | **Editar línea** aplica el estilo del primer fragmento a toda la línea. Cambia el estilo en el diálogo si lo necesitas |
| "El PDF está protegido con contraseña" | Quita la protección con otra herramienta antes de abrirlo |
| El texto nuevo se sale de la zona | Dibuja un rectángulo más grande o reduce el tamaño de letra |
| Windows SmartScreen bloquea el instalador | Pulsa **Más información** y luego **Ejecutar de todas formas** |

**Limitaciones conocidas**
- El texto se edita por líneas completas, no por palabras.
- No hay reconocimiento de texto (OCR) para PDF escaneados.
- Al copiar texto de un PDF editado con una fuente incrustada, los espacios pueden salir como espacios de no separación. Visualmente no cambia nada.

## 14. Acerca de

El menú **Acerca de > Desarrollado por…** muestra los datos del autor:

![Acerca de](docs/img/19_acerca_de.png)

- Email: jorge.duarte.urzua@gmail.com
- GitHub: https://github.com/jorgeduarteurzua
- LinkedIn: https://www.linkedin.com/in/jorge-duarte-urz%C3%BAa-75532043/
