# 05 — Reglas de detección y alertas

> **Aviso que se mostrará en el panel:** *SOMNUS AI es un prototipo académico. Detecta cierres oculares prolongados, no diagnostica somnolencia ni reemplaza el descanso. Ante cualquier señal de fatiga, detente en un lugar seguro y descansa.*

## 1. Eye Aspect Ratio (EAR)
Para cada ojo se usan 6 puntos: dos extremos horizontales (p1, p4) y dos pares verticales (p2–p6, p3–p5).

```
EAR = ( |p2 − p6| + |p3 − p5| ) / ( 2 × |p1 − p4| )
```

Con el ojo abierto el EAR suele estar alrededor de 0.25 a 0.35; al cerrarse cae cerca de 0. El sistema usa el **promedio de ambos ojos**. Es la misma fórmula del código actual del equipo; con MediaPipe solo cambian los índices de los puntos, que se fijarán y documentarán en `vision.py` el día 1.

## 1b. Puntaje de parpadeo (señal por defecto, D-17)
Además de los puntos del rostro, el modelo de MediaPipe entrega puntajes de gestos entre 0 y 1 (*blendshapes*). El sistema usa el **promedio de `eyeBlinkLeft` y `eyeBlinkRight`**: cerca de 0 con el ojo abierto y alrededor de 0.70 a 0.80 con el ojo cerrado.

