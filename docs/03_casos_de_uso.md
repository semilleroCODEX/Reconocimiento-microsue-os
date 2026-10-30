# 03 — Casos de uso

## 1. Diagrama de casos de uso
> Mermaid no tiene diagrama UML de casos de uso; se representa con un diagrama de flujo equivalente.

```mermaid
flowchart LR
    op["👤 Operador del prototipo"]
    cond["👤 Conductor de prueba"]
    sup["👤 Supervisor (simulado)"]

    subgraph sistema["SOMNUS AI — MVP"]
        CU01(["CU-01 Iniciar sesión de monitoreo"])
        CU02(["CU-02 Detectar microsueño y alarmar"])
        CU03(["CU-03 Escalar a llamada simulada"])
        CU04(["CU-04 Notificar al supervisor"])
        CU05(["CU-05 Consultar panel"])
        CU06(["CU-06 Configurar parámetros"])
        CU07(["CU-07 Finalizar sesión"])
    end

    op --- CU01
    op --- CU05
    op --- CU06
    op --- CU07
    cond --- CU02
    cond --- CU03
    sup --- CU04
    CU01 -. incluye .-> CU02
    CU02 -. extiende .-> CU03
    CU03 -. extiende .-> CU04
```

## 2. Especificación

### CU-01 Iniciar sesión de monitoreo
- **Actor:** Operador. **RF:** RF-01 a RF-03, RF-14.
- **Precondiciones:** entorno instalado; cámara conectada o archivo de video disponible.
- **Flujo principal:**
  1. El operador ejecuta `python src/monitor.py` (o `python src/monitor.py --video ruta.mp4` para usar un video).
  2. El sistema crea una sesión en SQLite con fecha de inicio, alias del conductor y vehículo y los umbrales vigentes.
  3. Se abre la ventana con la imagen de la cámara.
- **Alternativos:** **A1** cámara no disponible u ocupada: mensaje claro y salida sin crear la sesión (RNF-05, PA-03). **A2** el operador pasa un archivo de video con `--video` (RF-03); la sesión guarda la ruta como fuente.
- **Postcondiciones:** sesión activa registrada.

### CU-02 Detectar microsueño y alarmar (N1)
- **Actor:** Conductor de prueba. **RF:** RF-04 a RF-08, RF-12.
- **Precondiciones:** sesión activa.
- **Flujo principal:**
  1. En cada cuadro, el sistema detecta el rostro y calcula el puntaje de parpadeo y el EAR.
  2. Si los ojos están cerrados según la señal de cierre (RN-01: parpadeo > 0.62 por defecto), inicia o continúa el temporizador de ojos cerrados.
  3. Al alcanzar 2.0 s, registra un evento y emite la alarma sonora.
  4. Cuando los ojos se abren, guarda la duración total y el EAR mínimo del evento.
  5. El motor de alertas evalúa N2 y N3.
- **Alternativos:** **A1** sin rostro: muestra "Rostro no detectado" y reinicia el temporizador (RN-09). **A2** parpadeo (< 2.0 s): no se registra evento.
- **Postcondiciones:** evento y notificación N1 guardados.

### CU-03 Escalar a llamada simulada (N2)
- **Actor:** Conductor de prueba. **RF:** RF-10, RF-12, RF-18.
- **Precondiciones:** se registró un evento nuevo.
- **Flujo principal:**
  1. El motor cuenta los eventos de los últimos 5 minutos.
  2. Si son 3 o más y no hubo N2 en los últimos 5 minutos, registra una notificación de llamada simulada con el mensaje de pausa activa.
  3. El panel muestra la tarjeta de llamada simulada.
- **Postcondiciones:** notificación N2 registrada.

### CU-04 Notificar al supervisor (N3)
- **Actor:** Supervisor (simulado). **RF:** RF-11, RF-12, RF-19.
- **Precondiciones:** existe una N2 en los últimos 5 minutos.
- **Flujo principal:**
  1. Ocurre un evento nuevo después de la N2 y dentro de los 5 minutos siguientes.
  2. El motor registra una notificación de correo simulado con asunto, datos ficticios, hora, EAR, duración y acciones ejecutadas.
  3. El panel muestra la vista previa del correo con el estado "Pendiente de verificación".
- **Postcondiciones:** notificación N3 registrada. **No se envía ningún correo.**

### CU-05 Consultar panel
- **Actor:** Operador. **RF:** RF-15 a RF-17, RF-20 a RF-22.
- **Precondiciones:** la base de datos existe.
- **Flujo principal:**
  1. El operador ejecuta `streamlit run src/panel.py`.
  2. El panel muestra el aviso de prototipo, el estado de la sesión, los indicadores, el historial y las notificaciones.
  3. Los datos se actualizan con el botón o automáticamente.
- **Alternativos:** **A1** sin sesiones registradas: mensaje "Aún no hay sesiones; inicia el monitor".
- **Postcondiciones:** ninguna (consulta).

### CU-06 Configurar parámetros
- **Actor:** Operador. **RF:** RF-13.
- **Flujo principal:** el operador edita `config.py` (señal de cierre y umbrales) antes de iniciar el monitor; la sesión guarda los valores usados.
- **Postcondiciones:** la nueva sesión aplica los umbrales configurados.

### CU-07 Finalizar sesión
- **Actor:** Operador. **RF:** RF-01.
- **Flujo principal:** el operador presiona `q`; el sistema registra la hora de fin, libera la cámara y cierra la ventana.
- **Postcondiciones:** sesión cerrada; el panel la muestra como finalizada.

## 3. Diagramas de actividades

### Actividad 1 — Ciclo del monitor por cuadro (CU-02)
```mermaid
flowchart TD
    A([Nuevo cuadro]) --> B{¿Rostro detectado?}
    B -- No --> B1[Mostrar Rostro no detectado y reiniciar temporizador] --> Z([Siguiente cuadro])
    B -- Sí --> C[Calcular parpadeo y EAR promedio]
    C --> D{¿Ojos cerrados según la señal de cierre?}
    D -- No --> E{¿Había un evento en curso?}
    E -- Sí --> E1[Cerrar evento: guardar duración y EAR mínimo] --> E2[Reiniciar temporizador] --> Z
    E -- No --> E2
    D -- Sí --> F[Iniciar o continuar temporizador]
    F --> G{¿Duración de al menos 2.0 s y evento no registrado?}
    G -- No --> Z
    G -- Sí --> H[Registrar evento y emitir alarma N1]
    H --> I[Evaluar N2 y N3]
    I --> Z
```

### Actividad 2 — Escalamiento de alertas (CU-03, CU-04)
```mermaid
flowchart TD
    A([Evento nuevo]) --> B[Contar eventos de los últimos 5 min]
    B --> C{¿Hubo N2 en los últimos 5 min?}
    C -- Sí --> D{¿Hubo N3 en los últimos 5 min?}
    D -- No --> E[Registrar N3: correo simulado al supervisor]
    D -- Sí --> Z([Fin])
    C -- No --> F{¿3 o más eventos en 5 min?}
    F -- Sí --> G[Registrar N2: llamada simulada]
    F -- No --> Z
    E --> Z
    G --> Z
```
