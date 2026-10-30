# 01 — Visión y alcance

## 1. Descripción
**SOMNUS AI** es un prototipo académico que observa al conductor con una cámara, detecta en tiempo real los cierres de los ojos con MediaPipe (puntaje de parpadeo, D-17; también calcula el EAR) y emite **alertas graduales** cuando detecta cierres oculares prolongados compatibles con un posible microsueño. Registra cada evento y los muestra en un panel con historial, estadísticas y notificaciones **simuladas** al conductor y al supervisor.

Es un **prototipo de demostración**: no diagnostica somnolencia, no está certificado como sistema de seguridad vehicular y no debe usarse mientras se conduce.

## 2. Planteamiento del problema
La fatiga al volante puede producir microsueños: cierres oculares involuntarios de pocos segundos durante los cuales el conductor pierde el control de la situación. El conductor no siempre percibe estos episodios, y las empresas de transporte suelen enterarse de ellos solo después de un incidente.

> **Supuesto:** las empresas de transporte valorarían una alerta temprana con trazabilidad de eventos. **Pendiente de validar** con al menos un responsable de flota o de seguridad vial.

## 3. Justificación
- **Académica:** integra visión por computador, procesamiento en tiempo real, reglas de decisión, persistencia de datos, interfaz y pruebas.
- **Social:** la somnolencia es un factor de riesgo reconocido en seguridad vial; un aviso oportuno puede motivar una pausa.
- **Técnica:** el puntaje de parpadeo de MediaPipe y la métrica EAR son explicables y se calculan con bibliotecas abiertas, sin entrenar un modelo propio.

## 4. Objetivos

### Objetivo general
Desarrollar en una semana un prototipo que detecte cierres oculares prolongados mediante visión por computador, emita alertas graduales y registre los eventos en un panel de seguimiento con notificaciones simuladas.

### Objetivos específicos
| ID | Objetivo | Responsable | Verificable con |
|---|---|---|---|
| OE-1 | Detectar en tiempo real los cierres de los ojos desde la cámara (puntaje de parpadeo y EAR) y medir su duración. | Liseth (A) | PT-01 a PT-05, PA-01, PA-02 |
| OE-2 | Clasificar los eventos en tres niveles de alerta con reglas configurables. | Lorena (B) | PT-06 a PT-11 |
| OE-3 | Registrar sesiones, eventos y notificaciones en SQLite. | Lorena (B) | PT-12 a PT-14 |
| OE-4 | Mostrar estado, historial, estadísticas y notificaciones simuladas en un panel Streamlit. | Sebastián (C) | PT-15, PT-16, PA-04 a PA-06 |
| OE-5 | Validar el prototipo con pruebas automatizadas y pruebas controladas documentadas. | Equipo | Informe de pytest y PA |

## 5. Alcance del MVP (1 semana)

### Incluido
1. **Monitor en tiempo real** (ventana de OpenCV): cámara, detección facial con MediaPipe, puntaje de parpadeo y EAR por cuadro, medición de duración de ojos cerrados, alarma sonora (N1).
2. **Motor de alertas:** niveles N1, N2 y N3 con umbrales configurables.
3. **Registro:** sesiones, eventos y notificaciones en SQLite.
4. **Panel** (Streamlit): estado de la sesión, historial, estadísticas reales, tarjeta de llamada simulada (N2) y vista previa del correo al supervisor (N3).
5. **Pruebas** con pytest para el EAR, el parpadeo, la medición de duración, las reglas de niveles, la base de datos y el monitor.
6. **Documentación** y demostración.

