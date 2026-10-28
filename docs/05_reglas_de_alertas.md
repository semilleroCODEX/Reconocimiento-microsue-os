# 05 — Reglas de detección y alertas

> **Aviso que se mostrará en el panel:** *SOMNUS AI es un prototipo académico. Detecta cierres oculares prolongados, no diagnostica somnolencia ni reemplaza el descanso. Ante cualquier señal de fatiga, detente en un lugar seguro y descansa.*

## 1. Eye Aspect Ratio (EAR)
Para cada ojo se usan 6 puntos: dos extremos horizontales (p1, p4) y dos pares verticales (p2–p6, p3–p5).

```
EAR = ( |p2 − p6| + |p3 − p5| ) / ( 2 × |p1 − p4| )
```

Con el ojo abierto el EAR suele estar alrededor de 0.25 a 0.35; al cerrarse cae cerca de 0. El sistema usa el **promedio de ambos ojos**. Es la misma fórmula del código actual del equipo; con MediaPipe solo cambian los índices de los puntos, que se fijarán y documentarán en `vision.py` el día 1.

## 2. Parámetros (en `config.py`)
| Parámetro | Valor por defecto | Rango sugerido | Significado |
|---|---|---|---|
| `UMBRAL_EAR` | 0.21 | 0.15 – 0.30 | Por debajo, el ojo se considera cerrado. |
| `SENAL_CIERRE` | `"ear"` | `"ear"` o `"parpadeo"` | Señal que decide si el ojo está cerrado (issue #15). |
| `UMBRAL_PARPADEO` | 0.65 | 0.50 – 0.80 | Con `SENAL_CIERRE = "parpadeo"`: por encima, el ojo se considera cerrado. Valor provisional medido el 27/10 en el PC de la demo. |
| `UMBRAL_SEGUNDOS` | 2.0 | 1.0 – 3.0 | Duración mínima continua para registrar un evento. |
| `EVENTOS_PARA_N2` | 3 | 2 – 5 | Eventos necesarios para la llamada simulada. |
| `VENTANA_N2_MIN` | 5 | 3 – 15 | Ventana en minutos para contar eventos. |
| `VENTANA_N3_MIN` | 5 | 3 – 15 | Minutos después de una N2 en los que un nuevo evento escala a N3. |
| `ENFRIAMIENTO_MIN` | 5 | 3 – 15 | Minutos sin repetir el mismo nivel. |

Los valores son **propuestas** que se calibrarán el día 5 con pruebas controladas.

## 3. Niveles
| Nivel | Condición | Acción | Canal en el MVP |
|---|---|---|---|
| **N1** | Ojos cerrados ≥ 2.0 s continuos | Alarma sonora | Altavoz del computador |
| **N2** | ≥ 3 eventos en 5 minutos | "Llamada" con el mensaje: *Por favor, detenga el vehículo cuando sea seguro y realice una pausa activa.* | Tarjeta en el panel (simulada) |
| **N3** | ≥ 1 evento nuevo dentro de los 5 minutos siguientes a una N2 | Correo al supervisor | Vista previa en el panel (simulada, no se envía) |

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
Sesión de prueba con los valores por defecto:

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
- Gafas, reflejos o poca luz alteran el EAR.
- Las personas tienen formas de ojos distintas; un umbral único puede no servir para todas. Por eso es configurable.
- Las reglas no distinguen entre cerrar los ojos a propósito y un microsueño real.
