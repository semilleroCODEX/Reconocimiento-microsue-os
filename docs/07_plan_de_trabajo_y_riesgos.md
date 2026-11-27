# 07 — Plan de trabajo, riesgos y decisiones

## 1. Supuesto de capacidad
Cada integrante dedica **unas 2 horas diarias** (4 bloques de 30 minutos) durante 7 días: ≈ 42 horas de equipo en total. **Pendiente de confirmar** por cada integrante el día 1; si alguien tiene menos tiempo, se aplica el plan de simplificación.

## 2. Plan día a día

| Día | Sprint | Liseth (A) · Monitor | Lorena (B) · Alertas y datos | Sebastián (C) · Panel | Entrega |
|---|---|---|---|---|---|
| 1 | 0 · Arranque | Crear repositorio, estructura, colaboradores, tablero e *issues* · prueba de humo de MediaPipe | Leer docs · clonar el repositorio · prueba de humo en su PC | Leer docs · clonar el repositorio · prueba de humo en su PC · README inicial | Decisiones aprobadas; los 3 PC ven el EAR en pantalla · `v0.0.1` |
| 2 | 1 · Piezas solas | `vision.py`: puntos de los ojos y EAR · PT-01, PT-02 | `database.py`: tablas, sesiones y eventos · PT-12, PT-13 | `panel.py`: estructura y diseño reutilizado del código actual | Cada módulo corre por separado |
| 3 | 1 · Piezas solas | `timer.py`: duración de cierres · PT-03 a PT-05 | `alerts.py`: N2, N3 y enfriamiento · PT-06 a PT-11 · `datos_demo.py` | Indicadores reales y tabla de historial con datos de demo · PT-15, PT-16 con B | `v0.1.0` |
| 4 | 2 · Integración | `monitor.py`: ventana, alarma N1 y guardado de eventos | Conectar `alerts.py` al monitor; guardar notificaciones · PT-14 | Tarjeta de llamada simulada y vista previa del correo; actualización automática | Flujo completo cámara → panel |
| 5 | 2 · Integración | Calibrar umbral; medir FPS · PA-01, PA-02, PA-07, PA-08 | Pruebas de escalamiento · PA-04, PA-05 | Revisión de textos y aviso de prototipo · PA-06 | `v0.2.0` |
| 6 | 3 · Cierre | Corrección de errores · PA-03, PA-09 · video (S) | Pruebas finales; todo `pytest` en verde | README final; guion de demo; presentación | Candidata `v1.0.0` |
| 7 | 3 · Cierre | **Holgura** · ensayo de la demo | **Holgura** · ensayo | **Holgura** · ensayo y presentación final | `v1.0.0` |

**Regla de integración:** al final de cada día, todo lo terminado entra a `main` por *Pull Request*, y `main` debe ejecutarse sin errores.

## 3. Plan de simplificación
| Si se retrasa… | Versión más sencilla |
|---|---|
| MediaPipe no funciona en algún PC el día 1 | Plan B: `vision.py` con dlib, reutilizando el código actual. |
| La alarma sonora da problemas | Alerta visual intermitente en la ventana. |
| Integración del día 4 | El panel lee la base de datos con un botón "Actualizar", sin refresco automático. |
| N3 no alcanza | Mantener N1 y N2; N3 pasa a la hoja de ruta. |
| Video grabado (S) | Se queda fuera; la demo se hace con cámara. |

## 4. Riesgos
| ID | Tipo | Riesgo | Prob. | Impacto | Mitigación |
|---|---|---|---|---|---|
| R-01 | Técnico | No terminar en 7 días. | Alta | Alto | MoSCoW, entregas diarias, día 7 de holgura, plan de simplificación. |
| R-02 | Técnico | Instalación distinta en cada PC. | Media | Alto | Prueba de humo el día 1 en los 3 PC; versiones fijadas. |
| R-03 | Técnico | La API de MediaPipe cambió entre versiones. | Media | Medio | Fijar versión el día 1 y documentar los índices de los ojos. |
| R-04 | Técnico | Conflictos de Git entre integrantes. | Media | Medio | Cada uno es dueño de sus archivos; archivos compartidos solo por PR. |
| R-05 | Técnico | FPS bajos en algún computador. | Media | Medio | Reducir la resolución de la cámara; medir y documentar. |
| R-06 | Coordinación | Un integrante se bloquea esperando a otro. | Media | Alto | Contrato entre módulos (`04`) y datos de demo. |
| R-07 | Calidad | Falsos positivos por luz, gafas o ángulo. | Alta | Medio | Señal de parpadeo calibrada con 3 personas en buena y poca luz (D-17, D-19); gafas con poca luz documentado como limitación (PA-09). |
| R-08 | Ético | Presentar el prototipo como detector validado. | Media | Alto | Aviso visible; lenguaje de "posible" microsueño; limitaciones en la demo. |
| R-09 | Privacidad | Guardar o mostrar imágenes del rostro. | Baja | Alto | No se guardan imágenes; solo números (RNF-03). |
| R-10 | Legal | Uso futuro con conductores reales. | — | Alto | En Colombia, los datos biométricos son datos sensibles según la Ley 1581 de 2012: cualquier piloto exige autorización expresa y asesoría legal. |
| R-11 | Seguridad | Probar el sistema conduciendo. | Baja | Muy alto | Prohibido en el protocolo de pruebas (RNF-12). |

