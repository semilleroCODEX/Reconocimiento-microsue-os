# 10 — Guion de la demo (5 a 7 minutos)

Este guion presenta el funcionamiento actual de SOMNUS AI, incluyendo la integración del monitor con MediaPipe, el registro de sesiones y eventos en SQLite, el sistema de alertas y el panel de seguimiento desarrollado en Streamlit. La distribución de las intervenciones es una propuesta y puede modificarse.

## Antes de empezar (5 minutos antes, no se cuenta en la demo)

* `git checkout main` y `git pull origin main`.
* Activar el entorno: `.venv\Scripts\activate`.
* Crear datos de demostración: `python scripts/datos_demo.py`.
* Abrir el panel: `streamlit run src/panel.py`, y dejar la pestaña lista en el navegador.
* Comprobar que la cámara no la utiliza otro programa (Teams, navegador, Cámara de Windows) y que hay buena iluminación frente al rostro. Con gafas y poca luz el sistema puede presentar dificultades para detectar los cierres (D-17, PA-09).
* Tener `pytest` ejecutado previamente para mostrar el resultado sin esperar.

## Guion con tiempos

| Tiempo      | Parte                       | Quién      | Qué se dice y se muestra                                                                                                                                                                                                                                                                                                        |
| ----------- | --------------------------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0:00 a 0:40 | 1. Presentación             | Cualquiera | Nombre del proyecto (SOMNUS AI) y del equipo. Aviso: es un prototipo académico, no diagnostica somnolencia y no debe probarse conduciendo.                                                                                                                                                                                      |
| 0:40 a 1:40 | 2. El problema y la idea    | Cualquiera | Los microsueños son cierres oculares de pocos segundos que el conductor no siempre percibe. La cámara analiza los puntos faciales con MediaPipe, calcula el EAR y estima si los ojos están cerrados. Si permanecen cerrados durante 2 segundos o más, se registra un evento y se activa una alarma N1.                          |
| 1:40 a 2:25 | 3. Cómo está hecho          | Cualquiera | Dos componentes que se comunican mediante una base de datos SQLite: el monitor (OpenCV y MediaPipe) y el panel (Streamlit). El monitor registra sesiones y eventos, mientras que el sistema de alertas evalúa el escalamiento N2/N3. Mostrar el esquema de `docs/04_arquitectura_y_datos.md`.                                   |
| 2:25 a 4:10 | 4. Demo del panel           | Sebastián  | Mostrar el panel abierto (ver detalle abajo).                                                                                                                                                                                                                                                                                   |
| 4:10 a 5:40 | 5. Demo del monitor en vivo | Liseth     | Mostrar la cámara con EAR y FPS en pantalla. Cerrar los ojos durante aproximadamente 3 segundos; comprobar la activación de la alarma y la aparición del evento en el panel.                                                                                                                                                    |
| 5:40 a 6:25 | 6. Límites y privacidad     | Lorena     | Con gafas y poca luz el sistema puede presentar dificultades para detectar los cierres (medido en 2 personas, PA-09) y los cabeceos pueden sacar el rostro del cuadro. El sistema no distingue cerrar los ojos a propósito de un microsueño real. No se guardan imágenes ni videos, solo números y fechas, con alias ficticios. |
| 6:25 a 7:00 | 7. Cierre                   | Cualquiera | Explicar qué se logró y qué sigue de acuerdo con la hoja de ruta (`docs/09_hoja_de_ruta.md`). Preguntas.                                                                                                                                                                                                                        |

## Detalle de la parte 4: demo del panel (Sebastián)

1. Señalar el **aviso de prototipo**, visible sin hacer scroll.
2. **Estado de la sesión:** en curso, hora de inicio y nivel más alto (N3 con los datos de demostración).
3. **Indicadores:** 4 eventos, 2.53 s de promedio, 3.05 s de máximo y EAR mínimo 0.128. Explicar que los indicadores se calculan a partir de los registros almacenados en la base de datos.
4. **Historial:** mostrar la tabla de eventos ordenada por hora.
5. **Notificaciones simuladas:** mostrar la tarjeta de llamada (N2, se activa con 3 eventos en 5 minutos) y la vista previa del correo al supervisor (N3, un evento nuevo dentro de los 5 minutos siguientes). Aclarar que son simulaciones: no sale ninguna llamada ni correo real.
6. **Actualización de los datos de demostración:** ejecutar `python scripts/datos_demo.py` en otra terminal y pulsar **Actualizar**. Mostrar que la información de la sesión se actualiza. Aclarar que son datos de demostración y no eventos generados en vivo durante esa ejecución.

## Plan B si el monitor integrado no funciona en la demo

* Si la cámara sigue disponible, ejecutar la prueba de humo: `python scripts/prueba_humo.py mediapipe`. Esta herramienta muestra la cámara, calcula el EAR y presenta los FPS. Para salir, presionar la tecla `q`.
* Aclarar que la prueba de humo comprueba el funcionamiento del motor de visión, pero no registra sesiones ni eventos en SQLite y tampoco demuestra por sí sola el escalamiento N1/N2/N3.
* Si la cámara no está disponible, no utilizar la prueba de humo. En ese caso, mostrar el panel con los datos preparados mediante `python scripts/datos_demo.py`.
* Identificar siempre la información cargada mediante el script como **datos de demostración**. No presentarla como eventos producidos en vivo por el monitor.
* No simular eventos del monitor con datos falsos sin aclararlo previamente.

## Preguntas que pueden hacer

* **¿Detecta somnolencia?** No. Detecta cierres oculares prolongados; no diagnostica.
* **¿Por qué EAR y no un modelo entrenado?** Es simple, explicable y se calcula con bibliotecas abiertas (`docs/01`).
* **¿Y las llamadas y correos reales?** Quedan para una etapa posterior y requieren consentimiento del conductor y asesoría legal (`docs/09`).
* **¿Qué pasa si falla la cámara?** El monitor debe mostrar un mensaje claro y cerrar ordenadamente (RNF-05).

## Alternativa adicional con video (RF-03, pendiente de disponibilidad)

Si el equipo consigue y verifica un video de demostración con buena iluminación, se podrá utilizar el modo de reproducción del monitor:

`python src/monitor.py --video data\demo.mp4`

Antes de utilizar esta alternativa, comprobar que `data\demo.mp4` exista en el computador de la presentación y que su contenido haya sido validado.

El video no debe subirse a GitHub, de acuerdo con la decisión D-6. Esta alternativa queda pendiente de conseguir y verificar; no debe considerarse disponible para la demostración hasta realizar esa comprobación.
