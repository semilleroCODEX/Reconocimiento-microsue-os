# 🧠 SOMNUS AI

Prototipo académico que detecta cierres oculares prolongados compatibles con un posible microsueño mediante visión por computador, emite alertas graduales y registra los eventos en un panel de seguimiento.

> **Aviso:** SOMNUS AI es un prototipo académico. No diagnostica somnolencia, no está certificado como sistema de seguridad vehicular y **no debe probarse mientras se conduce**.

## Estado
**Sprint 1 — Piezas solas (en curso).** Documentación aprobada, prueba de humo con MediaPipe superada y panel con indicadores calculados (aún con datos de ejemplo). El monitor, las alertas y la base de datos se integran en el Sprint 2.

## Equipo
| Integrante | Frente | Rol |
|---|---|---|
| Liseth Roa | Monitor (visión por computador) | Dueña del producto |
| Lorena Castro | Alertas y datos | Calidad |
| Sebastián Gil | Panel | Integrador |

## Cómo funciona
El sistema tiene dos programas que se comunican mediante una base de datos SQLite:
1. **Monitor** (`src/monitor.py`): ventana de OpenCV que calcula el EAR en tiempo real, mide la duración de los cierres y emite la alarma de nivel 1.
2. **Panel** (`src/panel.py`): aplicación de Streamlit con el estado de la sesión, el historial, las estadísticas y las notificaciones simuladas de nivel 2 y 3.

Detalles en `docs/04_arquitectura_y_datos.md` y `docs/05_reglas_de_alertas.md`.

## Estructura
```
somnus-ai/
├── docs/          Documentación del proyecto (empezar por 00_indice.md)
├── src/           Código fuente
├── tests/         Pruebas automatizadas (pytest)
├── scripts/       Utilidades, como los datos de demostración
├── assets/        Sonido de la alarma
├── data/          Base de datos local (no se sube a GitHub)
├── referencia/    Prototipo inicial, solo como referencia
├── requirements.txt
├── pytest.ini
└── progreso.md    Bitácora del equipo
```

## Instalación (Windows)
Requisitos: Python 3.12, Git y VS Code. **No guardar el proyecto dentro de OneDrive.**
```
git clone https://github.com/LEtax67/somnus-ai.git
cd somnus-ai
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
Si PowerShell bloquea la activación: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
Si `py` no se reconoce, instala Python 3.12 desde python.org marcando "Add python.exe to PATH" y "py launcher". El proyecto usa **Python 3.12** en los tres equipos (decisión D-7).

## Ejecución
```
streamlit run src/panel.py     # panel
python src/monitor.py          # monitor (disponible desde el día 4)
pytest                         # pruebas
```

## Rendimiento medido
Prueba de humo con MediaPipe 1.1.1 (`scripts/prueba_humo.py`), objetivo PA-08: ≥ 15 FPS.

| Equipo | .venv\Scripts\activate promedio | Cuadros con rostro |
|---|---|---|
| Sebastián (Windows, Python 3.12.10) | 28.0 y 29.3 (dos corridas) | 100 % |
| Liseth (Windows, Python 3.12.10, PC de la demo) | 28.5 (corrida de 71 s) | 97 % |
| Lorena (Windows, Python 3.12.10) | 25.3 (29 a 30 en vivo) | 85 % (se tapó la cara en algunos momentos) |

## Limitaciones
- Las gafas, los reflejos y la poca luz alteran el EAR.
- Un cabeceo puede sacar el rostro del cuadro y el episodio podría no registrarse.
- Las personas tienen formas de ojos distintas: un umbral único puede no servir para todas, por eso es configurable.
- El sistema no distingue entre cerrar los ojos a propósito y un microsueño real.
- Es un prototipo académico: no sustituye el descanso ni los sistemas certificados.

## Privacidad
No se guardan imágenes ni video: solo valores numéricos y fechas. Conductor y vehículo se identifican con alias ficticios.
