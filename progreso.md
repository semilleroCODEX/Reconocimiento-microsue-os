# Bitácora de progreso — SOMNUS AI

| Sprint | Días | Estado |
|---|---|---|
| 0 — Arranque | 1 | En curso |
| 1 — Piezas solas | 2–3 | Pendiente |
| 2 — Integración | 4–5 | Pendiente |
| 3 — Cierre | 6–7 | Pendiente |

---

## Día 0 — 2026-10-23
- Hecho: documentación de la Fase 1 (versión 0.1) consolidada a partir del PDF, el documento de alcance AMS-AI y el código en Streamlit.
- Decidido: N2 y N3 simulados en pantalla (D-4).
- Pendiente: aprobar D-1 a D-9 y asignar frentes.
- Siguiente: día 1, reunión de arranque, repositorio y prueba de humo de MediaPipe.

## Día 0 (cont.) — 2026-10-23
- Decidido: D-1 a D-9 aprobadas por delegación de la dueña del producto; D-2 condicionada a la prueba de humo. Documentación en versión 1.0.
- Asignado: frente C (panel) y rol de dueña del producto a Liseth Roa.
- Pendiente: asignar frentes A y B; confirmar 2 h diarias por persona.
- Siguiente: prueba de humo de MediaPipe en los 3 computadores.

## Asignación final — 2026-10-23
- Liseth Roa: frente A (monitor) y dueña del producto.
- Lorena Castro: frente B (alertas y datos) y calidad.
- Sebastián Gil: frente C (panel) e integrador; crea el repositorio.
- Documentación en versión 1.1.
- Cambio: Liseth crea el repositorio, el tablero y los *issues* (versión 1.2).

## Estructura del proyecto — 2026-10-23
- Hecho: estructura de carpetas, `config.py`, módulos base con su contrato, panel mínimo, `pytest.ini`, `.gitignore`, `README.md` y prototipo inicial en `referencia/`. Documentación en versión 1.3.
- Hallazgo: el equipo ya instaló `dlib-bin` sin compilar; D-2 pasa a prueba de humo comparativa.
- Siguiente: primer *commit*, publicación en GitHub, colaboradores y tablero.

## Día 1 — 2026-10-25 · Sebastián (C)
- Hecho: Git 2.56, Python 3.12.10, entorno `.venv` y librerías de `requirements.txt` instalados en mi PC (Windows). Repositorio clonado fuera de OneDrive. `pytest`: 4 passed. El panel abre con `streamlit run src/panel.py`.
- Hallazgo: Python 3.13 venía por defecto; se instaló 3.12 y el entorno se creó con `py -3.12` para cumplir D-7.
- Pendiente: prueba de humo con ambos motores y registro de FPS (issue #3). Falta `scripts/prueba_humo.py`, que aún no está en el repositorio; ya se le pidió a Liseth.
- Siguiente: ejecutar la prueba de humo cuando esté el script; empezar `panel.py` el día 2.

## Día 1 (cont.) — 2026-10-25 · Sebastián (C)
- Hecho: prueba de humo con MediaPipe 1.1.1 en entorno `.venv_mp` (Python 3.12.10). FPS promedio 28.0 y 29.3; 100 % de cuadros con rostro. Panel con estructura, indicadores calculados y encabezado (PR #28 y rama de estilos).
- Hallazgo: el EAR con ojos cerrados se leyó en 0.40, por encima del umbral de 0.21; falta confirmar si fue la lectura o los índices del script.
- Pendiente: issue #10 (barra lateral y textos corregidos), issue #11 y conexión del panel con `obtener_resumen`.
- Siguiente: día 2, panel con datos de la base de datos cuando Lorena termine `database.py`.

## Día 1 (cierre) — 2026-10-25 · Sebastián (C)
- Hecho: issue #3 (prueba de humo con MediaPipe 1.1.1: 28.0 y 29.3 FPS, 100 % con rostro). Issue #10: panel con encabezado, barra lateral informativa y alias ficticios. Issue #17 en progreso: columnas en español y decimales fijos en el historial (PR #34).
- Pendiente: issue #11 (indicadores reales con `obtener_resumen`, depende de Lorena), #14 (tarjetas N2 y N3) y PA-06 completo cuando el panel lea la base de datos.
- Siguiente: conectar el panel a `database.obtener_resumen` cuando esté lista; mientras tanto, README (#21).