# 10 — Guion de la demo (5 a 7 minutos)

Este guion presenta el funcionamiento actual de SOMNUS AI, incluyendo la integración del monitor con MediaPipe, el registro de sesiones y eventos en SQLite, el sistema de alertas y el panel de seguimiento desarrollado en Streamlit. La distribución de las intervenciones es una propuesta y puede modificarse.

## Antes de empezar (5 minutos antes, no se cuenta en la demo)

- `git checkout main` y `git pull origin main`.
- Activar el entorno: `.venv\Scripts\activate`.
- Crear datos de demostración: `python scripts/datos_demo.py`.
- Abrir el panel: `streamlit run src/panel.py`, y dejar la pestaña lista en el navegador.
- Comprobar que la cámara no la utiliza otro programa (Teams, navegador, Cámara de Windows) y que hay buena iluminación frente al rostro. Con gafas y poca luz el sistema no detecta los cierres (medido, PA-09).
- Subir el volumen del computador, para que se oiga la alarma, y comprobar que existe `data\demo.mp4` (plan B con video).
- Tener `pytest` ejecutado previamente para mostrar el resultado sin esperar.

## Guion con tiempos

| Tiempo | Parte | Quién | Qué se dice y se muestra |
|---|---|---|---|
| 0:00 a 0:40 | 1. Presentación | Cualquiera | Nombre del proyecto (SOMNUS AI) y del equipo. Aviso: es un prototipo académico, no diagnostica somnolencia y no debe probarse conduciendo. |
| 0:40 a 1:40 | 2. El problema y la idea | Cualquiera | Los microsueños son cierres oculares de pocos segundos que el conductor no siempre percibe. La cámara analiza el rostro, usa el puntaje de parpadeo de MediaPipe para saber si los ojos están cerrados y también muestra el EAR. Si permanecen cerrados durante 2 segundos o más, se registra un evento y se activa una alarma N1. |
| 1:40 a 2:25 | 3. Cómo está hecho | Cualquiera | Dos componentes que se comunican mediante una base de datos SQLite: el monitor (OpenCV y MediaPipe) y el panel (Streamlit). El monitor registra sesiones y eventos, mientras que el sistema de alertas evalúa el escalamiento N2 y N3. Mostrar el esquema de `docs/04_arquitectura_y_datos.md`. |
| 2:25 a 4:10 | 4. Demo del panel | Sebastián | Mostrar el panel abierto (ver detalle abajo). |
| 4:10 a 5:40 | 5. Demo del monitor en vivo | Liseth | Mostrar la cámara con el EAR, el parpadeo y los FPS en pantalla. Mirar hacia abajo, como al celular: no hay alarma (D-17 y D-19). Cerrar los ojos durante aproximadamente 3 segundos: suena la alarma y el evento aparece en el panel al pulsar **Actualizar**. |
| 5:40 a 6:25 | 6. Límites y privacidad | Lorena | Con gafas y poca luz el sistema no detecta los cierres (medido en 2 personas, PA-09). El margen del umbral es estrecho: mirar muy hacia abajo lo acerca en algunas personas, y por eso se subió a 0.64 (D-19, #64). Los cabeceos pueden sacar el rostro del cuadro, y el sistema no distingue cerrar los ojos a propósito de un microsueño real. No se guardan imágenes ni videos, solo números y fechas, con alias ficticios. |
| 6:25 a 7:00 | 7. Cierre | Cualquiera | Explicar qué se logró y qué sigue de acuerdo con la hoja de ruta (`docs/09_hoja_de_ruta.md`). Preguntas. |

## Detalle de la parte 4: demo del panel (Sebastián)

1. Señalar el **aviso de prototipo**, visible sin hacer scroll.
2. **Estado de la sesión:** en curso, hora de inicio y nivel más alto (N3 con los datos de demostración).
3. **Indicadores:** 4 eventos, 2.53 s de promedio, 3.05 s de máximo y EAR mínimo 0.128. En la segunda fila, el PERCLOS (4.9 %: porcentaje de cuadros con rostro en que el ojo estaba cerrado), los eventos por hora y los minutos hasta el primer evento. Explicar que todo se calcula a partir de los registros almacenados en la base de datos.
4. **Historial:** mostrar la tabla de eventos ordenada por hora.
5. **Calidad de la señal por minuto:** el indicador dice si el último minuto fue confiable y cuántos minutos no lo fueron. Mostrar los gráficos del parpadeo promedio frente al umbral, del % de cuadros con rostro y del PERCLOS por minuto. Si la señal no es confiable (poca luz o gafas, PA-09), el panel avisa que el sistema puede no detectar los cierres.
6. **Notificaciones simuladas:** mostrar la tarjeta de llamada (N2, se activa con 3 eventos en 5 minutos), que incluye el punto seguro más cercano y la fuente de la ubicación (simulada), y la vista previa del correo al supervisor (N3, un evento nuevo dentro de los 5 minutos siguientes). En la N3, pulsar **Confirmar** o **Falsa alarma**: el estado queda guardado y se mantiene al actualizar. Aclarar que son simulaciones: no sale ninguna llamada ni correo real.
7. **Barra lateral:** "Detección de la sesión", con la señal y el umbral que usó esa sesión (parpadeo, 0.64) y la duración mínima de 2 s.
8. **Actualización de los datos de demostración:** ejecutar `python scripts/datos_demo.py` en otra terminal y pulsar **Actualizar**. Mostrar que la información de la sesión se actualiza. Aclarar que son datos de demostración y no eventos generados en vivo durante esa ejecución.

## Plan B si el monitor no funciona en la demo

Se usa la primera opción que funcione, en este orden:

1. **Video grabado (RF-03, PA-10).** Si la cámara o la luz fallan, el mismo flujo se muestra con un video grabado con buena luz:
   `python src/monitor.py --video data\demo.mp4`
   Muestra 4 cierres (N1, N1, N2 y N3) y el panel los recibe igual que con la cámara. Está disponible **solo en el computador de la demo** (D-16), donde Liseth lo verificó el 27/10 (PR #57, sesión 15). El video no se sube a GitHub (D-6).
2. **Prueba de humo.** Si el monitor integrado no arranca pero la cámara funciona: `python scripts/prueba_humo.py mediapipe`. Muestra la cámara, calcula el EAR y presenta los FPS; para salir, presionar la tecla `q`. Aclarar que comprueba el motor de visión, pero no registra sesiones ni eventos en SQLite y no demuestra por sí sola el escalamiento N1, N2 y N3.
3. **Solo el panel.** Si no hay cámara ni video, mostrar el panel con los datos preparados mediante `python scripts/datos_demo.py`.

En cualquier caso:
- Identificar siempre la información cargada mediante el script como **datos de demostración**. No presentarla como eventos producidos en vivo por el monitor.
- No simular eventos del monitor con datos falsos sin aclararlo previamente.

## Preguntas que pueden hacer
Las respuestas están en `11_preguntas_y_respuestas.md`, que es la única lista de preguntas del proyecto, para que no haya dos versiones que se contradigan. Antes de la demo, cada integrante la lee completa.
