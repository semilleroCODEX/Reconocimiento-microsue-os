# 06 — Plan de pruebas y criterios de aceptación

## 1. Estrategia
| Nivel | Herramienta | Qué cubre |
|---|---|---|
| Unitarias | pytest | EAR, parpadeo, temporizador, reglas de niveles, base de datos y monitor. Usan valores y tiempos inventados, sin cámara. |
| Integración | pytest + SQLite temporal | Flujo evento → nivel → notificación guardada. |
| Aceptación manual | Lista PA | Demostración completa con cámara o video. El paso a paso está en `rutina_de_trabajo.md`, sección 2. |

**Clave para probar sin cámara:** el temporizador recibe el tiempo como parámetro (`ahora`), así las pruebas simulan "2.5 segundos con los ojos cerrados" en milisegundos.

**Protocolo de seguridad (RNF-12):** las pruebas con personas se hacen sentados frente al computador, simulando cierres de ojos. **Nunca** conduciendo ni induciendo cansancio real.

## 2. Pruebas automatizadas
| ID | Responsable | Descripción | Resultado esperado | RF/RN |
|---|---|---|---|---|
| PT-01 | A | EAR de un ojo con puntos conocidos (abierto). | Valor igual al cálculo manual (tolerancia 0.001). | RF-05 |
| PT-02 | A | EAR con distancia horizontal 0. | Devuelve 0.0 sin error. | RF-05 |
| PT-03 | A | Temporizador: EAR bajo durante 1.5 s y luego alto. | Sin evento (parpadeo largo). | RN-02 |
| PT-04 | A | Temporizador: EAR bajo durante 2.5 s. | `evento_nuevo` verdadero una sola vez, al llegar a 2.0 s. | RF-06, RF-07, RN-04 |
| PT-05 | A | Temporizador: EAR `None` (sin rostro) a mitad de un cierre. | Se reinicia; no hay evento. | RN-09 |
| PT-06 | B | 2 eventos en 5 min. | `evaluar_nivel` devuelve `None`. | RN-05 |
| PT-07 | B | 3 eventos en 5 min. | Devuelve `"N2"`. | RF-10, RN-05 |
| PT-08 | B | 3 eventos en 7 min (el primero fuera de la ventana). | Devuelve `None`. | RN-05 |
| PT-09 | B | Evento 2 min después de una N2. | Devuelve `"N3"`. | RF-11, RN-06 |
| PT-10 | B | Secuencia del ejemplo de `05`. | N2 en el evento 3 y N3 en el evento 4. | RF-10, RF-11 |
| PT-11 | B | Evento nuevo 3 min después de una N3. | Devuelve `None`: no repite el nivel (enfriamiento). | RN-07 |
| PT-12 | B | Crear y cerrar una sesión. | `fin` queda registrado. | RF-01, RF-14 |
| PT-13 | B | Registrar evento y cerrarlo con duración. | Valores recuperados iguales a los guardados. | RF-14 |
| PT-14 | B | Registrar notificación N3. | Tipo `correo_simulado` y estado `pendiente_verificacion`. | RF-12 |
| PT-15 | B/C | `obtener_resumen` sin eventos. | Ceros y "sin eventos", sin errores. | RF-16 |
| PT-16 | B/C | `obtener_resumen` con los 4 eventos del ejemplo. | Promedio 2.53 s, máximo 3.05 s, EAR mínimo 0.128, nivel N3. | RF-16 |

### Pruebas automatizadas agregadas durante la integración
| Archivo | Responsable | Qué prueba | RF/RN |
|---|---|---|---|
| `test_vision.py` | A | `calcular_parpadeo` promedia ambos ojos e ignora otros gestos; sin rostro, `parpadeo` es `None`. | RF-05, D-17 |
| `test_timer.py` | A | Mirar hacia abajo da falsa alarma con el EAR 0.21 pero no con el parpadeo 0.64; la mirada muy baja del issue #64 tampoco; un cierre real con parpadeo genera un evento y guarda el EAR mínimo. | RN-01, D-17, D-19 |
| `test_config.py` | A | `SENAL_CIERRE` es "ear" o "parpadeo" y `UMBRAL_PARPADEO` está entre 0.50 y 0.80. | RF-13 |
| `test_monitor.py` | A | Estado en pantalla y FPS; N1 una vez por evento; N2 en el evento 3 y N3 en el 4, con el correo al cerrarse el evento; sesión finalizada; espera del video y fuente guardada. | RF-03, RF-07, RF-08, RF-12 |
| `test_database.py` | B | `obtener_resumen` ignora un evento abierto (sin duración) y no da error. | RF-16 |

## 3. Pruebas de aceptación manual
| ID | Escenario | Criterio de aceptación |
|---|---|---|
| PA-01 | Iniciar el monitor y mirar a la cámara con los ojos abiertos. | Se ven el rostro, el EAR y el parpadeo, "Ojos abiertos" y los FPS. |
| PA-02 | Cerrar los ojos 3 segundos. | Suena la alarma a los 2 s; el panel muestra el evento con duración ≈ 3 s. |
| PA-03 | Iniciar el monitor sin cámara (o con la cámara ocupada). | Mensaje claro y cierre ordenado. |
| PA-04 | Provocar 3 cierres de 2.5 s en menos de 5 minutos. | El panel muestra la llamada simulada (N2). |
| PA-05 | Provocar un cuarto cierre en los 5 minutos siguientes. | El panel muestra la vista previa del correo (N3) con datos ficticios. |
| PA-06 | Revisar todas las pantallas. | Aviso de prototipo visible; textos en español correcto; ningún indicador fijo. |
| PA-07 | Parpadear normalmente durante 1 minuto. | No se registra ningún evento. |
| PA-08 | Medir FPS en los tres computadores. | Valor registrado en el README (objetivo ≥ 15). |
| PA-09 | Repetir PA-02 con gafas y con poca luz. | Resultado documentado como limitación, funcione o no. |
| PA-10 | Procesar un video grabado: `python src/monitor.py --video data\demo.mp4`. | Los cierres del video generan los mismos eventos y alertas que con la cámara; el panel los muestra; la sesión guarda la ruta del video como fuente. |

## 4. Matriz de trazabilidad
| RF | CU | Pruebas |
|---|---|---|
| RF-01 | CU-01, CU-07 | PT-12, PA-01 |
| RF-02 | CU-01 | PA-01 |
| RF-03 | CU-01 | `test_monitor.py`, PA-10 |
| RF-04 | CU-02 | PT-05, PA-01 |
| RF-05 | CU-02 | PT-01, PT-02, `test_vision.py`, PA-01 |
| RF-06 | CU-02 | PT-03, PT-04, `test_timer.py` |
| RF-07 | CU-02 | PT-04, PA-02 |
| RF-08 | CU-02 | PA-02 |
| RF-09 | CU-02 | PA-08 |
| RF-10 | CU-03 | PT-07, PT-10, PA-04 |
| RF-11 | CU-04 | PT-09, PT-10, PA-05 |
| RF-12 | CU-03, CU-04 | PT-14 |
| RF-13 | CU-06 | Revisión de `config.py` |
| RF-14 | CU-01 a CU-04 | PT-12, PT-13 |
| RF-15 | CU-05 | PA-06 |
| RF-16 | CU-05 | PT-15, PT-16 |
| RF-17 | CU-05 | PA-02 |
| RF-18 | CU-03 | PA-04 |
| RF-19 | CU-04 | PA-05 |
| RF-20 | CU-05 | PA-02 |
| RF-21 | CU-05 | PA-06 |
| RF-22 | CU-05 | Manual (si se implementa) |
