# 11 — Preguntas y respuestas para la sustentación

Respuestas cortas a las preguntas probables del docente y de los invitados (issue #22). Cada respuesta indica dónde está el detalle. Si una pregunta no está aquí, se responde con lo que dice la documentación y, si no se sabe, se dice "lo anotamos y lo revisamos". Esta es la única lista de preguntas del proyecto: `10` remite a ella.

## 1. El proyecto

**¿Qué es SOMNUS AI?**
Un prototipo académico que observa al conductor con una cámara, detecta cierres de ojos prolongados (2 s o más) compatibles con un posible microsueño, emite alertas graduales (N1, N2 y N3) y registra los eventos en un panel. Ver `01`, sección 1.

**¿Detecta somnolencia?**
No. Detecta cierres de ojos prolongados. No diagnostica somnolencia ni reemplaza el descanso. Ver `01`, sección 6.

**¿Para quién es?**
Para conductores y empresas de transporte. Que las empresas valorarían una alerta temprana con registro de eventos es un **supuesto pendiente de validar** con un responsable de flota. Ver `01`, sección 2.

**¿Se probó conduciendo?**
Nunca. Todas las pruebas se hacen sentados frente al computador, simulando los cierres (RNF-12). Ver `06`, sección 1.

## 2. La parte técnica y la IA

**¿Qué hace la IA?**
MediaPipe Face Landmarker, un modelo ya entrenado, ubica 478 puntos del rostro y entrega puntajes como el de parpadeo (de 0 a 1). Con eso decidimos si los ojos están cerrados; un temporizador mide cuánto tiempo siguen así. Ver `04` y `05`.

**¿Por qué no entrenaron un modelo propio?**
En una semana no había datos ni tiempo para entrenar y validar uno. Usamos un modelo ya entrenado y pusimos el esfuerzo en **medir y calibrar**: elegir la señal y el umbral con datos. La hoja de ruta empieza justamente por reunir un conjunto de validación (E2-00) antes de pensar en un modelo que combine varias señales (E2-03 y E2-04). Ver `09`.

**¿Por qué cambiaron del EAR al parpadeo?**
Con el EAR (apertura del ojo) y umbral 0.21, mirar hacia abajo se confundía con ojos cerrados: falló en las 8 condiciones medidas. Con el puntaje de parpadeo funcionó en 6 de 8. Después, una tercera persona tuvo una falsa alarma mirando muy hacia abajo, y con 10 mediciones subimos el umbral a 0.64: funciona en 8 de 10 condiciones (D-17 y D-19). Ver `05`, sección 1b, y `07`, sección 5.

**¿Cómo se midió?**
Con `scripts/medir_ojos.py`: 3 personas, con y sin gafas, con buena y poca luz, en tres posturas (de frente, mirando abajo y ojos cerrados). Luego se simuló el temporizador cuadro por cuadro. Ver `progreso.md` del 27/10.

**¿Cómo funcionan las alertas?**
N1: alarma con 2 s de ojos cerrados. N2: llamada simulada con 3 eventos en 5 minutos. N3: correo simulado al supervisor con un evento más en los 5 minutos siguientes a una N2. Un mismo nivel no se repite antes de 5 minutos. Ver `05`, sección 3.

**¿Por qué dos programas y una base de datos?**
El monitor (OpenCV y MediaPipe) y el panel (Streamlit) se comunican por SQLite. Así se evitan los problemas de video dentro de Streamlit y el equipo pudo trabajar en paralelo con un contrato entre módulos. Decisión D-3. Ver `04`, secciones 1 y 2.

**¿Qué tan rápido es?**
Unos 29 cuadros por segundo con buena luz y 18 a 24 con poca luz; la meta era 15 o más (PA-08). Ver el README.

## 3. Calidad y pruebas

**¿Cómo saben que funciona?**
- 55 pruebas automáticas con pytest: EAR, parpadeo, temporizador, reglas de alertas, base de datos y monitor sin cámara. Las 16 planeadas (PT-01 a PT-16) están implementadas.
- 9 de 10 pruebas de aceptación superadas, con cámara y con video (PA-10), y la décima (PA-09) documentada como limitación.
- El escalamiento N2 y N3 se verificó en vivo en dos computadores (#16).
Ver `06` y el issue #20.

**¿Encontraron errores?**
Sí, y quedaron corregidos con una prueba que los protege. Por ejemplo: el EAR daba falsas alarmas al mirar hacia abajo (origen de D-17), con la cámara ocupada el monitor creaba una sesión vacía (PA-03), y si una escritura fallaba la base de datos quedaba bloqueada (PR #65). Ver `progreso.md`.

**¿Qué pasa si falla la cámara?**
Si está ocupada o no existe, el monitor muestra un mensaje claro y sale sin crear una sesión vacía (PA-03, probado). Si la cámara o la luz fallan en la demo, el mismo flujo se muestra con un video grabado (RF-03, PA-10). Ver `10`, plan B.

**¿Cuáles son los límites?**
- Con gafas y poca luz no detecta el cierre, por el reflejo de la pantalla en los lentes (PA-09).
- No distingue un cierre voluntario de un microsueño real.
- Un cabeceo puede sacar el rostro del cuadro.
- El margen del umbral es estrecho: mirar muy hacia abajo lo acerca en algunas personas (corregido con D-19, issue #64).
Ver `05`, sección 5, y el README.

## 4. Privacidad y ética

**¿Qué datos guardan?**
Solo números y fechas: EAR, duración y nivel de cada evento. No se guardan imágenes ni video (D-6), y el conductor y el vehículo usan alias ficticios (RNF-04). Ver `04`, sección 5.

**¿Las alertas sancionan al conductor?**
No. Son de apoyo: el mensaje siempre es detenerse en un lugar seguro y descansar. Ninguna alerta genera sanciones ni decisiones automáticas (RN-08).

**¿Por qué no apaga el vehículo si el conductor no se detiene?**
Porque apagar el motor en marcha quita la asistencia de la dirección y, en muchos vehículos, parte de la de los frenos, y el vehículo pierde velocidad de golpe: puede causar el accidente que se busca evitar. Los sistemas comerciales de alerta de somnolencia advierten, pero no toman el control. Cualquier intervención física solo podría hacerla el fabricante, con sistemas certificados de seguridad funcional (ISO 26262). En su lugar, la hoja de ruta propone indicar el punto seguro más cercano para descansar (E3-09). Ver `09`, condiciones para cualquier uso real.

**¿Qué haría falta para usarlo de verdad?**
Autorización previa, expresa e informada del conductor, porque en Colombia los datos biométricos son sensibles (Ley 1581 de 2012); asesoría legal; una política de retención y borrado; y validación con pruebas controladas y expertos en seguridad vial. Ver `09`.

## 5. El futuro

**¿Qué sigue?**
La hoja de ruta avanza por fases: primero **medir** (un conjunto de validación con al menos 10 personas, E2-00), después hacer la detección **robusta** (aviso de condiciones no confiables, calibración personal del umbral y cámara infrarroja para la noche y las gafas), luego **analizar** (PERCLOS, fatiga a lo largo de la sesión y precisión de las alertas) y, por último, **avisar a personas reales**. Ver `09`, etapa 2.

**¿Telemetría y geolocalización?**
Son una **propuesta**, no un compromiso, para la etapa de piloto con flota. Telemetría: datos del vehículo como la velocidad, por ejemplo para alertar solo con el vehículo en movimiento (`09`, E3-02). Geolocalización: sugerir en la alerta N2 el punto seguro más cercano para la pausa (estación de servicio, peaje o área de descanso) y ajustar el riesgo según el tipo de vía (`09`, E3-09). Ambas exigen consentimiento y datos mínimos, porque combinan ubicación con datos biométricos.

**¿Llamadas y correos reales?**
Quedan para una etapa posterior (`09`, E2-01 y E2-02), con evaluación de costos, consentimiento del conductor y asesoría legal. En el MVP son simulados (D-4).
