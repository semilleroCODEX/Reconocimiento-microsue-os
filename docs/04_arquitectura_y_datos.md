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
| `obtener_resumen(sesion_id)` | `database.py` | B | Id de sesión | `dict` con indicadores para el panel. Desde el Sprint 4 incluye `senal_cierre`, `umbral_parpadeo`, `por_minuto` (lista de minutos ordenada, con los campos de `resumen_minuto`) y, en cada notificación, `fuente_ubicacion` y `punto_seguro` |
| `calcular_brillo(cuadro)` | `vision.py` | A | Imagen BGR | `float` brillo promedio de 0 a 255 (E2-08, E2-09) |
| `AcumuladorMinuto.agregar(analisis, brillo, segundos)` | `metricas.py` | A | Resultado de `analizar_cuadro`, brillo y segundos desde el inicio de la sesión (tiempo del video en `--video`) | `dict` del minuto que se cerró (campos de `resumen_minuto`) o `None`. `cerrar()` entrega el minuto incompleto al salir (E2-08) |
| `evaluar_calidad(pct_rostro, brillo)` | `metricas.py` | A | % de cuadros con rostro y brillo promedio de los últimos `config.VENTANA_CALIDAD_S` segundos | `dict`: `confiable` (bool) y `motivo` (`"poco_rostro"`, `"poca_luz"` o `None`) (E2-09) |
| `registrar_resumen_minuto(ruta_bd, sesion_id, minuto)` | `database.py` | B | Id de sesión y `dict` del minuto: `numero`, `inicio`, `cuadros`, `pct_rostro`, `brillo_promedio`, `parpadeo_promedio`, `ear_promedio`, `confiable` | `int` id del minuto (E2-08) |
| `crear_sesion(..., senal_cierre=None, umbral_parpadeo=None)` | `database.py` | B | Los de siempre, más la señal de cierre y su umbral (opcionales, para no romper lo existente) | `int` id de sesión (E2-08) |
| `obtener_ubicacion(fuente="simulada")` | `ubicacion.py` | B | `"simulada"` (por defecto) o `"windows"` (opcional, #81) | `dict`: `latitud` y `longitud` (3 decimales) y `fuente` (`"simulada"` o `"real"`); si `"windows"` falla, devuelve la simulada (E3-09) |
| `punto_seguro_cercano(latitud, longitud)` | `ubicacion.py` | B | Coordenadas | `dict`: `nombre`, `tipo` (`estacion`, `peaje` o `area_descanso`) y `distancia_km`, o `None`. Lee `config.RUTA_PUNTOS_SEGUROS` sin internet (E3-09) |
| `contenido_llamada(punto_seguro=None)` | `alerts.py` | B | `dict` del punto seguro o `None` | Texto de la llamada N2; sin punto seguro es igual al de hoy (E3-09) |
| `registrar_notificacion(..., ubicacion=None, punto_seguro=None)` | `database.py` | B | Los de siempre, más los `dict` de ubicación y punto seguro (opcionales, solo para N2) | `int` id de la notificación (E3-09) |
| `AcumuladorMinuto.agregar(analisis, brillo, segundos, cerrado=False)` | `metricas.py` | A | Igual que en el Sprint 4, más `cerrado` (`resultado["cerrado"]` del temporizador) | El `dict` del minuto incluye `perclos`: % de los cuadros con rostro con el ojo cerrado, o `None` si no hubo rostro (E2-10) |
| `registrar_resumen_minuto(ruta_bd, sesion_id, minuto)` | `database.py` | B | El `dict` del minuto puede traer `perclos` (opcional) | `int` id del minuto (E2-10) |
| `obtener_resumen(sesion_id)` (Sprint 5) | `database.py` | B | Id de sesión | Además: `analitica` (`dict` con `perclos`, `eventos_por_hora` y `minutos_hasta_primer_evento`, cada uno `None` si no aplica) y, en cada notificación, `id` y `verificacion` (E2-10, E2-11) |
| `crear_sesion(..., inicio=None)` / `cerrar_sesion(id, fin=None)` (Sprint 5) | `database.py` | B | Igual que antes, más una fecha ISO 8601 opcional; solo la usa `datos_demo.py` para una sesión con fecha fija | Sin cambios: si no llega, se usa la hora actual (#85) |
| `registrar_verificacion(ruta_bd, notificacion_id, verificacion)` | `database.py` | B | Id de una notificación **N3** y `"confirmada"` o `"falsa_alarma"` | `None`; lanza `ValueError` si el valor no es válido o la notificación no es N3 (E2-11) |

**Constantes nuevas en `config.py` (Sprint 4):** `VENTANA_CALIDAD_S = 10`, `UMBRAL_CALIDAD_ROSTRO = 80` (% mínimo de cuadros con rostro), `UMBRAL_CALIDAD_BRILLO = 50` (brillo mínimo, 0–255), `UBICACION_SIMULADA = (5.146, -73.683)` (vía Bogotá–Tunja) y `RUTA_PUNTOS_SEGUROS = "assets/puntos_seguros.csv"`. Los umbrales de calidad son propuestas que se calibran en el issue #78.

**Para no bloquearse:** mientras A termina el monitor, B y C prueban con **datos de ejemplo** que inserta `scripts/datos_demo.py`.

## 3. Estructura de carpetas
```
somnus-ai/
├── docs/                    # Esta documentación (incluye rutina_de_trabajo.md)
├── src/
│   ├── config.py            # Señal de cierre, umbrales y rutas (compartido: cambios por PR)
│   ├── vision.py            # A: MediaPipe, EAR, parpadeo y brillo
│   ├── timer.py             # A: duración de cierres
│   ├── metricas.py          # A: resumen por minuto y calidad de la señal (Sprint 4)
│   ├── monitor.py           # A: programa 1 (ventana OpenCV, alarma, cámara o video)
│   ├── alerts.py            # B: reglas N2 y N3
│   ├── database.py          # B: SQLite
│   ├── ubicacion.py         # B: ubicación simulada y punto seguro (Sprint 4)
│   └── panel.py             # C: programa 2 (Streamlit)
├── assets/
│   ├── alarma.wav           # Sonido de N1
│   ├── face_landmarker.task # Modelo de MediaPipe (viene con el repositorio)
│   └── puntos_seguros.csv   # B: puntos seguros de OpenStreetMap (Sprint 4)
├── scripts/
│   ├── datos_demo.py        # B: inserta eventos de ejemplo para probar el panel
│   ├── prueba_humo.py       # A: FPS y porcentaje de cuadros con rostro (PA-08)
│   └── medir_ojos.py        # A: medición guiada para calibrar el umbral (D-17)
├── tests/
│   ├── test_config.py       # Rangos de los umbrales
│   ├── test_vision.py       # A: EAR y parpadeo
│   ├── test_timer.py        # A: temporizador con EAR y con parpadeo
│   ├── test_monitor.py      # A: estado, FPS, registro de la sesión y video
│   ├── test_metricas.py     # A: resumen por minuto y calidad (Sprint 4)
│   ├── test_ubicacion.py    # B: ubicación y punto seguro (Sprint 4)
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
    SESION ||--o{ RESUMEN_MINUTO : resume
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
        text senal_cierre
        real umbral_parpadeo
    }
    EVENTO {
        int id PK
        int sesion_id FK
        text inicio
        real duracion_s
        real ear_minimo
    }
    RESUMEN_MINUTO {
        int id PK
        int sesion_id FK
        int numero
        text inicio
        int cuadros
        real pct_rostro
        real brillo_promedio
        real parpadeo_promedio
        real ear_promedio
        real perclos
        int confiable
    }
    NOTIFICACION {
        int id PK
        int evento_id FK
        text fecha
        text nivel
        text tipo
        text contenido
        text estado
        text fuente_ubicacion
        real latitud
        real longitud
        text punto_seguro
        text verificacion
    }
```

## 5. Diccionario de datos
| Tabla.campo | Tipo | Unidad / formato | Descripción |
|---|---|---|---|
| sesion.inicio / fin | Texto | ISO 8601 `AAAA-MM-DD HH:MM:SS` | Inicio y fin de la sesión; `fin` vacío si sigue activa. |
| sesion.alias_conductor | Texto | — | Alias ficticio, por ejemplo "Conductor de prueba" (RNF-04). |
| sesion.alias_vehiculo | Texto | — | Alias ficticio, por ejemplo "DEMO-001". |
| sesion.umbral_ear | Real | adimensional | Umbral de EAR de `config.py` al crear la sesión. Desde D-17 el cierre se decide con el parpadeo; el EAR se sigue guardando como EAR mínimo de cada evento. |
| sesion.senal_cierre | Texto | `parpadeo` o `ear` | Señal que decidió los cierres en la sesión (`config.SENAL_CIERRE`, D-17). Vacío en sesiones anteriores al Sprint 4. |
| sesion.umbral_parpadeo | Real | adimensional | Umbral de parpadeo vigente en la sesión (`config.UMBRAL_PARPADEO`, D-19). Vacío en sesiones anteriores al Sprint 4. |
| sesion.umbral_segundos | Real | segundos | Duración mínima de un evento. |
| sesion.fuente | Texto | `camara` o ruta del video | Origen de la imagen. |
| evento.inicio | Texto | ISO 8601 | Momento en que se cerraron los ojos. |
| evento.duracion_s | Real | segundos, 2 decimales | Duración total del cierre; se completa al abrir los ojos. |
| evento.ear_minimo | Real | adimensional, 3 decimales | EAR más bajo durante el evento. |
| notificacion.nivel | Texto | `N1`, `N2`, `N3` | Nivel de alerta. |
| notificacion.tipo | Texto | `alarma`, `llamada_simulada`, `correo_simulado` | Acción ejecutada. |
| notificacion.contenido | Texto | — | Mensaje mostrado o texto del correo simulado. |
| notificacion.estado | Texto | `emitida`, `pendiente_verificacion` | Estado de la notificación. |
| notificacion.fuente_ubicacion | Texto | `simulada` o `real` | Origen de la ubicación de la N2 (E3-09, D-20). Vacío en N1, N3 y notificaciones anteriores. |
| notificacion.latitud / longitud | Real | grados, 3 decimales (≈ 110 m) | Ubicación al emitir la N2, redondeada (D-20). La real solo con `--ubicacion windows` y consentimiento escrito. |
| notificacion.punto_seguro | Texto | `Nombre (tipo, X.X km)` | Punto seguro más cercano sugerido en la N2, tomado de `assets/puntos_seguros.csv` (OpenStreetMap). |
| notificacion.verificacion | Texto | `confirmada` o `falsa_alarma` | Revisión del supervisor en el panel, solo para N3 (E2-11). Vacío mientras no se verifica. Sirve como etiqueta para medir la precisión. |
| resumen_minuto.numero | Entero | 0, 1, 2… | Minuto de la sesión, contado desde el inicio (en `--video`, con el tiempo del video). |
| resumen_minuto.inicio | Texto | ISO 8601 | Momento en que empezó ese minuto. |
| resumen_minuto.cuadros | Entero | cuadros | Cuadros procesados en el minuto; el último puede estar incompleto. |
| resumen_minuto.pct_rostro | Real | %, 1 decimal | Porcentaje de cuadros con rostro detectado (E2-08, E2-09). |
| resumen_minuto.brillo_promedio | Real | 0–255, 1 decimal | Brillo promedio de la imagen en gris; solo el número, nunca la imagen (D-6). |
| resumen_minuto.parpadeo_promedio | Real | adimensional, 3 decimales | Puntaje de parpadeo promedio en los cuadros con rostro; vacío si no hubo rostro. |
| resumen_minuto.ear_promedio | Real | adimensional, 3 decimales | EAR promedio en los cuadros con rostro; vacío si no hubo rostro. |
| resumen_minuto.confiable | Entero | 1 o 0 | 1 si el minuto cumple los umbrales de calidad (`UMBRAL_CALIDAD_ROSTRO` y `UMBRAL_CALIDAD_BRILLO`, E2-09). |
| resumen_minuto.perclos | Real | %, 1 decimal | Porcentaje de los cuadros con rostro en que el ojo estaba cerrado según la señal vigente (D-17, D-19); vacío si no hubo rostro (E2-10). |

**Lo que NO se guarda:** imágenes, video, nombres reales, placas reales ni datos biométricos más allá del valor numérico del EAR (RNF-03). Las mediciones de calibración (`scripts/medir_ojos.py`) guardan solo números en `data/` y tampoco se suben.
La ubicación se guarda solo en la N2, redondeada a 3 decimales, y la base de datos nunca se sube a GitHub (D-20).

**Decisiones técnicas:** fechas en ISO 8601; consultas parametrizadas (`?`); `PRAGMA foreign_keys = ON`; las pruebas usan una base temporal.
