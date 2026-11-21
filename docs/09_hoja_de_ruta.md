# 09 — Hoja de ruta

> Propuestas de evolución, no compromisos. Requieren validación técnica, legal y con usuarios.

```mermaid
flowchart LR
    E1["Etapa 1 — MVP académico<br/>(esta semana)"] --> E2A["2A Medir"] --> E2B["2B Robustez"] --> E2C["2C Analítica"] --> E2D["2D Producto y<br/>notificaciones"]
    E2C --> E3A["3A Bases legales<br/>e infraestructura"] --> E3B["3B Piloto<br/>controlado"] --> E3C["3C Analítica<br/>de flota"] --> E3D["3D Nuevas<br/>detecciones"]
```

## Etapa 2 — Prototipo ampliado
Se avanza en cuatro fases, en orden: primero medir, después hacer la detección robusta, luego analizar y, por último, avisar a personas reales. Cada fase tiene un criterio de "lista"; los valores son una propuesta que el equipo debe confirmar.

### Fase 2A · Medir
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E2-00 | Protocolo y conjunto de datos de validación: al menos 10 personas, con y sin gafas, con buena y poca luz, y sesiones de varios minutos con cierres, parpadeos, miradas hacia abajo y miradas laterales etiquetados | Consentimiento informado; solo números (D-6) |
| E2-08 | Resumen por minuto en la base de datos: parpadeo promedio, EAR, porcentaje de cuadros con rostro y brillo de la imagen | Solo números (D-6) |

**Lista cuando:** el conjunto de E2-00 tiene al menos 10 personas etiquetadas y el monitor guarda el resumen por minuto en cada sesión.

### Fase 2B · Robustez
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E2-09 | Indicador de calidad de la señal que avise "condiciones no confiables" (poco rostro detectado, poca luz) en vez de fallar en silencio | E2-08 |
| E2-06 | Calibración personal del umbral al inicio de cada sesión | E2-00. Evidencia de D-17: el mejor umbral de parpadeo cambia entre personas (≈ 0.60 a 0.66) y con gafas |
| E2-07 | Cámara infrarroja con iluminación infrarroja: funcionar de noche y evitar los reflejos de la pantalla en las gafas | Hardware nuevo; repetir la calibración con E2-00 (resuelve la limitación de PA-09) |

**Lista cuando:** en el conjunto de validación, cero falsas alarmas al mirar hacia abajo, al menos 90 % de los cierres detectados, y aviso de "condiciones no confiables" en todos los casos en que no se detecta.

### Fase 2C · Analítica
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E2-10 | Analítica de la sesión: PERCLOS, eventos por hora y tiempo hasta el primer evento | E2-08 |
| E2-11 | Verificación de cada N3 por el supervisor (confirmada o falsa alarma), usada como etiquetas para medir la precisión y recalibrar el umbral | Botón "Confirmar" o "Falsa alarma" en el panel actual (sin roles) |
| E2-03 | Otras señales: bostezos, cabeceo, dirección de la mirada | Fase 2B lista |
| E2-04 | Motor de riesgo que combine varias señales | E2-03 y E2-10; validación con E2-00 |

**Lista cuando:** el PERCLOS y la precisión de las N3 se calculan automáticamente para cada sesión, y el motor de riesgo se evalúa contra el conjunto de E2-00.

### Fase 2D · Producto y notificaciones
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E2-12 | Rediseño del panel: tema propio, tarjetas por nivel de alerta y línea de tiempo, pensado para la vista de flota (E3-03) | Maqueta acordada con el frente C |
| E2-02 | Envío real de correo al supervisor. Primer paso posible: correo de prueba a un buzón del equipo, desactivado por defecto | Fase 2B lista; consentimiento del conductor; datos mínimos. Decisión pendiente tras las pruebas del MVP |
| E2-01 | Llamada real con un servicio de telefonía programable (por ejemplo Twilio) y texto a voz | Fase 2B lista; evaluación de costos y privacidad. Decisión pendiente tras las pruebas del MVP |
| E2-05 | Respuesta del conductor por voz o botón físico para cancelar el escalamiento | Diseño que no distraiga (C-6) |

**Lista cuando:** la precisión medida con E2-11 justifica avisar a personas reales, y existe el consentimiento de los conductores del piloto.

