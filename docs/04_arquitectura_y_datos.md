# 04 — Arquitectura y datos

## 1. Arquitectura propuesta: monitor + panel (D-3)
El sistema se divide en **dos programas** que se comunican a través de una base de datos SQLite. Esto evita los errores de video dentro de Streamlit y permite que cada integrante trabaje en paralelo.

```mermaid
flowchart LR
    CAM["📷 Cámara<br/>o video"] --> MON

    subgraph MON["Programa 1 — Monitor (OpenCV) · Liseth (A)"]
        V["vision.py<br/>MediaPipe: parpadeo y EAR"]
        T["timer.py<br/>duración de cierres"]
        M["monitor.py<br/>ventana y alarma N1"]
        V --> T --> M
    end

    subgraph LOG["Lógica y datos · Lorena (B)"]
        AL["alerts.py<br/>niveles N1, N2, N3"]
        DB["database.py"]
        SQL[("SQLite<br/>data/somnus.db")]
        AL --> DB --> SQL
    end

    subgraph PAN["Programa 2 — Panel (Streamlit) · Sebastián (C)"]
        P["panel.py<br/>estado, historial,<br/>estadísticas, simulaciones"]
    end

    CFG["config.py<br/>umbrales"] --> M
    CFG --> AL
    M --> AL
    M --> DB
    SQL --> P
```

### Tecnologías
| Tecnología | Uso | Justificación |
|---|---|---|
| Python 3.12 | Lenguaje | Compatible con las librerías elegidas; mismo valor en los tres computadores. |
| OpenCV | Cámara, ventana de video y dibujo | Diseñado para video en tiempo real. |
| MediaPipe | Puntos faciales (incluye contorno de ojos) y puntaje de parpadeo (*blendshapes*) | Se instala con `pip`, sin compilar; no requiere el archivo de 100 MB de dlib. |
| NumPy | Cálculos del EAR | Estándar para cálculo numérico. |
| SQLite (`sqlite3`) | Persistencia compartida entre los dos programas | Incluido en Python; sin servidor. |
| Streamlit + Pandas | Panel e indicadores | Reutiliza la interfaz que el equipo ya construyó. |
| pytest | Pruebas | Verificación automática antes de cada *merge*. |

Las versiones exactas están fijadas en `requirements.txt` tras la prueba de humo en los tres computadores (D-2). MediaPipe 1.1.1 usa la API FaceLandmarker con el modelo `assets/face_landmarker.task`, y los índices de los puntos de los ojos están documentados en `vision.py`. Desde D-17, el cierre se decide con el puntaje de parpadeo (`eyeBlinkLeft` y `eyeBlinkRight`); el EAR se sigue calculando y guardando. MediaPipe trae su propia variante de OpenCV (`opencv-contrib-python`), que reemplaza a `opencv-python`.

**Plan B (D-2):** si MediaPipe falla en algún computador y no se resuelve el día 1, `vision.py` se implementa con dlib reutilizando el código actual. El resto de la arquitectura no cambia, porque los demás módulos solo dependen de las salidas de `vision.py`. Con dlib no hay puntaje de parpadeo, así que se usaría `SENAL_CIERRE = "ear"`.

## 2. Contrato entre módulos
Para trabajar en paralelo, los tres frentes acuerdan **qué entrega y qué recibe** cada uno. Cambiar este contrato exige acuerdo del equipo y un *Pull Request* revisado por el integrador.

| Función | Archivo | Responsable | Entrada | Salida |
|---|---|---|---|---|
| `calcular_ear(puntos_ojo)` | `vision.py` | A | 6 puntos (x, y) de un ojo | `float` EAR |
| `analizar_cuadro(cuadro)` | `vision.py` | A | Imagen BGR | `dict`: `rostro` (bool), `ear` (float o None), `parpadeo` (float o None), `puntos_ojos` |
| `TemporizadorCierre.actualizar(ear, ahora, parpadeo=None)` | `timer.py` | A | EAR y parpadeo (float o None) y tiempo en segundos; la señal que decide el cierre se elige con `config.SENAL_CIERRE` | `dict`: `cerrado` (bool), `duracion` (float), `evento_nuevo` (bool), `evento_terminado` (dict o None) |
| `crear_sesion(...)` / `cerrar_sesion(id)` | `database.py` | B | Alias, umbrales | `int` id de sesión |
| `registrar_evento(...)` / `cerrar_evento(...)` | `database.py` | B | Sesión, inicio, duración, EAR mínimo | `int` id de evento |
| `evaluar_nivel(eventos, notificaciones, ahora)` | `alerts.py` | B | Listas de eventos y notificaciones recientes | `"N2"`, `"N3"` o `None` |
| `obtener_resumen(sesion_id)` | `database.py` | B | Id de sesión | `dict` con indicadores para el panel |