## 5. Decisiones del proyecto

**Estado:** aprobadas el 23/10/2026 por el mentor técnico, por delegación expresa de la dueña del producto (Liseth Roa). Los otros dos integrantes deben conocerlas en la reunión de arranque; cualquier objeción se trata con el proceso de gestión de cambios (`08`, sección 7).
| ID | Decisión propuesta | Alternativa | Estado |
|---|---|---|---|
| D-1 | Nombre: **SOMNUS AI**. | AMS-AI | **Aprobada** |
| D-2 | Motor de visión: **MediaPipe 1.1.1** (FaceLandmarker en modo video), elegido tras la prueba de humo comparativa. Los 3 PC superan los 15 FPS (de 25.3 a 29.3). dlib-bin también funcionó (22 FPS), pero con poco margen entre mirar hacia abajo y ojos cerrados, y su modelo tiene licencia no comercial. | dlib-bin | **Aprobada** (25/10/2026) |
| D-3 | Arquitectura **monitor (OpenCV) + panel (Streamlit)** comunicados por SQLite. | Todo dentro de Streamlit | **Aprobada** |
| D-4 | N2 y N3 **simulados** en pantalla con datos ficticios. | — | **Aprobada** (23/10/2026) |
| D-5 | Umbrales por defecto de `05`, calibrables el día 5. | Otros valores | **Aprobada** |
| D-6 | No guardar imágenes ni video. | — | **Aprobada** |
| D-7 | Python 3.12 en los tres computadores. | — | **Aprobada** |
| D-8 | Asignación de frentes y roles (sección 6). | Otra asignación | **Aprobada** |
| D-9 | Alcance congelado tras la aprobación: ideas nuevas a la hoja de ruta. | — | **Aprobada** |
| D-15 | Durante esta semana, cada integrante fusiona sus propios PR cuando las pruebas pasan; la revisión es posterior y no bloquea. | Revisión previa obligatoria | **Aprobada** (dueña del producto) |
| D-16 | La demostración final se hará en el PC de Liseth Roa: es quien presenta el monitor en vivo y su PC ya está medido (27–28 FPS). | Otro PC del equipo | **Aprobada** (dueña del producto, 25/10/2026) |
| D-17 | El cierre de los ojos se detecta con el **parpadeo de MediaPipe** (`SENAL_CIERRE = "parpadeo"`, umbral 0.62), no con el EAR. Con el EAR 0.21, mirar hacia abajo genera falsas alarmas en las 8 condiciones medidas. Calibrado en el PC de la demo (D-16) con 2 personas, con y sin gafas, con buena y poca luz: funciona en 6 de 8 condiciones con cualquier umbral entre 0.60 y 0.65. No detecta cierres con gafas y poca luz (limitación, PA-09). | EAR < 0.05: también 6 de 8, pero solo con ese valor exacto | **Aprobada** (dueña del producto, 27/10/2026) |
| D-18 | Se mantiene D-15 en todas las etapas: cada integrante fusiona sus propios PR cuando `pytest` pasa y la revisión es posterior. Riesgo aceptado: en la Etapa 3 el código llega a conductores reales sin revisión previa (R-10). | Revisión previa en la Etapa 3 | **Aprobada** (dueña del producto, 28/10/2026) |
| D-19 | El umbral de parpadeo sube de 0.62 a **0.64** (D-17 sigue vigente). Con la mirada muy baja de una tercera persona (Lorena, issue #64), 0.62 dio una falsa alarma en vivo. Simulando el temporizador con 10 mediciones de 3 personas: 0.62 a 0.65 pasan 8 de 10 condiciones (fallan solo gafas con poca luz, PA-09); 0.64 elimina la falsa alarma con margen. Margen estrecho: 0.03 hacia las falsas alarmas y 0.02 antes de perder cierres con gafas; la solución de fondo es la calibración personal (E2-06). | Mantener 0.62 y documentar la mirada muy baja como limitación | **Aprobada** (dueña del producto, 30/10/2026) |
| D-20 | Tras `v1.0.0`, el equipo avanza en la hoja de ruta (`09`) con dos sprints cortos, reprogramados el 21/11 porque el 17–20/11 no hubo avance (se pierde la holgura): Sprint 4 (21–23/11) E2-08 resumen por minuto (incluye guardar en la sesión la señal de detección y su umbral, pendiente del cierre de `v1.0.0`), E2-09 calidad de la señal y E3-09 geolocalización → `v1.1.0`; Sprint 5 (24–26/11) E2-10 PERCLOS y E2-11 botón Confirmar/Falsa alarma en N3 → `v1.2.0`; ensayo el 26/11 en la tarde; sustentación 27/11. Regla de corte: lo que no esté fusionado con `pytest` en verde el 26/11 a las 12:00 queda fuera de la demo y `v1.0.0` sigue como respaldo. D-9 se levanta solo para esos ítems; el resto de la hoja de ruta sigue congelado. E3-09 usa por defecto una ubicación **simulada** de `config.py` y puntos seguros reales de OpenStreetMap guardados en un CSV (la demo no depende de internet). Si al 23/11 sobra tiempo, se agrega la ubicación real del PC (servicio de ubicación de Windows, ≈ 100 m) solo con `--ubicacion windows`; si falla, vuelve a la simulada. Cada N2 guarda y muestra cuál usó (`real` o `simulada`). Condiciones para la ubicación real: consentimiento escrito de los 3 integrantes, redondeada a ≈ 100 m, guardada solo en la N2 y nunca subida a GitHub (D-6, R-10). El GPS del celular queda en la hoja de ruta. Adelantar estos ítems no significa que las fases 2A a 2C estén "listas": sus criterios (por ejemplo, E2-00) siguen pendientes. | Ubicación real por defecto (depende de la señal y del permiso de Windows en la demo); o congelar en `v1.0.0` | **Aprobada** (dueña del producto, 16/11/2026; reprogramada el 21/11/2026) |
| D-21 | Los Sprints 4 y 5 se publican juntos como `v1.2.0` y no se crea `v1.1.0`: el alcance de ambos quedó fusionado el 25/11 antes del corte (D-20), así que dos etiquetas sobre el mismo código no aportan nada. Fuera de la demo: el #81 (ubicación real de Windows) y el rediseño visual del panel (E2-12), que queda como maqueta en la hoja de ruta. | Publicar `v1.1.0` y `v1.2.0` sobre el mismo commit | **Aprobada** (dueña del producto, 26/11/2026) |
| D-22 | Excepción al corte de D-20 para una versión candidata `v1.3.0` (noche del 26/11): solo arreglos de la demo (estado de la N3 al verificar, texto del punto seguro de la N2, hora de las notificaciones de `datos_demo.py`) y un E2-12 ligero en `panel.py` y `.streamlit/config.toml` (colores, tarjetas por nivel y línea de tiempo), sin romper el contrato entre módulos (solo parámetros opcionales). Cada cambio entra a `main` por PR con `pytest` en verde. La demo se corre en el PC de Liseth desde la etiqueta `v1.2.0` (`git checkout v1.2.0`) y solo pasa a `v1.3.0` si esta supera un ensayo completo del guion al menos 4 horas antes de la sustentación; si no, se queda en `v1.2.0`. Liseth asume esa noche todos los frentes (A, B y C), incluidos `alerts.py`, `database.py`, `datos_demo.py` y `panel.py`, como cambio de responsable; se informa al equipo. | Congelar en `v1.2.0` sin más cambios | **Aprobada** (dueña del producto, 26/11/2026) |

## 6. Asignación de frentes y roles
| Frente | Integrante | Rol transversal |
|---|---|---|
| A · Monitor | **Liseth Roa** | Dueña del producto: prioriza y aprueba cambios de alcance |
| B · Alertas y datos | **Lorena Castro** | Calidad: pruebas y protocolo de pruebas |
| C · Panel | **Sebastián Gil** | Integrador: revisa *Pull Requests* y cuida que `main` funcione |

**Justificación:**
- **Liseth · Monitor:** es la parte más cercana a Ciencia de Datos (visión por computador y calibración de métricas); ya ejecutó la prueba de humo, que es la primera tarea del frente, y tiene el entorno configurado. Al ser el frente crítico, no acumula el rol de integradora.
- **Lorena · Alertas y datos:** las reglas de niveles y la base de datos son el corazón verificable del sistema; el rol de calidad encaja con su frente, que concentra la mayoría de pruebas automatizadas.
- **Sebastián · Panel:** trabaja sobre la interfaz que el equipo ya construyó y, al consumir los datos de A y B, es quien mejor ve cómo encajan las piezas; por eso asume la integración.
- **Repositorio y tablero:** los crea Liseth, que ya montó el repositorio de EduData con este método, e invita a Lorena y Sebastián. Luego asigna los *issues* a cada responsable.


