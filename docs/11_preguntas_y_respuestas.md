# 11 — Preguntas y respuestas para la sustentación

Respuestas cortas a las preguntas probables del docente y de los invitados (issue #22). Cada respuesta indica dónde está el detalle. Si una pregunta no está aquí, se responde con lo que dice la documentación y, si no se sabe, se dice "lo anotamos y lo revisamos".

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
En una semana no había datos ni tiempo para entrenar y validar uno. Usamos un modelo ya entrenado y pusimos el esfuerzo en **medir y calibrar**: elegir la señal y el umbral con datos. Un modelo que combine varias señales está en la hoja de ruta (`09`, E2-03 y E2-04).

**¿Por qué cambiaron del EAR al parpadeo?**
Con el EAR (apertura del ojo) y umbral 0.21, mirar hacia abajo se confundía con ojos cerrados: falló en las 8 condiciones medidas. Con el puntaje de parpadeo y umbral 0.62 funcionó en 6 de 8, y es estable entre 0.60 y 0.65. Decisión D-17. Ver `07`, sección 5.

**¿Cómo se midió?**
Con `scripts/medir_ojos.py`: 2 personas, con y sin gafas, con buena y poca luz, en tres posturas (de frente, mirando abajo y ojos cerrados). Luego se simuló el temporizador cuadro por cuadro. Ver `progreso.md` del 27/10.

**¿Cómo funcionan las alertas?**
N1: alarma con 2 s de ojos cerrados. N2: llamada simulada con 3 eventos en 5 minutos. N3: correo simulado al supervisor con un evento más en los 5 minutos siguientes a una N2. Un mismo nivel no se repite antes de 5 minutos. Ver `05`, sección 3.

**¿Por qué dos programas y una base de datos?**
El monitor (OpenCV y MediaPipe) y el panel (Streamlit) se comunican por SQLite. Así se evitan los problemas de video dentro de Streamlit y el equipo pudo trabajar en paralelo con un contrato entre módulos. Decisión D-3. Ver `04`, secciones 1 y 2.

**¿Qué tan rápido es?**
Unos 29 cuadros por segundo con buena luz y 18 a 24 con poca luz; la meta era 15 o más (PA-08). Ver el README.

## 3. Calidad y pruebas

**¿Cómo saben que funciona?**
- 55 pruebas automáticas con pytest: EAR, temporizador, reglas de alertas, base de datos y monitor sin cámara. Las 16 planeadas (PT-01 a PT-16) están implementadas.
- 8 de 9 pruebas de aceptación con cámara superadas, y la novena (PA-09) documentada como limitación.
- El escalamiento N2 y N3 se verificó en vivo en dos computadores (#16).
Ver `06` y el issue #20.

**¿Encontraron errores?**
Sí, y quedaron corregidos con una prueba que los protege. Por ejemplo: el EAR daba falsas alarmas al mirar hacia abajo (origen de D-17), y si una escritura fallaba la base de datos quedaba bloqueada (PR #65). Ver `progreso.md`.

**¿Cuáles son los límites?**
- Con gafas y poca luz no detecta el cierre, por el reflejo de la pantalla en los lentes (PA-09).
- No distingue un cierre voluntario de un microsueño real.
- Un cabeceo puede sacar el rostro del cuadro.
- Mirar muy hacia abajo puede acercarse al umbral (#64, en análisis).
Ver `05`, sección 5, y el README.

## 4. Privacidad y ética

**¿Qué datos guardan?**
Solo números y fechas: EAR, duración y nivel de cada evento. No se guardan imágenes ni video (D-6), y el conductor y el vehículo usan alias ficticios (RNF-04). Ver `04`, sección 5.

**¿Las alertas sancionan al conductor?**
No. Son de apoyo: el mensaje siempre es detenerse en un lugar seguro y descansar. Ninguna alerta genera sanciones ni decisiones automáticas (RN-08).

**¿Qué haría falta para usarlo de verdad?**
Autorización previa, expresa e informada del conductor, porque en Colombia los datos biométricos son sensibles (Ley 1581 de 2012); asesoría legal; una política de retención y borrado; y validación con pruebas controladas y expertos en seguridad vial. Ver `09`.

## 5. El futuro

**¿Qué sigue?**
Calibrar el umbral para cada persona al iniciar la sesión, sumar señales (bostezos, cabeceo, dirección de la mirada, PERCLOS) y un motor de riesgo que las combine. Ver `09`, etapa 2.

**¿Telemetría y geolocalización?**
Son una **propuesta**, no un compromiso. Telemetría: velocidad en el momento del evento, horas continuas al volante y frenadas bruscas, para estimar el riesgo (`09`, E3-02). Geolocalización: dónde ocurre cada evento, mapa de tramos con más eventos y sugerir el punto seguro más cercano para la pausa. Ambas exigen consentimiento y datos mínimos, porque combinan ubicación con datos biométricos.

**¿Llamadas y correos reales?**
Quedan para una etapa posterior (`09`, E2-01 y E2-02), con evaluación de costos, consentimiento del conductor y asesoría legal. En el MVP son simulados (D-4).
