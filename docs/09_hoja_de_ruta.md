# 09 — Hoja de ruta

> Propuestas de evolución, no compromisos. Requieren validación técnica, legal y con usuarios.

```mermaid
flowchart LR
    E1["Etapa 1 — MVP académico<br/>(esta semana)"] --> E2["Etapa 2 — Prototipo ampliado"]
    E2 --> E3["Etapa 3 — Piloto con flota"]
```

## Etapa 2 — Prototipo ampliado
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E2-01 | Llamada real con un servicio de telefonía programable (por ejemplo Twilio) y texto a voz | Evaluación de costos y privacidad |
| E2-02 | Envío real de correo al supervisor | Consentimiento del conductor; datos mínimos |
| E2-03 | Otras señales: bostezos, cabeceo, dirección de la mirada, PERCLOS | Motor de visión estable |
| E2-04 | Motor de riesgo que combine varias señales | E2-03 |
| E2-05 | Respuesta del conductor por voz o botón físico para cancelar el escalamiento | Diseño que no distraiga |
| E2-06 | Calibración personal del umbral al inicio de cada sesión | — |

## Etapa 3 — Piloto con flota
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E3-01 | Detección de uso de celular y cinturón de seguridad | Modelos adicionales y validación |
| E3-02 | Integración con telemetría del vehículo | Acuerdos con la empresa |
| E3-03 | Panel de flota con varios vehículos y supervisores | Autenticación y roles |
| E3-04 | Ejecución en hardware embebido en el vehículo | Pruebas de rendimiento |
| E3-05 | Perfil de riesgo del conductor | Política ética clara: apoyo y descanso, nunca sanciones automáticas |

### Condiciones para cualquier uso real
- Autorización previa, expresa e informada de los conductores: en Colombia los datos biométricos son datos sensibles (Ley 1581 de 2012).
- Asesoría legal y política de retención y borrado de datos.
- Validación con pruebas controladas y con expertos en seguridad vial.
- El sistema sigue siendo un apoyo; no sustituye el descanso ni los sistemas certificados.