**Para no bloquearse:** mientras A termina el monitor, B y C prueban con **datos de ejemplo** que inserta `scripts/datos_demo.py`.

## 3. Estructura de carpetas
```
somnus-ai/
├── docs/                    # Esta documentación (incluye rutina_de_trabajo.md)
├── src/
│   ├── config.py            # Señal de cierre, umbrales y rutas (compartido: cambios por PR)
│   ├── vision.py            # A: MediaPipe, EAR y parpadeo
│   ├── timer.py             # A: duración de cierres
│   ├── monitor.py           # A: programa 1 (ventana OpenCV, alarma, cámara o video)
│   ├── alerts.py            # B: reglas N2 y N3
│   ├── database.py          # B: SQLite
│   └── panel.py             # C: programa 2 (Streamlit)
├── assets/
│   ├── alarma.wav           # Sonido de N1
│   └── face_landmarker.task # Modelo de MediaPipe (viene con el repositorio)
├── scripts/
│   ├── datos_demo.py        # B: inserta eventos de ejemplo para probar el panel
│   ├── prueba_humo.py       # A: FPS y porcentaje de cuadros con rostro (PA-08)
│   └── medir_ojos.py        # A: medición guiada para calibrar el umbral (D-17)
├── tests/
│   ├── test_config.py       # Rangos de los umbrales
│   ├── test_vision.py       # A: EAR y parpadeo
│   ├── test_timer.py        # A: temporizador con EAR y con parpadeo
│   ├── test_monitor.py      # A: estado, FPS, registro de la sesión y video
│   ├── test_alerts.py       # B
│   └── test_database.py     # B
├── data/                    # somnus.db, mediciones y videos: no se suben a GitHub
├── referencia/              # Prototipo inicial (app_v0_prototipo.py), solo como referencia
├── requirements.txt
├── pytest.ini               # Configuración de pytest (importa desde src/)
├── README.md
├── progreso.md
└── .gitignore
```

## 4. Diagrama entidad-relación
```mermaid
erDiagram
    SESION ||--o{ EVENTO : registra
    EVENTO ||--o{ NOTIFICACION : genera

    SESION {
        int id PK
        text inicio
        text fin
        text alias_conductor
        text alias_vehiculo
        real umbral_ear
        real umbral_segundos
        text fuente
    }
    EVENTO {
        int id PK
        int sesion_id FK
        text inicio
        real duracion_s
        real ear_minimo
    }
    NOTIFICACION {
        int id PK
        int evento_id FK
        text fecha
        text nivel
        text tipo
        text contenido
        text estado
    }
```

## 5. Diccionario de datos
| Tabla.campo | Tipo | Unidad / formato | Descripción |
|---|---|---|---|
| sesion.inicio / fin | Texto | ISO 8601 `AAAA-MM-DD HH:MM:SS` | Inicio y fin de la sesión; `fin` vacío si sigue activa. |
| sesion.alias_conductor | Texto | — | Alias ficticio, por ejemplo "Conductor de prueba" (RNF-04). |
| sesion.alias_vehiculo | Texto | — | Alias ficticio, por ejemplo "DEMO-001". |
| sesion.umbral_ear | Real | adimensional | Umbral de EAR vigente en la sesión. Desde D-17 el cierre se decide con el parpadeo; guardar también la señal y su umbral está pendiente (Sprint 3). |
| sesion.umbral_segundos | Real | segundos | Duración mínima de un evento. |
| sesion.fuente | Texto | `camara` o ruta del video | Origen de la imagen. |
| evento.inicio | Texto | ISO 8601 | Momento en que se cerraron los ojos. |
| evento.duracion_s | Real | segundos, 2 decimales | Duración total del cierre; se completa al abrir los ojos. |
| evento.ear_minimo | Real | adimensional, 3 decimales | EAR más bajo durante el evento. |
| notificacion.nivel | Texto | `N1`, `N2`, `N3` | Nivel de alerta. |
| notificacion.tipo | Texto | `alarma`, `llamada_simulada`, `correo_simulado` | Acción ejecutada. |
| notificacion.contenido | Texto | — | Mensaje mostrado o texto del correo simulado. |
| notificacion.estado | Texto | `emitida`, `pendiente_verificacion` | Estado de la notificación. |

**Lo que NO se guarda:** imágenes, video, nombres reales, placas reales ni datos biométricos más allá del valor numérico del EAR (RNF-03). Las mediciones de calibración (`scripts/medir_ojos.py`) guardan solo números en `data/` y tampoco se suben.

**Decisiones técnicas:** fechas en ISO 8601; consultas parametrizadas (`?`); `PRAGMA foreign_keys = ON`; las pruebas usan una base temporal.
