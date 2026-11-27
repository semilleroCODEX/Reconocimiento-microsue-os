# Bitácora de progreso — SOMNUS AI

| Sprint | Días | Estado |
|---|---|---|
| 0 — Arranque | 1 | Cerrado (`v0.0.1`) |
| 1 — Piezas solas | 2–3 | Cerrado (sin etiqueta propia: sus piezas entran en `v0.2.0`) |
| 2 — Integración | 4–5 | Cerrado (`v0.2.0`, 30/10/2026) |
| 3 — Cierre | 6–7 | Cerrado (`v1.0.0`, 16/11/2026) |
| 4 — Hoja de ruta I (D-20) | 21–23/11 | En curso (meta `v1.1.0`) |
| 5 — Hoja de ruta II (D-20) | 24–26/11 | Pendiente (meta `v1.2.0`) |

> Días del calendario: el día 1 fue el 25/10/2026. El equipo va adelantado respecto al plan de `docs/07`.

---

## Día 0 — 2026-10-23
- Hecho: documentación de la Fase 1 (versión 0.1) consolidada a partir del PDF, el documento de alcance AMS-AI y el código en Streamlit.
- Decidido: N2 y N3 simulados en pantalla (D-4).
- Pendiente: aprobar D-1 a D-9 y asignar frentes.
- Siguiente: día 1, reunión de arranque, repositorio y prueba de humo de MediaPipe.

## Día 0 (cont.) — 2026-10-23
- Decidido: D-1 a D-9 aprobadas por delegación de la dueña del producto; D-2 condicionada a la prueba de humo. Documentación en versión 1.0.
- Asignado: frente C (panel) y rol de dueña del producto a Liseth Roa.
- Pendiente: asignar frentes A y B; confirmar 2 h diarias por persona.
- Siguiente: prueba de humo de MediaPipe en los 3 computadores.

## Asignación final — 2026-10-23
- Liseth Roa: frente A (monitor) y dueña del producto.
- Lorena Castro: frente B (alertas y datos) y calidad.
- Sebastián Gil: frente C (panel) e integrador; crea el repositorio.
- Documentación en versión 1.1.
- Cambio: Liseth crea el repositorio, el tablero y los *issues* (versión 1.2).

## Estructura del proyecto — 2026-10-23
- Hecho: estructura de carpetas, `config.py`, módulos base con su contrato, panel mínimo, `pytest.ini`, `.gitignore`, `README.md` y prototipo inicial en `referencia/`. Documentación en versión 1.3.
- Hallazgo: el equipo ya instaló `dlib-bin` sin compilar; D-2 pasa a prueba de humo comparativa.
- Siguiente: primer *commit*, publicación en GitHub, colaboradores y tablero.

