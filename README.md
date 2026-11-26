# 🧠 SOMNUS AI

Prototipo académico que detecta cierres oculares prolongados compatibles con un posible microsueño mediante visión por computador, emite alertas graduales y registra los eventos en un panel de seguimiento.

> **Aviso:** SOMNUS AI es un prototipo académico. No diagnostica somnolencia, no está certificado como sistema de seguridad vehicular y **no debe probarse mientras se conduce**.

## Estado
**Versión estable `v1.0.0` (MVP, 16/11/2026).** El flujo completo funciona y se presentó en vivo en la presustentación: el monitor detecta los cierres de ojos con el parpadeo de MediaPipe (umbral 0.64, D-17 y D-19), emite la alarma N1, guarda sesiones y eventos, y escala a N2 y N3; también puede procesar un video grabado (RF-03). El panel muestra el estado de la sesión, los indicadores, el historial, la llamada simulada (N2), el correo simulado (N3) y la detección vigente. En desarrollo para la siguiente versión: indicador de calidad de la señal y gráficos por minuto, PERCLOS y analítica de la sesión, punto seguro más cercano en la llamada N2 y botones Confirmar / Falsa alarma en el correo N3.  Pasan 106 pruebas automáticas.

**En desarrollo (D-20):** `v1.1.0` (Sprint 4, 21–23/11) con resumen por minuto (E2-08), calidad de la señal (E2-09) y geolocalización con punto seguro en la N2 (E3-09, ubicación simulada por defecto); `v1.2.0` (Sprint 5, 24–26/11) con PERCLOS (E2-10) y verificación de las N3 (E2-11). Sustentación final: 27/11/2026. El resto está en la hoja de ruta (`docs/09_hoja_de_ruta.md`).

## Equipo
| Integrante | Frente | Rol |
|---|---|---|
| Liseth Roa | Monitor (visión por computador) | Dueña del producto |
| Lorena Castro | Alertas y datos | Calidad |
| Sebastián Gil | Panel | Integrador |

## Cómo funciona
El sistema tiene dos programas que se comunican mediante una base de datos SQLite:

1. **Monitor** (`src/monitor.py`): ventana de OpenCV que detecta los cierres de ojos con el parpadeo de MediaPipe, muestra el EAR, mide la duración de los cierres y emite la alarma de nivel 1.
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
├── assets/        Sonido de la alarma y modelo de MediaPipe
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
El monitor usa el modelo `assets/face_landmarker.task` (≈ 3.7 MB), que ya viene con el repositorio: no hay que descargarlo aparte.

## Ejecución
Para ver el panel con datos de demostración (no necesita cámara ni monitor):
```
python scripts/datos_demo.py   # crea una sesión de ejemplo en data/somnus.db
streamlit run src/panel.py     # abre el panel en el navegador (localhost:8501)
```
Cada vez que se ejecuta `datos_demo.py` se crea una sesión nueva, y el panel muestra la más reciente. Con el botón "Actualizar" vuelve a leer la base de datos.

Pruebas automáticas:
```
pytest                         # hoy: 106 pruebas
```

Monitor con cámara:
```
python src/monitor.py          # ventana con EAR, parpadeo, estado y FPS; q para salir
```
Para ver el flujo completo, abre el monitor y el panel en dos terminales: cada cierre de ojos de 2 s o más aparece en el panel al presionar "Actualizar". Usa buena luz frente a la cara (ver Limitaciones).

Monitor con un video grabado (RF-03), el mismo flujo sin depender de la cámara ni de la luz de la sala:
```
python src/monitor.py --video data\demo.mp4
```
El video se guarda en `data\` y no se sube a GitHub (D-6).

## Rendimiento medido
Prueba de humo con MediaPipe 1.1.1 (`scripts/prueba_humo.py`), objetivo PA-08: ≥ 15 FPS.

| Equipo | FPS promedio | Cuadros con rostro |
|---|---|---|
| Sebastián (Windows, Python 3.12.10) | 28.0 y 29.3 (dos corridas) | 100 % |
| Liseth (Windows, Python 3.12.10, PC de la demo) | 28.5 (corrida de 71 s) | 97 % |
| Lorena (Windows, Python 3.12.10) | 25.3 (29 a 30 en vivo) | 85 % (se tapó la cara en algunos momentos) |

Monitor real (`src/monitor.py`) en el PC de la demo, 27/10/2026: 29.6–29.8 FPS con buena luz y 18–24 FPS con poca luz (PA-08).

## Limitaciones
- Las gafas, los reflejos y la poca luz alteran el EAR.
- Un cabeceo puede sacar el rostro del cuadro y el episodio podría no registrarse.
- Las personas tienen formas de ojos distintas: un umbral único puede no servir para todas, por eso es configurable.
- El sistema no distingue entre cerrar los ojos a propósito y un microsueño real.
- Es un prototipo académico: no sustituye el descanso ni los sistemas certificados.
- Con gafas y poca luz, el reflejo de la pantalla en los lentes impide detectar los cierres: el sistema no emite la alarma (medido en 2 personas, PA-09). Con gafas y buena luz sí funciona.

## Privacidad
No se guardan imágenes ni video: solo valores numéricos y fechas. Conductor y vehículo se identifican con alias ficticios.
