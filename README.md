# 🧠 SOMNUS AI

Prototipo académico que detecta cierres oculares prolongados compatibles con un posible microsueño mediante visión por computador, emite alertas graduales y registra los eventos en un panel de seguimiento.

> **Aviso:** SOMNUS AI es un prototipo académico. No diagnostica somnolencia, no está certificado como sistema de seguridad vehicular y **no debe probarse mientras se conduce**.

## Estado
**Sprint 0 — Arranque.** Documentación aprobada (versión 1.3) y estructura del proyecto creada. El código funcional se construye entre los días 2 y 6.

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
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
Si PowerShell bloquea la activación: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## Ejecución
```
streamlit run src/panel.py     # panel
python src/monitor.py          # monitor (disponible desde el día 4)
pytest                         # pruebas
```

## Privacidad
No se guardan imágenes ni video: solo valores numéricos y fechas. Conductor y vehículo se identifican con alias ficticios.
