# 10 — Guion de la demo (5 a 7 minutos)

Este guion cuenta la demo con lo que hoy funciona. Las partes que dependen del monitor (`monitor.py`, Liseth) están marcadas con **[MONITOR]** y tienen un plan B al final. Quien presenta cada parte es una propuesta y se puede cambiar.

## Antes de empezar (5 minutos antes, no se cuenta en la demo)
- `git checkout main` y `git pull origin main`.
- Activar el entorno: `.venv\Scripts\activate`.
- Crear datos de ejemplo: `python scripts/datos_demo.py`.
- Abrir el panel: `streamlit run src/panel.py`, y dejar la pestaña lista en el navegador.
- **[MONITOR]** Comprobar que la cámara no la usa otro programa (Teams, navegador, Cámara de Windows) y que hay buena luz frente a la cara: con gafas y poca luz el sistema no detecta los cierres (D-17, PA-09).
- Tener `pytest` ya ejecutado una vez, para mostrar el resultado sin esperar.
- Volumen del PC alto, para que se oiga la alarma, y comprobar que existe `data\demo.mp4` (plan B).

## Guion con tiempos

| Tiempo | Parte | Quién | Qué se dice y se muestra |
|---|---|---|---|
| 0:00 a 0:40 | 1. Presentación | Cualquiera | Nombre del proyecto (SOMNUS AI) y del equipo. Aviso: es un prototipo académico, no diagnostica somnolencia y no debe probarse conduciendo. |
| 0:40 a 1:40 | 2. El problema y la idea | Cualquiera | Los microsueños son cierres oculares de pocos segundos que el conductor no siempre percibe. La cámara estima si los ojos están cerrados con MediaPipe (puntaje de parpadeo) y muestra también el EAR. Si se mantienen cerrados 2 segundos o más, se registra un evento y suena una alarma. |
| 1:40 a 2:25 | 3. Cómo está hecho | Cualquiera | Dos programas que se comunican por una base de datos SQLite: el monitor (OpenCV y MediaPipe) y el panel (Streamlit). Mostrar el esquema de `docs/04_arquitectura_y_datos.md`. |
| 2:25 a 4:10 | 4. Demo del panel | Sebastián | Mostrar el panel abierto (ver detalle abajo). |
| 4:10 a 5:40 | 5. **[MONITOR]** Demo en vivo | Liseth | Cámara con EAR, parpadeo y FPS en pantalla; mirar hacia abajo (no hay alarma); cerrar los ojos 3 segundos; suena la alarma y aparece el evento en el panel. |
| 5:40 a 6:25 | 6. Límites y privacidad | Lorena | Con gafas y poca luz el sistema no detecta los cierres (medido en 2 personas, PA-09) y los cabeceos pueden sacar el rostro del cuadro; el sistema no distingue cerrar los ojos a propósito de un microsueño real. No se guardan imágenes ni video, solo números y fechas, con alias ficticios. |
| 6:25 a 7:00 | 7. Cierre | Cualquiera | Qué se logró y qué sigue (hoja de ruta, `docs/09_hoja_de_ruta.md`). Preguntas. |

## Detalle de la parte 4: demo del panel (Sebastián)
1. Señalar el **aviso de prototipo**, visible sin hacer scroll.
2. **Estado de la sesión:** en curso, hora de inicio y nivel más alto (N3 con los datos de ejemplo).
3. **Indicadores:** 4 eventos, 2.53 s de promedio, 3.05 s de máximo y EAR mínimo 0.128. Decir que no están escritos a mano: los calcula la base de datos.
4. **Historial:** la tabla de eventos ordenada por hora.
5. **Notificaciones simuladas:** la tarjeta de llamada (N2, se activa con 3 eventos en 5 minutos) y la vista previa del correo al supervisor (N3, un evento nuevo dentro de los 5 minutos siguientes). Aclarar que son simulaciones: no sale ninguna llamada ni correo real.
6. **Prueba de que los datos son reales:** ejecutar `python scripts/datos_demo.py` en otra terminal y pulsar **Actualizar**; la hora de inicio de la sesión cambia.

## Plan B si el monitor no funciona en la demo
1. **Video grabado (RF-03):** si fallan la cámara o la luz, usar el video grabado con buena luz:
   `python src/monitor.py --video data\demo.mp4`
   Muestra 4 cierres (N1, N1, N2 y N3) y el panel los recibe igual que con la cámara. El video está solo en el PC de la demo (D-16) y no se sube a GitHub (D-6).
2. **Si tampoco funciona el monitor:** mostrar la prueba de humo, `python scripts/prueba_humo.py mediapipe`, con la cámara, el EAR y los FPS (27 a 30 FPS medidos, objetivo 15 o más). Salir con la tecla `q`.
3. **Si no hay cámara:** el panel con `python scripts/datos_demo.py`, diciendo siempre la frase "datos de demostración".

## Preguntas que pueden hacer
- **¿Detecta somnolencia?** No. Detecta cierres oculares prolongados; no diagnostica.
- **¿Por qué el parpadeo de MediaPipe y no el EAR?** Con el EAR, mirar hacia abajo daba falsas alarmas en las 8 condiciones medidas. El puntaje de parpadeo del modelo de MediaPipe separa mejor las dos posturas: lo calibramos con 2 personas, con y sin gafas y con buena y poca luz (D-17). El EAR se sigue mostrando y guardando.
- **¿Por qué no entrenaron un modelo propio?** En una semana no hay datos suficientes para entrenarlo y validarlo bien. Es el plan de la Etapa 2, empezando por un conjunto de validación (E2-00 en `docs/09`).
- **¿Y las llamadas y correos reales?** Quedan para una etapa posterior y requieren consentimiento del conductor y asesoría legal (`docs/09`).
- **¿Por qué no apaga el vehículo?** Apagar el motor en marcha puede causar el accidente que se busca evitar. La siguiente etapa propone indicar el punto seguro más cercano para descansar (E3-09).
- **¿Qué pasa si falla la cámara?** El monitor muestra un mensaje claro y sale sin crear una sesión vacía (PA-03, probado).