**Por qué reemplaza al EAR como señal de cierre:** al mirar hacia abajo el párpado baja y el EAR cae por debajo de 0.21, lo que generaba falsas alarmas. En la calibración del 27/10 (2 personas, con y sin gafas, con buena y poca luz, simulando el temporizador cuadro por cuadro), el EAR 0.21 falló en las 8 condiciones y el parpadeo funcionó en 6 de 8 con cualquier umbral entre 0.60 y 0.65; se eligió 0.62. El 28/10 una tercera persona, mirando muy hacia abajo, tuvo una falsa alarma con 0.62 (issue #64); con 10 mediciones de 3 personas, el umbral se subió a 0.64 (D-19), que funciona en 8 de 10 condiciones. Las 2 condiciones que fallan son gafas con poca luz (PA-09). El EAR se sigue calculando, mostrando y guardando como EAR mínimo de cada evento.

## 1c. Calidad de la señal (E2-09, Sprint 4)
El monitor revisa en cada cuadro los últimos `VENTANA_CALIDAD_S` segundos. La señal es **no confiable** cuando:
- menos del `UMBRAL_CALIDAD_ROSTRO` % de los cuadros tiene rostro detectado (motivo `poco_rostro`), o
- el brillo promedio de la imagen en gris es menor que `UMBRAL_CALIDAD_BRILLO` (motivo `poca_luz`).

Si se cumplen las dos, se informa `poco_rostro`. Con la señal no confiable, el monitor muestra "Condiciones no confiables" y **sigue detectando**: el aviso informa, no apaga la detección ni las alertas. Cada minuto del resumen guarda `confiable` (1 o 0). Los umbrales son propuestas y se calibran en el issue #78 con buena luz, poca luz y gafas (PA-09).

## 1d. PERCLOS y analítica de la sesión (E2-10, Sprint 5)
- **PERCLOS del minuto:** porcentaje de los cuadros con rostro en que el ojo estaba cerrado, con la misma regla del temporizador (parpadeo > `UMBRAL_PARPADEO`, D-17 y D-19). Cuenta todos los cierres, también los parpadeos normales; por eso se compara entre minutos y sesiones, no contra un valor absoluto.
- **PERCLOS de la sesión:** promedio de los minutos, ponderado por los cuadros con rostro de cada minuto.
- **Eventos por hora:** eventos de la sesión ÷ horas de sesión (hasta `fin` o hasta ahora si sigue en curso); vacío si la sesión dura menos de 1 minuto.
- **Minutos hasta el primer evento:** desde el inicio de la sesión hasta el primer evento, con 1 decimal; vacío si no hubo eventos.

## 2. Parámetros (en `config.py`)
| Parámetro | Valor por defecto | Rango sugerido | Significado |
|---|---|---|---|
| `UMBRAL_EAR` | 0.21 | 0.15 – 0.30 | Solo con `SENAL_CIERRE = "ear"`: por debajo, el ojo se considera cerrado. |
| `SENAL_CIERRE` | `"parpadeo"` | `"parpadeo"` o `"ear"` | Señal que decide si el ojo está cerrado (D-17). |
| `UMBRAL_PARPADEO` | 0.64 | 0.50 – 0.80 | Por encima, el ojo se considera cerrado. Calibrado con 3 personas (D-17 y D-19). |
| `UMBRAL_SEGUNDOS` | 2.0 | 1.0 – 3.0 | Duración mínima continua para registrar un evento. |
| `EVENTOS_PARA_N2` | 3 | 2 – 5 | Eventos necesarios para la llamada simulada. |
| `VENTANA_N2_MIN` | 5 | 3 – 15 | Ventana en minutos para contar eventos. |
| `VENTANA_N3_MIN` | 5 | 3 – 15 | Minutos después de una N2 en los que un nuevo evento escala a N3. |
| `ENFRIAMIENTO_MIN` | 5 | 3 – 15 | Minutos sin repetir el mismo nivel. |
| `VENTANA_CALIDAD_S` | 10 | 5 – 30 | Segundos que se revisan para decidir la calidad de la señal (E2-09). |
| `UMBRAL_CALIDAD_ROSTRO` | 80 | 50 – 95 | % mínimo de cuadros con rostro para que la señal sea confiable. Propuesta (issue #78). |
| `UMBRAL_CALIDAD_BRILLO` | 50 | 20 – 100 | Brillo mínimo de la imagen (0–255) para que la señal sea confiable. Propuesta (issue #78). |

El umbral de parpadeo se calibró el 27/10 (D-17). Los demás valores son **propuestas** de partida; los de escalamiento se verificaron con PA-04 y PA-05.

## 3. Niveles
| Nivel | Condición | Acción | Canal en el MVP |
|---|---|---|---|
| **N1** | Ojos cerrados ≥ 2.0 s continuos (según la señal de cierre) | Alarma sonora | Altavoz del computador |
| **N2** | ≥ 3 eventos en 5 minutos | "Llamada" con el mensaje: *Por favor, detenga el vehículo cuando sea seguro y realice una pausa activa.* | Tarjeta en el panel (simulada) |
| **N3** | ≥ 1 evento nuevo dentro de los 5 minutos siguientes a una N2 | Correo al supervisor | Vista previa en el panel (simulada, no se envía) |

### Punto seguro en la N2 (E3-09, Sprint 4)
La llamada N2 agrega el punto seguro más cercano: *"El punto seguro más cercano es {nombre} ({tipo}, a {distancia} km)."* La ubicación es simulada por defecto (`UBICACION_SIMULADA`, vía Bogotá–Tunja) y los puntos salen de `assets/puntos_seguros.csv` (OpenStreetMap), sin internet. Si el CSV no tiene puntos, la llamada queda igual que antes. La ubicación real solo se usa con `--ubicacion windows` (D-20, issue #81).

### Plantilla del correo simulado (N3)
```
Asunto: ALERTA DE POSIBLE MICROSUEÑO – Vehículo DEMO-001

Conductor: Conductor de prueba
Vehículo: DEMO-001
Fecha y hora: {fecha} {hora}
Tipo de evento: Posible microsueño
EAR mínimo: {ear_minimo}
Duración de ojos cerrados: {duracion} s
Acciones ejecutadas: alarma sonora, llamada simulada, pausa activa recomendada
Estado: PENDIENTE DE VERIFICACIÓN

Mensaje generado por un prototipo académico. No se ha enviado a ningún destinatario.
```

## 4. Ejemplo calculado
Sesión de prueba con los valores por defecto. La columna EAR mín. es el EAR más bajo de cada cierre, que se guarda en todos los modos:

| Hora | Hecho | EAR mín. | Duración | Resultado |
|---|---|---|---|---|
| 10:00:05 | Cierre | 0.142 | 2.58 s | Evento 1 → **N1** |
| 10:00:40 | Parpadeo | 0.110 | 0.25 s | Sin evento (< 2.0 s) |
| 10:01:40 | Cierre | 0.135 | 2.10 s | Evento 2 → N1 |
| 10:03:10 | Cierre | 0.150 | 3.05 s | Evento 3 → N1; 3 eventos entre 10:00:05 y 10:03:10 (3 min 5 s ≤ 5 min) → **N2** |
| 10:05:30 | Cierre | 0.128 | 2.40 s | Evento 4 → N1; han pasado 2 min 20 s desde la N2 (≤ 5 min) → **N3** |

Resumen de la sesión que debe mostrar el panel: 4 eventos; duración promedio (2.58 + 2.10 + 3.05 + 2.40) / 4 = **2.53 s**; duración máxima **3.05 s**; EAR mínimo **0.128**; nivel más alto **N3**.

Este ejemplo se convierte en las pruebas PT-10 y PT-16.

## 5. Limitaciones de las reglas
- Un cabeceo puede sacar el rostro del cuadro; en ese caso el temporizador se reinicia (RN-09) y el episodio podría no registrarse.
- Con gafas y poca luz el reflejo de la pantalla en los lentes impide detectar los cierres: el parpadeo de los ojos cerrados baja a 0.43–0.58 y el EAR sube a 0.10–0.16 (medido en 2 personas, PA-09).
- Las personas tienen formas de ojos distintas; un umbral único puede no servir para todas (el mejor umbral de parpadeo varió entre ≈ 0.60 y 0.66). Por eso es configurable, y la calibración personal está en la hoja de ruta (E2-06).
- Las reglas no distinguen entre cerrar los ojos a propósito y un microsueño real.
- El margen del umbral es estrecho: mirar muy hacia abajo acerca el parpadeo a 0.63 en algunas personas (issue #64, D-19).
- La cámara web ajusta la exposición sola: al oscurecer el cuarto (persiana abajo y pantalla con poco brillo), el brillo medido bajó solo de ≈ 131 a ≈ 100, lejos del umbral de 50 (sesiones 6 y 7, 21/11). Por eso el aviso de "poca luz" solo aparece con oscuridad extrema; el aviso que funciona en la práctica es "rostro poco visible" (E2-09, issue #78). El umbral de brillo se mantiene en 50 para no generar falsos avisos.