# Referencia: prototipo inicial

`app_v0_prototipo.py` es la versión de SOMNUS AI anterior a esta arquitectura: una aplicación de Streamlit en un solo archivo que analiza **fotos sueltas** con dlib.

Se conserva como **evidencia de la evolución del proyecto** y como fuente de las partes que se reutilizan:

| Parte del prototipo | Se reutiliza en |
|---|---|
| `eye_aspect_ratio` | `src/vision.py` |
| Carga del modelo de dlib con búsqueda de rutas | `src/vision.py` (si se usa el plan B) |
| Dibujo de ojos, rostro y textos | `src/monitor.py` |
| Estilos CSS, encabezado y tarjetas | `src/panel.py` |

**Este archivo no se ejecuta ni se modifica.** No forma parte de las pruebas.