## Etapa 3 — Piloto con flota
Empieza cuando las fases 2B y 2C están listas: el sistema detecta de forma confiable y mide su propia precisión. Se avanza en cuatro fases, en orden: primero el marco legal y la infraestructura, después un piloto controlado, luego la analítica con datos reales y, por último, nuevas detecciones. Los valores de cada criterio son una propuesta que el equipo debe confirmar.

### Fase 3A · Bases para operar con conductores reales
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E3-00 | Marco legal y de consentimiento: autorización expresa de los conductores, política de retención y borrado de datos, y asesoría legal (Ley 1581 de 2012) | Ninguno: es lo primero de la etapa |
| E3-03 | Panel de flota: vista general con una tarjeta por vehículo (semáforo por nivel, conductor, tiempo al volante y última alerta) y vista de detalle por conductor | Base de datos central (por ejemplo PostgreSQL) en lugar de SQLite local; entidades conductor, vehículo, turno y supervisor; autenticación y roles. Se apoya en el rediseño de E2-12, si ya existe |
| E3-04 | Ejecución en hardware embebido en el vehículo | Pruebas de rendimiento; E2-07 (cámara infrarroja) |

**Lista cuando:** el marco legal está aprobado, al menos 3 vehículos de prueba envían sus datos a la base central sin pérdidas y cada supervisor ve solo su flota.

### Fase 3B · Piloto controlado
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E3-08 | Piloto controlado: pocos vehículos con conductores voluntarios durante varias semanas, con seguimiento del equipo y verificación de cada N3 (E2-11) | Fase 3A lista |
| E3-02 | Integración con telemetría del vehículo (velocidad, por ejemplo, para alertar solo con el vehículo en movimiento) | Acuerdos con la empresa; E3-08 en curso |
| E3-09 | Geolocalización: punto seguro más cercano para descansar (estación de servicio, peaje o área de descanso) en la alerta N2, y nivel de riesgo según el tipo de vía. **Adelantada en el Sprint 4 (D-20)** con ubicación simulada por defecto, puntos seguros de OpenStreetMap en un CSV y, opcional, la ubicación de Windows (`--ubicacion windows`). Siguiente paso: GPS del celular como fuente (`--ubicacion celular`, por ejemplo con una app que envíe NMEA por la red local), sin cambiar las alertas ni el panel | GPS e internet en el vehículo; consentimiento para los datos de ubicación (E3-00) |

**Lista cuando:** el piloto completa al menos 4 semanas con al menos 5 vehículos; las falsas alarmas por hora de conducción y la precisión de las N3 están medidas; y los conductores evalúan si el sistema les ayuda o les distrae.

### Fase 3C · Analítica de flota
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E3-06 | Analítica de flota: mapa de calor de eventos por hora y día, fatiga frente al tiempo al volante y tasa de escalamiento N1 → N2 → N3 | Datos del piloto (E3-08) y E2-08 |
| E3-07 | Modelo de riesgo de evento en los próximos minutos (amplía E2-04) a partir del parpadeo, el PERCLOS y el tiempo al volante | Datos etiquetados del piloto (E2-11, E3-08) y validación con expertos |
| E3-05 | Perfil de riesgo del conductor | E3-06; política ética clara: apoyo y descanso, nunca sanciones automáticas (RN-08) |

**Lista cuando:** la analítica de flota se actualiza sola con los datos del piloto y el modelo de riesgo supera, con datos que no usó para entrenarse, a la regla fija de N2 y N3.

### Fase 3D · Nuevas detecciones
| ID | Funcionalidad | Requisito previo |
|---|---|---|
| E3-01 | Detección de uso de celular y cinturón de seguridad | Modelos adicionales; validación con un conjunto propio, como E2-00 |

**Lista cuando:** cada detección nueva tiene su precisión medida en el conjunto de validación antes de activarse en el piloto.

## Condiciones para cualquier uso real
- Autorización previa, expresa e informada de los conductores: en Colombia los datos biométricos son datos sensibles (Ley 1581 de 2012).
- Asesoría legal y política de retención y borrado de datos.
- Validación con pruebas controladas y con expertos en seguridad vial.
- El sistema sigue siendo un apoyo; no sustituye el descanso ni los sistemas certificados.
- El sistema no interviene el vehículo (por ejemplo, apagar el motor): hacerlo en marcha puede causar el accidente que se busca evitar. Cualquier intervención física solo podría hacerla el fabricante, con sistemas certificados de seguridad funcional (ISO 26262).