## Día 1 — 2026-10-25 · Sebastián (C)
- Hecho: Git 2.56, Python 3.12.10, entorno `.venv` y librerías de `requirements.txt` instalados en mi PC (Windows). Repositorio clonado fuera de OneDrive. `pytest`: 4 passed. El panel abre con `streamlit run src/panel.py`.
- Hallazgo: Python 3.13 venía por defecto; se instaló 3.12 y el entorno se creó con `py -3.12` para cumplir D-7.
- Pendiente: prueba de humo con ambos motores y registro de FPS (issue #3). Falta `scripts/prueba_humo.py`, que aún no está en el repositorio; ya se le pidió a Liseth.
- Siguiente: ejecutar la prueba de humo cuando esté el script; empezar `panel.py` el día 2.

## Día 1 (cont.) — 2026-10-25 · Sebastián (C)
- Hecho: prueba de humo con MediaPipe 1.1.1 en entorno `.venv_mp` (Python 3.12.10). FPS promedio 28.0 y 29.3; 100 % de cuadros con rostro. Panel con estructura, indicadores calculados y encabezado (PR #28 y rama de estilos).
- Hallazgo: el EAR con ojos cerrados se leyó en 0.40, por encima del umbral de 0.21; falta confirmar si fue la lectura o los índices del script.
- Pendiente: issue #10 (barra lateral y textos corregidos), issue #11 y conexión del panel con `obtener_resumen`.
- Siguiente: día 2, panel con datos de la base de datos cuando Lorena termine `database.py`.

## Día 1 — 2026-10-25 · Lorena (B)
- Hecho: Git 2.55, Python 3.12.10, entorno `.venv` y librerías de `requirements.txt` instalados en mi PC (Windows). Repositorio clonado fuera de OneDrive. `pytest`: 13 passed. El panel abre con `streamlit run src/panel.py`.
- Hecho: prueba de humo con MediaPipe 1.1.1 (opencv-contrib-python 5.0.0.93). FPS promedio 25.3 (29–30 en vivo); 85 % de cuadros con rostro en 393 s. EAR: 0.274 mirando a la cámara, 0.101 mirando hacia abajo y 0.014 con ojos cerrados. No fue necesario probar dlib.
- Hallazgo: con ojos cerrados el EAR bajó a 0.014, por debajo del umbral de 0.21; en mi PC el script y los índices de los ojos funcionan bien. Esto sugiere que el 0.40 que vio Sebastián fue un problema de lectura.
- Hallazgo: hay que desinstalar `opencv-python` antes de instalar MediaPipe, porque trae su propia variante (`opencv-contrib-python`).
- Hallazgo: mirando hacia abajo el EAR bajó a 0.101, por debajo del umbral de 0.21; podría generar falsas alarmas (R-07). Conviene tenerlo en cuenta al calibrar el umbral el día 5.
- Nota: el 85 % de rostro se debe a momentos en que me tapé la cara o salí del encuadre.
- Siguiente: día 2, `database.py` con tablas, sesiones y eventos (issue #7).

## Día 1 (cierre) — 2026-10-25 · Sebastián (C)
- Hecho: issue #3 (prueba de humo con MediaPipe 1.1.1: 28.0 y 29.3 FPS, 100 % con rostro). Issue #10: panel con encabezado, barra lateral informativa y alias ficticios. Issue #17 en progreso: columnas en español y decimales fijos en el historial (PR #34).
- Pendiente: issue #11 (indicadores reales con `obtener_resumen`, depende de Lorena), #14 (tarjetas N2 y N3) y PA-06 completo cuando el panel lea la base de datos.
- Siguiente: conectar el panel a `database.obtener_resumen` cuando esté lista; mientras tanto, README (#21).

## Día 1 (cierre) — 2026-10-25 · Liseth (A)
- Hecho: issue #1, prueba de humo comparativa (PR #24). MediaPipe 1.1.1: 27–28 FPS, 100 % de cuadros con rostro; EAR 0.302 mirando a la cámara, 0.174 mirando hacia abajo y 0.048 con ojos cerrados. dlib-bin: 22 FPS, pero con poco margen entre mirar hacia abajo (0.154) y ojos cerrados (0.115), y su modelo tiene licencia no comercial.
- Hecho: issue #6, `timer.py` con 5 pruebas. Issue #5, `vision.py` con MediaPipe FaceLandmarker en modo video (PR #30): modelo en `assets/face_landmarker.task`, `RUTA_MODELO_FACIAL` en `config.py` y `opencv-contrib-python` en lugar de `opencv-python`. pytest: 14 passed.
- Decidido: D-2 aprobada con MediaPipe 1.1.1, confirmada en los 3 PC (Liseth 27–28 FPS, Sebastián 28–29 FPS, Lorena 25.3 FPS; objetivo ≥ 15). D-16: la demo se hará en el PC de Liseth.
- Hallazgo (issue #15): el umbral de 0.21 genera falsas alarmas al mirar hacia abajo (0.174 en mi PC y 0.101 en el de Lorena). La franja útil está entre 0.048 y 0.101 (≈ 0.07–0.08), con poco margen. Alternativa a evaluar: blendshapes de MediaPipe (eyeBlink y eyeLookDown).
- Pendiente: Sebastián repite la medición del EAR con ojos cerrados (su 0.40 fue un error de lectura). Publicar `v0.0.1` y cerrar el Sprint 0.
- Siguiente: issue #12, `monitor.py`.


## Día 2 — 2026-10-25 · Lorena (B)
- Hecho: issue #7, `database.py` con las tablas `sesion`, `evento` y `notificacion` (docs/04), y las funciones `crear_tablas`, `crear_sesion`, `cerrar_sesion`, `registrar_evento` y `cerrar_evento`. Consultas parametrizadas y `PRAGMA foreign_keys = ON`.
- Hecho: `tests/test_database.py` con PT-12, PT-13 y una prueba que confirma que no se puede guardar un evento de una sesión inexistente. pytest: 17 passed.
- Hallazgo: al pegar código en VS Code se puede perder la sangría (IndentationError); se corrige seleccionando las líneas y usando Tab.
- Siguiente: issue #9, `datos_demo.py` y `obtener_resumen` para que Sebastián conecte el panel (#11).


## Día 3 — 2026-10-26 · Lorena (B)
- Hecho: issue #9, `obtener_resumen` (estado, inicio, fin, total de eventos, duración promedio y máxima, EAR mínimo, nivel más alto e historial ordenado por hora) y `obtener_ultima_sesion` para que el panel sepa qué sesión mostrar.
- Hecho: `scripts/datos_demo.py` llena `data/somnus.db` con la sesión y los 4 eventos de docs/05 con sus notificaciones. Resultado: 4 eventos, promedio 2.53 s, máximo 3.05 s, EAR mínimo 0.128, nivel N3.
- Hecho: se adelantó `registrar_notificacion` del issue #13, porque la demo la necesita para el nivel N3. Pruebas PT-14, PT-15 y PT-16. pytest: 21 passed.
- Siguiente: Sebastián conecta el panel con `obtener_resumen` (#11). Luego, issue #8, `alerts.py` (N2 y N3).


## Día 3 (cont.) — 2026-10-26 · Lorena (B)
- Hecho: issue #8, `alerts.py` con `evaluar_nivel`: N2 con 3 eventos en 5 minutos (RN-05), N3 con un evento nuevo dentro de los 5 minutos siguientes a una N2 (RN-06) y enfriamiento de 5 minutos por nivel (RN-07). N3 se evalúa antes que N2. Los parámetros se leen de `config.py`.
- Hecho: `tests/test_alerts.py` con PT-06 a PT-11; PT-10 reproduce el ejemplo de docs/05 (N2 en el evento 3 y N3 en el evento 4). pytest: 27 passed.
- Nota para el monitor (#13): `evaluar_nivel` recibe las horas de inicio de los eventos como `datetime` (incluido el nuevo) y las notificaciones como tuplas `(nivel, fecha)`.
- Siguiente: issue #13, conectar las alertas al monitor con Liseth (registrar N2 y N3 con `registrar_notificacion`).


## Día 3 (cont. 2) — 2026-10-26 · Lorena (B)
- Hecho (avance del issue #13): `alerts.contenido_llamada()` y `alerts.contenido_correo(fecha_hora, ear_minimo, duracion_s)` con la plantilla de docs/05 y alias ficticios.
- Hecho: `database.obtener_historial_alertas(ruta_bd, sesion_id)` entrega al monitor los eventos y las N2/N3 ya convertidos a `datetime`, listos para `alerts.evaluar_nivel`. `obtener_resumen` ahora incluye `notificaciones` (fecha, nivel, tipo, contenido, estado) para el panel (#14).
- Hecho: `datos_demo.py` guarda la llamada y el correo reales (6 notificaciones). pytest: 31 passed.
- Pendiente: conectar en `monitor.py` (Liseth, #12) el llamado a `evaluar_nivel` y `registrar_notificacion`; con eso se cierra el #13.
- Siguiente: issue #16 (pruebas de escalamiento) cuando el monitor funcione.

## Día 2 — 2026-10-26 · Sebastián (C)
- Hecho: issue #11, `panel.py` lee la última sesión con `database.obtener_ultima_sesion` y los indicadores con `database.obtener_resumen`. Muestra estado, inicio y nivel más alto de la sesión, los cuatro indicadores y el historial. Con `datos_demo.py` da 4 eventos, 2.53 s, 3.05 s y 0.128. PR #45; pytest: 31 passed.
- Hecho (avance del issue #17): columnas en español y decimales fijos en el historial; el cartel de datos de ejemplo ya no existe.
- Pendiente: el PR #45 lo fusioné yo con la regla D-15; falta que otra persona lo revise. Issue #14 (tarjetas de la llamada y el correo simulados y actualización) y PA-06 completo (#17).
- Siguiente: issue #14 con `resumen["notificaciones"]`.

## Día 2 (cont.) — 2026-10-26 · Sebastián (C)
- Hecho: issue #14, `panel.py` muestra la tarjeta de llamada simulada (N2), la vista previa del correo con estado "Pendiente de verificación" (N3) y el botón Actualizar con la hora de la última lectura. Las tarjetas leen `resumen["notificaciones"]`. PR #47; pytest: 31 passed.
- Hecho: repetí el EAR con ojos cerrados en mi PC: 0.039 a 30 FPS, por debajo del umbral de 0.21 (comentado en el issue #3).
- Pendiente: el #14 sigue abierto hasta que PA-04 y PA-05 pasen con el monitor (#12) y la conexión de alertas (#13). Los PR #45 y #47 los fusioné yo con la regla D-15; falta que otra persona los revise. PA-06 completo (#17) tras una revisión final de todas las pantallas.
- Siguiente: revisión de textos y aviso de prototipo (#17) y README final con guion de la demo (#21).

## Día 3 — 2026-10-27 · Sebastián (C)
- Hecho: issue #21, README actualizado con el estado real, la descarga de `face_landmarker.task`, la ejecución del panel con `datos_demo.py` y los FPS de los tres equipos; guion de la demo en `docs/10_guion_de_la_demo.md` (5 a 7 minutos, con plan B si el monitor no funciona), enlazado desde el README y el índice. PR #48; pytest: 31 passed.
- Hecho: revisión de integración de `main` (regla D-15): no hay PR abiertos, 31 pruebas pasan y el panel se verificó desde `main` con una sesión nueva de `datos_demo.py`.
- Pendiente: que otra persona revise los PR #45 y #47 y confirme PA-06 (#17). El README y el guion se actualizan cuando `monitor.py` esté integrado (#12 y #13); PA-04 y PA-05 completos dependen de eso.
- Siguiente: probar el panel con el monitor cuando Liseth lo termine y cerrar los issues #11, #14, #17 y #21 con las revisiones.

## Día 2 (cont.) — 2026-10-27 · Liseth (A)
- Hecho (avance del issue #12): `monitor.py` con ventana, EAR, estado del ojo (abierto, cierre en curso, evento, sin rostro) y FPS. Contorno de los ojos con el color del estado, marco rojo durante un evento, salida con q o con la X y FPS promedio al salir (PA-08). `tests/test_monitor.py` con 5 pruebas sin cámara (`describir_estado` y `ContadorFPS`). PR #52; pytest: 36 passed.
- Hallazgo: con OpenCV 5 un texto más grueso también es más ancho, así que el borde hecho con una segunda copia del texto se desalineaba. Se reemplazó por una franja oscura semitransparente.
- Hallazgo: con poca luz los FPS bajan (18–22, frente a unos 30 con buena luz). El promedio del monitor incluye la carga del modelo. PA-08 se debe medir con buena luz.
- Hecho (avance del issue #15): `scripts/medir_ojos.py`, medición guiada de EAR y blendshapes (eyeBlink y eyeLookDown) de frente, mirando abajo y con ojos cerrados. Guarda solo números en `data/` (D-6).
- Hallazgo (issue #15): medición en mi PC con buena luz y con poca luz (solo la pantalla). Simulando el temporizador con los cuadros reales: con EAR 0.21, mirar abajo da un evento de 10 s en las dos luces. Funcionan EAR 0.040–0.060 (ventana angosta y fuera del rango de `test_config.py`) y parpadeo (eyeBlink) 0.60–0.70, con unas dos veces más margen. eyeLookDown no sirve: con los ojos cerrados también da alto. Propuesta provisional: parpadeo > 0.65.
- Pendiente: mediciones de Lorena y Sebastián con buena luz y con poca luz. Revisión de los PR #52 y del de medición por Sebastián (D-15). Para cerrar el #12: sesión y eventos en la base de datos, alarma N1 y conexión de N2/N3 (#13). Menores: `prueba_humo.py` con `config.RUTA_MODELO_FACIAL`, ruta del modelo en `README.md` y `docs/10` (`assets/`, no `scripts/`), encabezado de la tabla de FPS del README y tabla de sprints.
- Siguiente: con los datos de los tres PC, decidir la señal y el umbral del #15 (cambio de contrato en `docs/04` si se elige el parpadeo).

## Día 2 (cont. 2) — 2026-10-27 · Liseth (A)
- Hecho: issue #12 completo. `monitor.py` crea la sesión en la base de datos, registra y cierra los eventos, emite la alarma N1 (`assets/alarma.wav`, sin congelar el video) y evalúa N2/N3 con `alerts.evaluar_nivel`. La N2 se registra de inmediato; el correo N3 se registra al cerrar el evento, con la duración y el EAR mínimo finales. Aviso de la alerta en pantalla durante 6 s. El FPS promedio ya no incluye la carga del modelo.
- Hecho: conexión del monitor con las alertas (parte del monitor del issue #13). `tests/test_monitor.py` con 3 pruebas nuevas sobre una base temporal (N1, escalamiento N2/N3 y cierre de sesión). pytest: 39 passed.
- Prueba con cámara y panel (sesión 2): 4 eventos (3.20, 4.64, 6.33 y 5.03 s), N2 en el evento 3 y N3 en el evento 4. El panel muestra promedio 4.80 s, máximo 6.33 s, EAR mínimo 0.016, la llamada y el correo. PA-01, PA-02, PA-04 y PA-05 superadas. FPS promedio 23.9.
- Pendiente: Lorena confirma el cierre del #13 y revisa si `obtener_resumen` funciona cuando hay un evento abierto (sin duración todavía), por ejemplo si se presiona Actualizar con los ojos cerrados. README: quitar "Monitor en desarrollo" y actualizar el número de pruebas.

## Día 3 — 2026-10-27 · Liseth (A)
- Hecho: issue #15. `vision.py` entrega el puntaje de parpadeo (blendshapes de MediaPipe), `TemporizadorCierre` decide el cierre con la señal de `config.SENAL_CIERRE` y el EAR mínimo se sigue guardando. pytest: 45 passed.
- Decidido (D-17): señal de parpadeo con umbral 0.62. Medición con `scripts/medir_ojos.py` en el PC de la demo: 2 personas (Liseth y Voluntario1), con y sin gafas, buena y poca luz. Simulando el temporizador cuadro por cuadro: EAR 0.21 pasa 0 de 8 condiciones; EAR 0.05 pasa 6 de 8, pero solo con ese valor exacto; parpadeo de 0.60 a 0.65 pasa 6 de 8. Las 2 que fallan son gafas con poca luz: no detecta el cierre.
- Probado en vivo con buena luz (Liseth, sesiones 6 y 7): mirar abajo no genera eventos y los 4 cierres se detectan, sin gafas y con gafas (3.33, 4.39, 5.66 y 4.81 s). FPS promedio 29.6–29.7. Voluntario1 cubierta con la simulación de sus mediciones.
- Hallazgo (PA-09): con gafas y poca luz, los ojos cerrados dan EAR de 0.10–0.16 y parpadeo de 0.43–0.58, por el reflejo de la pantalla en los lentes. Documentado como limitación.
- Pendiente: mediciones de Lorena y Sebastián para confirmar el umbral. La sesión solo guarda `umbral_ear` y el panel muestra "Umbral de EAR: 0.21"; con D-17 conviene mostrar la señal y el umbral de parpadeo (Lorena y Sebastián).

## Día 3 (cont.) — 2026-10-27 · Liseth (A)
- Hecho: PA-03 superada (PR #55): con la cámara ocupada o inexistente, el monitor muestra un mensaje claro y sale sin crear una sesión vacía. PA-07 superada: 1 minuto de parpadeo normal sin eventos (sesión 8). PA-08: el monitor da 29.6–29.8 FPS con buena luz en el PC de la demo; registrado en el README.
- Hecho: `prueba_humo.py` lee el modelo desde `config.RUTA_MODELO_FACIAL`; se borró la copia de `scripts/`. README y `docs/10` actualizados: el modelo viene con el repositorio en `assets/`, el monitor está disponible, 45 pruebas y D-17. Documentación en versión 1.5.
- Pendiente: Sebastián muestra en el panel la señal y el umbral de parpadeo; Lorena evalúa guardarlos en la sesión, confirma el cierre del #13 y sigue con el #16. Mediciones de Lorena y Sebastián para confirmar el umbral de D-17. Publicar `v0.2.0` al cerrar el Sprint 2.
- Siguiente: Sprint 3, corrección de errores y ensayo de la demo.

## Día 3 (cont. 2) — 2026-10-27 · Liseth (A)
- Hecho: RF-03, el monitor lee un archivo de video con `--video`. Las duraciones se calculan con el tiempo del video (número de cuadro ÷ FPS del archivo, RNF-02) y el video se reproduce a velocidad real. La sesión guarda la fuente (`camara` o la ruta del video). Mensajes claros si el archivo no existe o no se puede leer. `tests/test_monitor.py` con 2 pruebas nuevas. pytest: 47 passed.
- Prueba: `data/demo.mp4` (1920 × 1080, 15 FPS, buena luz, solo en el PC de la demo). Sesión 15: 4 eventos, N2 en el 3 y N3 en el 4, sin eventos al mirar abajo; el panel muestra la llamada y el correo. Plan B de la demo en `docs/10`.
- Decisiones pendientes para después de las pruebas del MVP: (1) correo real de prueba a un buzón del equipo, desactivado por defecto (cambio de alcance; D-4 hoy lo deja simulado); (2) diseño premium del panel, con maqueta para acordar con Sebastián.


## Día 4 — 2026-10-28 · Lorena (B)
- Hecho: issue #13 completo. Liseth conectó en `monitor.py` las funciones del frente B (`obtener_historial_alertas`, `evaluar_nivel`, `contenido_llamada`, `contenido_correo` y `registrar_notificacion`), y lo probó con la cámara: N2 en el evento 3 y N3 en el evento 4.
- Revisado (pedido de Liseth): `obtener_resumen` funciona con un evento abierto, sin duración todavía; solo cuenta los eventos cerrados y no da error. Nueva prueba `test_resumen_ignora_el_evento_abierto`.
- Corregido (PA-06): con un solo evento, el resumen dice "1 evento registrado" en vez de "1 eventos registrados".
- pytest: 48 passed.
- Siguiente: issue #16 (PA-04 y PA-05 en mi PC), mis mediciones con `scripts/medir_ojos.py` para D-17 y actualizar el #20.

## Día 4 — 2026-10-28 · Sebastián (C)
- Hecho: issue #17 (PR #59), la barra lateral del panel muestra la señal que decide el cierre y su umbral (`SENAL_CIERRE` y `UMBRAL_PARPADEO`, hoy parpadeo 0.62) leídos de `config.py`, en lugar de "Umbral de EAR: 0.21" que ya no era el que se usaba (D-17). Se oculta el botón "Deploy" de Streamlit, que sale en inglés (RNF-06), con `.streamlit/config.toml`. pytest: 48 passed.
- Hecho: issue #14, aprobado por Liseth en el PR #47; PA-04 y PA-05 superados con el monitor (#12) y la conexión de alertas (#13).
- Pendiente: mis mediciones del #15 con `scripts/medir_ojos.py`; actualizar el README y el guion de la demo ahora que el monitor funciona (#21); ensayo de la demo (#22).
- Siguiente: actualizar el guion y el README (#21) y ensayar mi parte de la demo.

## Día 4 (cont.) — 2026-10-28 · Lorena (B)
- Hecho: issue #16. PA-04 y PA-05 superadas en mi PC (Windows, Python 3.12.10), con monitor y panel, sesión 3, señal de parpadeo (D-17). FPS promedio 28.9.
- Resultados: 5 cierres (3.09, 3.76, 4.67, 5.03 y 3.92 s; EAR mínimo 0.009). N2 en el evento 3 (PA-04), N3 en el evento 4 (PA-05) y en el evento 5 no se repitió ningún nivel (enfriamiento, RN-07). El panel mostró 5 eventos, promedio 4.09 s, máximo 5.03 s, nivel N3, la llamada y el correo. Detalle en el #16.
- Desviación del guion: los cierres se hicieron cada 6 a 8 s en lugar de cada 45 s; no afecta la validez.
- Hallazgo: la barra lateral mostraba "Umbral de EAR: 0.21" con D-17; ya lo corrigió Sebastián (PR #59).
- Siguiente: actualizar el #20 y hacer mis mediciones con `scripts/medir_ojos.py` para D-17.

## Día 4 — 2026-10-28 · Liseth (A)
- Hecho: issues #18 y #19 cerrados (D-15; la revisión de los PR #51 a #57 queda pendiente y es posterior).
- Hecho: hoja de ruta (`docs/09`) por fases con criterio de "lista": Etapa 2 (2A Medir, 2B Robustez, 2C Analítica, 2D Producto y notificaciones) y Etapa 3 (3A Bases legales e infraestructura, 3B Piloto controlado, 3C Analítica de flota, 3D Nuevas detecciones). Ideas nuevas: E2-00 (conjunto de validación), E2-07 a E2-12, E3-00 (marco legal), E3-06 a E3-09 (E3-09: geolocalización y punto seguro, propuesta del profe). Apagar el vehículo se descarta por seguridad (sección de condiciones).
- Decidido (D-18): se mantiene D-15 en todas las etapas; riesgo aceptado en la Etapa 3.
- Hecho: revisión completa de la documentación (`docs/01` a `docs/10`) para que coincida con D-17, D-18 y RF-03: parpadeo como señal de cierre, modo video, PA-10, plan B de la demo con el video y flujo de revisión posterior. Guía nueva `docs/rutina_de_trabajo.md`. Documentación en versión 1.6.
- Pendiente: que el equipo opine sobre los criterios de cada fase. Publicar `v0.2.0` cuando se cierren el #14 y el #17.

## Día 5 — 2026-10-30 · Lorena (B)
- Hecho: PA-06 verificada y confirmada en el #17, después de los arreglos del PR #59. Revisión del PR #63 (guion de la demo) con 3 puntos desactualizados frente a D-17 y al video del plan B. Reporte del #64 (posible falsa alarma al mirar muy hacia abajo).
- Hallazgo y corrección: si una escritura fallaba (por ejemplo, un nivel no permitido), la conexión quedaba abierta y la base de datos se bloqueaba (`database is locked`); las escrituras siguientes esperaban 5 s y fallaban. Ahora `_conectar` se usa con `with`: guarda si todo sale bien, deshace si hay error y cierra siempre. `obtener_resumen` devuelve None si la sesión no existe, en lugar de fallar.
- Pruebas nuevas (7): bloqueo tras un error, redondeo al cerrar un evento, sesión inexistente y bordes de las ventanas de N2 y N3 (justo a los 5:00 escala y a los 5:01 ya no). Primero fallaron 2 con el código anterior y pasaron con la corrección. pytest: 55 passed.
- Nota: el README dice 48 pruebas; ahora son 55 (#21, Sebastián).
- Siguiente: el #20 cuando Liseth y Sebastián corran pytest; ensayo de la demo (#22).

## Día 6 — 2026-10-30 · Liseth (A)
- Decidido (D-19): el umbral de parpadeo sube de 0.62 a 0.64. Con los CSV de Lorena (issue #64), simulando el temporizador con 10 mediciones de 3 personas: 0.62 a 0.65 pasan 8 de 10 condiciones (fallan solo gafas con poca luz); con 0.64 la mirada muy baja de Lorena queda con 1 % de cuadros sobre el umbral y sin tramos seguidos. Nota: en la medición de las 19:40, Lorena cerró los ojos 2.2 s al empezar la fase "de frente"; ese tramo se excluyó.
- Hecho: `config.py` con `UMBRAL_PARPADEO = 0.64` y prueba nueva del caso #64 en `test_timer.py`. pytest: 56 passed. En vivo (sesión 18): mirar muy abajo sin evento; cierres con y sin gafas detectados.
- Hecho: documentación en versión 1.7.
- Pendiente: que Lorena pruebe en su PC con la mirada muy baja. Publicar `v0.2.0`.

## Día 6 (cont.) — 2026-10-30 · Liseth (A)
- Hecho: publicada `v0.2.0`; Sprint 2 cerrado. Los bloqueantes (#13, #14, #16 y #17) quedaron cerrados. PA-06 confirmado con el panel actual: sin el botón Deploy y con la señal de parpadeo y el umbral 0.64 en la barra lateral.
- Hecho: PR #67 (documentación 1.6), #68 (preguntas en `docs/11`), #70 (D-19, umbral 0.64) y #71 (guion de la demo combinado: retoma el PR #63 y conserva sus aportes).
- Hecho: respuesta al profe redactada sobre la geolocalización: E3-09 en la hoja de ruta; apagar el vehículo se descarta por seguridad.
- Pendiente: Sprint 3 (#20 pruebas finales, #21 README final y guion, #22 ensayo de la demo) y `v1.0.0`. Lorena prueba el umbral 0.64 en su PC. Guardar la señal en la sesión (Lorena con Liseth). Decisiones tras las pruebas del MVP: correo real de prueba y diseño premium del panel.

## Cierre — 2026-11-16 · Liseth (A)
- Hecho: presustentación (30/10) superada; la demo en vivo funcionó (monitor, alarma y panel).
- Hecho: pytest 56 passed en el PC de la demo (D-16). README con el estado final y el número de pruebas al día.
- Decidido: como dueña del producto, se cierran #20, #21 y #22 y se publica `v1.0.0` sin esperar la confirmación de Lorena y Sebastián (D-18); pueden correr pytest en sus PC y comentar en los issues si encuentran algo.
- Para después (hoja de ruta, no bloquea): guardar la señal de detección en la sesión; correo real de prueba y diseño premium del panel; mediciones de Sebastián para D-19.

## Sprint 4 · Día 1 — 2026-11-21 · Liseth (A)
- Decidido (D-20, reprogramada): los Sprints 4 (21–23/11, `v1.1.0`: E2-08, E2-09 y E3-09) y 5 (24–26/11, `v1.2.0`: E2-10 y E2-11) se corren porque el 17–20/11 no hubo avance; se pierde la holgura. Regla de corte: lo que no esté fusionado con `pytest` en verde el 26/11 a las 12:00 queda fuera de la demo y `v1.0.0` sigue como respaldo. Ensayo el 26/11 en la tarde.
- Decidido (E3-09): ubicación simulada por defecto y puntos seguros de OpenStreetMap en un CSV (sin internet en la demo). La ubicación real de Windows solo con `--ubicacion windows`, si al 23/11 sobra tiempo. El GPS del celular (1 a 1,5 días y poca señal dentro del salón) queda en la hoja de ruta.
- Hecho: D-20 registrada en `docs/07`. README: "Versión estable `v1.0.0` (MVP)" y línea "En desarrollo" con las fechas nuevas. Corrección en la entrada de cierre: la regla vigente era D-18, no D-15.
- Hallazgo: el servicio de ubicación de Windows funciona en el PC de la demo (estado `Ready`, precisión ≈ 97 m). No se guardaron las coordenadas.
- Hallazgo: la tabla de decisiones de `docs/07` salta de D-9 a D-15; D-10 a D-14 no están registradas en ningún documento.
- Pendiente: GPS del celular en `docs/09` (E3-09); milestone e issues del Sprint 4; consentimiento escrito de los 3 integrantes antes de probar la ubicación real.
- Siguiente: E2-08, resumen por minuto.

## Sprint 4 · Día 1 (cont.) — 2026-11-21 · Liseth (A)
- Hecho: milestones e issues de los Sprints 4 (#75 a #82) y 5 (#83 a #88). Contrato del Sprint 4 en `docs/04` y `docs/05` (PR #89, cierra #75).
- Cambio de responsable: el #77 pasa de Lorena a Liseth para no bloquear el monitor; Lorena sigue con el #79 (E3-09).
- Hecho: issues #76 y #77. `metricas.py` (`AcumuladorMinuto` y `evaluar_calidad`), `vision.calcular_brillo`, tabla `resumen_minuto`, señal y umbral guardados en la sesión, y el monitor guarda cada minuto y el último al salir. Las bases viejas reciben las columnas nuevas sin perder datos. pytest: 78 passed.
- Prueba en vivo (sesión 6, 30 FPS): minuto 0 normal (99.9 % rostro, brillo 131, confiable); minuto 1 tapando la cámara 40 s (34.5 % rostro, brillo 52.2, no confiable); minuto 2 incompleto guardado al salir. La sesión guardó `parpadeo` y 0.64.
- Hallazgo: tapar la cámara baja el brillo a ≈ 52, cerca del umbral de 50; usarlo como referencia al calibrar en el #78.
- Siguiente: #78 (aviso de condiciones no confiables en el monitor).

## Sprint 4 · Día 1 (cont. 2) — 2026-11-21 · Liseth (A)
- Corregido: `metricas.py` y su prueba no habían entrado en el PR #90 y `main` no funcionaba; se agregaron en el PR #91 (78 passed en una copia limpia). Desde ahora se revisa `git status` antes de cada PR.
- Hecho: issue #78 (E2-09). `VentanaCalidad` evalúa los últimos 10 s y el monitor muestra en amarillo "Condiciones no confiables" (rostro poco visible o poca luz) sin detener la detección. pytest: 82 passed.
- Prueba en vivo (sesión 7, 30 FPS): al tapar la cámara aparece "rostro poco visible" y desaparece unos 10 s después de destaparla.
- Hallazgo: con persiana abajo y la pantalla con poco brillo, el brillo bajó solo de ≈ 131 a ≈ 100, por la exposición automática de la cámara. "Poca luz" no apareció; el umbral queda en 50 y se documenta como limitación en `docs/05`.
- Estado del Sprint 4: #75 a #78 cerrados (frente A al día). Pendientes: #79 (Lorena), #80 y #82 (Sebastián) y #81 (opcional).

## Sprint 5 (adelantado) · Día 1 — 2026-11-22 · Liseth (A)
- Hecho: contrato del Sprint 5 en `docs/04` y `docs/05` (PR #93, cierra #83).
- Hecho: issue #84 (E2-10, monitor). `AcumuladorMinuto.agregar(..., cerrado=False)` cuenta los cuadros con rostro con el ojo cerrado según el temporizador (`resultado["cerrado"]`, parpadeo > 0.64) y el minuto trae `perclos` (%, 1 decimal; `None` sin rostro). El monitor suma el cuadro al minuto después del temporizador y muestra el PERCLOS de cada minuto en la consola. 4 pruebas nuevas sin cámara. pytest: 86 passed.
- Prueba en vivo (sesión 9, 30 FPS, buena luz, sin gafas): minuto 0 normal, PERCLOS 1.8 %; minuto 1 con unos 10 cierres de ≈ 1 s, 13.9 % (≈ 8 s cerrados de 60), sin eventos. En la sesión 8 el minuto 0 dio 1.4 %, pero se salió antes de que se imprimiera el minuto 1.
- Nota para el #85 (Lorena): `registrar_resumen_minuto` ignora la clave `perclos`, así que este PR no toca `database.py`. Falta la columna `resumen_minuto.perclos`, guardarla en el INSERT y entregarla en `por_minuto` y `analitica`. Mientras tanto el PERCLOS solo se ve en la consola, y el último minuto (incompleto) no se imprime.
- Estado: al 22/11 a las 14:20, #79, #80 y #85 siguen sin comentarios, ramas ni PR.
- Siguiente: según lo acordado, tomar el #79 (cambio de responsable de Lorena a Liseth) y después el #80.
## Sprint 4 · 2026-11-23 · Lorena (B)
- Hecho: `scripts/datos_demo.py` completa el #77. La sesión de ejemplo guarda `senal_cierre = "parpadeo"` y `umbral_parpadeo = 0.64`, y 7 minutos de `resumen_minuto` (el minuto 4 con poca luz queda no confiable y el 6 está incompleto). Así Sebastián puede probar el gráfico por minuto y el indicador de calidad del #80 sin cámara. Prueba nueva en `tests/test_datos_demo.py`. pytest: 87 passed.
- Propuesta para el #79: publicar `v1.1.0` sin el #79 y dejarlo para `v1.2.0`, porque los puntos seguros deben ser reales de OpenStreetMap.
- Hecho: issue #85 (E2-10, datos). `resumen_minuto` tiene la columna `perclos` (se agrega sola en bases viejas) y `registrar_resumen_minuto` la guarda. `obtener_resumen` entrega `perclos` en `por_minuto` y `analitica` con `perclos` (ponderado por los cuadros con rostro), `eventos_por_hora` (vacío si la sesión dura menos de 1 minuto) y `minutos_hasta_primer_evento` (vacío sin eventos), según `docs/05`, sección 1d. `crear_sesion` y `cerrar_sesion` aceptan `inicio` y `fin` opcionales para que `datos_demo.py` tenga una sesión con fecha fija. Con `datos_demo.py`: PERCLOS 4.9 %, 36.9 eventos por hora y primer evento a los 0.1 min. pytest: 95 passed.
- Hecho: issue #86 (E2-11, datos). `notificacion.verificacion` (se agrega sola en bases viejas; vacía = pendiente). `registrar_verificacion(ruta_bd, notificacion_id, verificacion)` acepta `"confirmada"` o `"falsa_alarma"`, permite corregir y lanza `ValueError` con otro valor, con una notificación que no existe o que no es N3. Cada notificación de `obtener_resumen` trae `id` y `verificacion`, como pide el contrato (docs/04). pytest: 100 passed.
- Hecho: issue #79 (E3-09), código. `src/ubicacion.py`: `obtener_ubicacion()` (simulada, `config.UBICACION_SIMULADA`; con `"windows"` devuelve la simulada mientras no exista el #81), `distancia_km` (haversine, sin internet) y `punto_seguro_cercano()`, que lee `assets/puntos_seguros.csv` e ignora filas con tipo no permitido o sin coordenadas. La llamada N2 agrega "El punto seguro más cercano es …" y la notificación guarda `fuente_ubicacion`, `latitud`, `longitud` y `punto_seguro` (columnas nuevas, se agregan solas en bases viejas); `obtener_resumen` entrega `fuente_ubicacion` y `punto_seguro`. El monitor y `datos_demo.py` ya los usan. pytest: 106 passed.
- Hecho: `assets/puntos_seguros.csv` con 5 estaciones de servicio reales de OpenStreetMap sobre la vía Bogotá–Tunja (4 en Chocontá y 1 en Villapinzón), con las coordenadas tomadas en openstreetmap.org el 25/11. No hay peajes registrados en OSM cerca de Chocontá. Con la ubicación simulada, la N2 sugiere la Estación Arizona (Brío), a 0.3 km.
## Sprint 4 y 5 · 2026-11-25 · Sebastián (C)
- Hecho: issue #80 (PR #95 y #100). La barra lateral lee la señal y el umbral de la sesión y no de `config.py`; indicador de calidad de la señal por minuto con aviso; gráficos del parpadeo promedio (con el umbral) y del % de rostro por minuto. Si la sesión no trae datos por minuto, el panel avisa y no falla. La tarjeta de la llamada N2 muestra la fuente de la ubicación y el mensaje trae el punto seguro (E3-09).
- Hecho: issue #87 (PR #100 y #101). Indicadores de PERCLOS, eventos por hora y minutos hasta el primer evento desde `resumen["analitica"]`; gráfico del PERCLOS por minuto; botones Confirmar y Falsa alarma en la tarjeta del correo N3, con el estado guardado con `registrar_verificacion` y visible al recargar. Los valores vacíos se muestran como "Sin datos".
- Pruebas: `scripts/datos_demo.py` (PERCLOS 4.9 %, 36.9 eventos por hora, primer evento a los 0.1 min). pytest: 106 passed. Falta probar el panel con una sesión real de cámara.
- Nota: el estado de la tarjeta N3 ("Pendiente de verificación") es el de la notificación y no cambia al verificar; la verificación se ve en el aviso de abajo.
- Pendiente: README (dice 48 pruebas y son 106), prueba con cámara y `--video`, guion de la demo con las novedades del panel, Tag y Release (#82 y #88). Los issues #85, #86 y #79 siguen abiertos y los cierra Lorena.
- Siguiente: README, prueba con cámara y ensayo de mi parte de la demo.

## Cierre de los Sprints 4 y 5 · 2026-11-26 · Liseth (A)
- Revisión posterior (D-18) de los PR #95 a #104: `main` con 106 passed en mi PC. Con `datos_demo.py`, el panel muestra la señal y el umbral de la sesión, la calidad de la señal (1 de 7 minutos no confiable), PERCLOS 4.9 %, 36.9 eventos por hora, 0.1 min hasta el primer evento, los tres gráficos por minuto, el punto seguro en la N2 (Estación Arizona, a 0.3 km, fuente simulada) y los botones de la N3 ("confirmada" se mantiene al recargar).
- Cerrados a mano #79, #85 y #86: los PR decían "Cierra" y GitHub solo cierra con "Closes".
- Decisión D-21: se publica `v1.2.0` con los Sprints 4 y 5; no se crea `v1.1.0`.
- Detalles conocidos para después de `v1.2.0`: las notificaciones de `datos_demo.py` llevan la hora en que se corre el script y no la del evento; al verificar una N3, el estado del encabezado y del correo sigue en "Pendiente de verificación" (la verificación se ve en el aviso de abajo); doble paréntesis en el texto del punto seguro de la N2.
- Pendiente: prueba con `--video` y ensayo completo en el PC de la demo.