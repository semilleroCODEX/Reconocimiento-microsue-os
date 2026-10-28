# 🧠 SOMNUS AI

Prototipo académico que detecta cierres oculares prolongados compatibles con un posible microsueño mediante visión por computador, emite alertas graduales y registra los eventos en un panel de seguimiento.

> **Aviso:** SOMNUS AI es un prototipo académico. No diagnostica somnolencia, no está certificado como sistema de seguridad vehicular y **no debe probarse mientras se conduce**.

## Estado
**Sprint 2 — Integración (en curso).** Documentación aprobada, prueba de humo con MediaPipe superada y panel funcionando con datos reales de la base de datos: estado de la sesión, indicadores, historial, llamada simulada (N2), correo simulado (N3) y botón "Actualizar". Las alertas (`alerts.py`) y la base de datos (`database.py`) están implementadas y probadas (31 pruebas automáticas pasan). El monitor (`monitor.py`) está en desarrollo.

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

Para presentar el proyecto, ver el guion de la demo en `docs/10_guion_de_la_demo.md`.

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

### Modelo de MediaPipe
El monitor necesita el archivo `face_landmarker.task` en la carpeta `scripts/`. Pesa varios MB y **no se sube a GitHub**: se descarga una sola vez.
```
curl.exe -L -o scripts\face_landmarker.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
```
Si la red bloquea la descarga, abre ese enlace en el navegador y guarda el archivo en `scripts/`.

## Ejecución
Para ver el panel con datos de demostración (no necesita cámara ni monitor):
```
python scripts/datos_demo.py   # crea una sesión de ejemplo en data/somnus.db
streamlit run src/panel.py     # abre el panel en el navegador (localhost:8501)
```
Cada vez que se ejecuta `datos_demo.py` se crea una sesión nueva, y el panel muestra la más reciente. Con el botón "Actualizar" vuelve a leer la base de datos.

Pruebas automáticas:
```
pytest                         # hoy: 31 pruebas
```

Monitor con cámara (`python src/monitor.py`): en desarrollo, todavía no disponible.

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
- Con gafas y poca luz, el reflejo de la pantalla en los lentes impide detectar los cierres: el sistema no emite la alarma (medido en 2 personas, PA-09). Con gafas y buena luz sí funciona.

## Privacidad
No se guardan imágenes ni video: solo valores numéricos y fechas. Conductor y vehículo se identifican con alias ficticios.