### Incluido si sobra tiempo (S/C)
- Procesar un **archivo de video** grabado en lugar de la cámara (S). **Hecho** (RF-03, issue #19): es el plan B de la demo.
- Lectura en voz alta del mensaje de la llamada simulada (C).
- Exportar el historial a CSV (C).

### Excluido (W) — ver `09_hoja_de_ruta.md`
- Llamadas reales (Twilio), envío real de correos y cualquier servicio en la nube.
- Detección de celular, cinturón de seguridad, telemetría y perfil de riesgo del conductor.
- Inicio de sesión de usuarios y gestión de flotas.
- Modelo propio entrenado y diagnóstico médico.
- Guardar imágenes o video del conductor.

## 6. Limitaciones
- La detección depende de la iluminación, el ángulo de la cámara, las gafas y la forma de los ojos; puede producir falsos positivos y falsos negativos. Con gafas y poca luz no detecta los cierres (medido en 2 personas, PA-09).
- Los umbrales por defecto (parpadeo 0.64 y 2 segundos, D-17 y D-19) se calibraron con 3 personas en el PC de la demo: son puntos de partida, no valores validados.
- Las pruebas se hacen con personas que **simulan** cerrar los ojos, frente al computador o con el vehículo estacionado. Nunca conduciendo.
- Las notificaciones de N2 y N3 son simuladas: no salen del computador.
- El sistema solo observa los ojos; no mide otros signos de fatiga como bostezos o cabeceos.

## 7. Actores
| Actor | Descripción | En el MVP |
|---|---|---|
| Conductor de prueba | Persona frente a la cámara que simula episodios. | Recibe la alarma sonora y la llamada simulada. |
| Operador del prototipo | Integrante del equipo que inicia el monitor y el panel. | Configura, inicia y finaliza sesiones. |
| Supervisor (simulado) | Responsable de flota que recibiría el aviso de N3. | Solo existe como destinatario del correo simulado. |
| Evaluador | Docente o jurado de la demostración. | Observa el panel. |

## 8. Modelo de valor (propuesta)
| Elemento | Propuesta | Estado |
|---|---|---|
| Segmento | Empresas de transporte de carga y pasajeros | Supuesto |
| Propuesta de valor | Alerta temprana de microsueño con trazabilidad de eventos para el supervisor | Supuesto |
| Forma de ingreso futura | Licencia por vehículo o suscripción mensual | Pendiente de validar |
| Condición previa | Consentimiento del conductor y política de uso de datos | Obligatoria antes de cualquier piloto |

## 9. Contradicciones encontradas en los materiales previos y su resolución propuesta
| ID | Situación | Problema | Resolución propuesta |
|---|---|---|---|
| C-1 | Tres nombres: SOMNUS AI, AMS-AI y PROYECTO SOMNUS. | Confusión en documentos y repositorio. | Usar **SOMNUS AI** (D-1), que es el nombre del código. |
| C-2 | El alcance menciona una base descargada de GitHub; el código usa dlib. | Dos caminos técnicos distintos. | Usar **MediaPipe** y reutilizar la interfaz y el cálculo del EAR del código actual (D-2). |
| C-3 | El código analiza fotos sueltas (`st.camera_input`). | No permite medir "ojos cerrados más de 2 segundos". | Monitor en video continuo con OpenCV (D-3). |
| C-4 | El código evita video en Streamlit por errores "React/removeChild". | El video continuo dentro de la página falla. | Separar el sistema en **monitor (OpenCV)** y **panel (Streamlit)** comunicados por SQLite (D-3). |
| C-5 | El PDF propone llamadas con Twilio y correos con nombre y placa reales. | Contradice el alcance (sin nube ni monitoreo laboral) y expone datos personales. | Notificaciones **simuladas** con datos ficticios (D-4, aprobada). |
| C-6 | El Nivel 2 llama por teléfono al conductor mientras conduce. | Una llamada puede distraer en el momento de mayor riesgo. | Llamada simulada en pantalla con mensaje de pausa activa; en un producto real se usaría audio en el vehículo, no el celular. |
| C-7 | El código muestra estados fijos ("ACTIVO", "SISTEMA OPERATIVO", "0,00 s"). | Información falsa para quien evalúa. | Todos los estados e indicadores del panel se calculan con datos reales (RF-16, RNF-07). |
| C-8 | El modelo de dlib pesa ~100 MB. | No debe subirse a GitHub. | Con MediaPipe no se necesita; si se vuelve a dlib, el archivo va en `.gitignore`. |
| C-9 | El código propone celular, cinturón y telemetría como próximas etapas. | Imposible en una semana. | Hoja de ruta (`09`). |
| C-10 | Alcance completo frente a **1 semana**. | Riesgo alto de no terminar. | MoSCoW estricto, plan día a día y plan de simplificación (`07`). |

## 10. Registro de cambios
| Versión | Fecha | Cambio | Origen |
|---|---|---|---|
| 0.1 | 23/10/2026 | Primera versión consolidada a partir de los materiales del equipo. | Propuesta del mentor |
| 1.0 | 23/10/2026 | Aprobación de D-1 a D-9 (D-2 condicionada a la prueba de humo); frente C asignado a Liseth Roa; alcance congelado. **Línea base aprobada.** | Delegación de la dueña del producto |
| 1.1 | 23/10/2026 | Asignación final de frentes y roles: Liseth Roa (A), Lorena Castro (B), Sebastián Gil (C). | Decisión de la dueña del producto |
| 1.2 | 23/10/2026 | Liseth crea el repositorio, el tablero y los *issues*; Sebastián mantiene el rol de integrador. | Decisión de la dueña del producto |
| 1.3 | 23/10/2026 | Estructura del proyecto creada: repositorio nuevo que reutiliza partes del prototipo inicial, guardado en `referencia/`. D-2 se decidirá con una prueba de humo comparativa (MediaPipe frente a dlib-bin), porque el equipo ya instaló dlib-bin sin compilar. | Revisión del código existente |
| 1.4 | 25/10/2026 | D-2 aprobada: MediaPipe 1.1.1 tras la prueba de humo en los 3 PC (de 25.3 a 29.3 FPS). Se registran D-15 (cada integrante fusiona sus propios PR cuando pytest pasa) y D-16 (la demo se hará en el PC de Liseth). Cierre del Sprint 0. | Prueba de humo (issues #1, #2 y #3) y decisión de la dueña del producto |
| 1.5 | 27/10/2026 | D-17: el cierre de los ojos se detecta con el parpadeo de MediaPipe (umbral 0.62) y no con el EAR, por las falsas alarmas al mirar hacia abajo. Calibrado con 2 personas, con y sin gafas, y con buena y poca luz; con gafas y poca luz no detecta los cierres (limitación, PA-09). Cambia RN-01 y el contrato de `vision.py` y `timer.py`. | Medición del issue #15 y decisión de la dueña del producto |
| 1.6 | 28/10/2026 | D-18: se mantiene D-15 (revisión posterior) en todas las etapas. Hoja de ruta reorganizada por fases con criterio de "lista", ideas nuevas de analítica, panel de flota, marco legal y geolocalización (E3-09). Nueva guía `rutina_de_trabajo.md`. | Decisión de la dueña del producto y hallazgos de la semana |
| 1.7 | 30/10/2026 | D-19: el umbral de parpadeo sube de 0.62 a 0.64 para evitar la falsa alarma al mirar muy hacia abajo (issue #64). Calibrado con 3 personas y 10 mediciones. | Hallazgo de calidad de Lorena y decisión de la dueña del producto |

