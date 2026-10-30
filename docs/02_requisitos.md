# 02 — Requisitos

Requisitos aprobados como línea base el 23/10/2026 (`01`, sección 10). Los cambios posteriores se registran en el registro de cambios de `01`.

## 1. Requisitos funcionales

### Monitor — Liseth (A)
| ID | Requisito | Prioridad | CU |
|---|---|---|---|
| RF-01 | El operador debe poder iniciar y finalizar una sesión de monitoreo; el sistema registra la hora de inicio y de fin. | M | CU-01, CU-07 |
| RF-02 | El monitor debe leer cuadros de la cámara del computador. | M | CU-01 |
| RF-03 | El monitor debe poder leer un archivo de video en lugar de la cámara. | S | CU-01 |
| RF-04 | El monitor debe detectar el rostro con MediaPipe y mostrar "Rostro no detectado" cuando no lo encuentre. | M | CU-02 |
| RF-05 | El monitor debe calcular el EAR y el puntaje de parpadeo de ambos ojos en cada cuadro y mostrarlos en la ventana. | M | CU-02 |
| RF-06 | El monitor debe medir en segundos la duración continua de los ojos cerrados, según la señal de cierre (RN-01). | M | CU-02 |
| RF-07 | Cuando la duración alcance el umbral de tiempo, el monitor debe registrar un evento de microsueño con duración y EAR mínimo. | M | CU-02 |
| RF-08 | El monitor debe emitir una alarma sonora (N1) al detectar un evento. | M | CU-02 |
| RF-09 | El monitor debe mostrar los cuadros por segundo (FPS). | S | CU-02 |

### Motor de alertas y datos — Lorena (B)
| ID | Requisito | Prioridad | CU |
|---|---|---|---|
| RF-10 | El sistema debe evaluar el nivel N2 con cada nuevo evento según las reglas de `05`. | M | CU-03 |
| RF-11 | El sistema debe evaluar el nivel N3 con cada nuevo evento según las reglas de `05`. | M | CU-04 |
| RF-12 | El sistema debe registrar cada notificación (alarma, llamada simulada, correo simulado) con fecha, tipo y contenido. | M | CU-03, CU-04 |
| RF-13 | La señal de cierre y los umbrales (parpadeo, EAR, segundos, eventos y ventanas de tiempo) deben definirse en `config.py`. | M | CU-06 |
| RF-14 | El sistema debe guardar sesiones, eventos y notificaciones en SQLite. | M | CU-01 a CU-04 |

### Panel — Sebastián (C)
| ID | Requisito | Prioridad | CU |
|---|---|---|---|
| RF-15 | El panel debe mostrar el estado de la sesión activa: en curso o finalizada, hora de inicio y nivel más alto alcanzado. | M | CU-05 |
| RF-16 | El panel debe calcular y mostrar: número de eventos, duración promedio, duración máxima y EAR mínimo de la sesión. | M | CU-05 |
| RF-17 | El panel debe mostrar el historial de eventos en una tabla ordenada por hora. | M | CU-05 |
| RF-18 | El panel debe mostrar la tarjeta de llamada simulada cuando exista una notificación N2. | M | CU-03 |
| RF-19 | El panel debe mostrar la vista previa del correo al supervisor cuando exista una notificación N3. | M | CU-04 |
| RF-20 | El panel debe actualizar los datos con un botón "Actualizar" o automáticamente cada pocos segundos. | M | CU-05 |
| RF-21 | El panel debe mostrar un aviso visible de que el sistema es un prototipo y no diagnostica somnolencia. | M | CU-05 |
| RF-22 | El panel debe permitir descargar el historial en CSV. | C | CU-05 |

## 2. Requisitos no funcionales
| ID | Categoría | Requisito | Criterio |
|---|---|---|---|
| RNF-01 | Rendimiento | El monitor debe procesar el video con fluidez suficiente para la demo. | Objetivo: ≥ 15 FPS en los tres computadores; medir y reportar el valor real. |
| RNF-02 | Precisión temporal | La duración de los cierres se mide con el reloj del sistema (`time.monotonic`) cuando se usa la cámara, y con el tiempo del propio video (número de cuadro ÷ FPS del archivo) cuando se usa un video (RF-03); nunca con el tiempo que tarda el PC en procesar cada cuadro. | Revisión de código y PT-04. |
| RNF-03 | Privacidad | No se guardan imágenes ni video; solo valores numéricos y fechas. | Revisión de la base de datos. |
| RNF-04 | Privacidad | Conductor y vehículo se identifican con alias ficticios (por ejemplo, "Conductor de prueba", "DEMO-001"). | Revisión. |
| RNF-05 | Robustez | El monitor informa con un mensaje claro si no encuentra la cámara y se cierra sin dejar procesos activos. | PA-03. |
| RNF-06 | Usabilidad | Textos en español correcto y sin mezcla de idiomas. | Revisión de pantallas. |
| RNF-07 | Veracidad | Ningún estado ni indicador del panel se escribe a mano: todos se calculan con datos. | Revisión de código. |
| RNF-08 | Mantenibilidad | Visión, temporización, alertas, base de datos e interfaz en archivos separados. | Estructura de `04`. |
| RNF-09 | Calidad | Pruebas automatizadas para EAR, temporizador, niveles y base de datos; todas pasan antes de cada *merge*. | `pytest` sin fallos. |
| RNF-10 | Portabilidad | Funciona en Windows de 64 bits con Python 3.12 en los tres computadores del equipo. | Prueba de humo del día 1. |
| RNF-11 | Reproducibilidad | Versiones de librerías fijadas en `requirements.txt`. | Instalación limpia en un computador nuevo. |
| RNF-12 | Seguridad de uso | Las pruebas se realizan frente al computador o con video grabado; nunca conduciendo. | Protocolo de pruebas (`06`). |

## 3. Reglas de negocio
| ID | Regla |
|---|---|
| RN-01 | Un ojo se considera cerrado cuando el puntaje de parpadeo de MediaPipe (promedio de ambos ojos) supera el umbral (0.64 por defecto, configurable; D-19). Alternativa configurable: EAR promedio menor que 0.21 (D-17). |
| RN-02 | Un **evento de microsueño** ocurre cuando los ojos permanecen cerrados de forma continua al menos el umbral de tiempo (2.0 s por defecto). Esto excluye los parpadeos normales, que duran fracciones de segundo. |
| RN-03 | Un evento termina cuando los ojos se abren. Un nuevo evento exige que los ojos se hayan abierto antes. |
| RN-04 | Cada evento genera N1 (alarma sonora) una sola vez. |
| RN-05 | N2 (llamada simulada) se activa cuando se acumulan 3 eventos en una ventana de 5 minutos. |
| RN-06 | N3 (correo simulado al supervisor) se activa cuando ocurre al menos 1 evento nuevo dentro de los 5 minutos siguientes a una N2. Representa que el conductor "no respondió" a la recomendación. |
| RN-07 | Tras una N2 o N3, ese mismo nivel no se repite durante 5 minutos, para evitar avisos en cadena. |
| RN-08 | Las alertas son auxiliares: el mensaje recomendado siempre es detenerse en un lugar seguro y descansar. Ninguna alerta genera sanciones ni decisiones automáticas sobre el conductor. |
| RN-09 | Si no se detecta rostro, el temporizador se reinicia y no se registra evento; se muestra "Rostro no detectado". |
