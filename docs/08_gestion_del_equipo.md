# 08 — Gestión del equipo: cómo trabajamos los tres

> Este documento define **cómo** se trabaja. Los documentos 01 a 07 definen **qué** se construye.

## 1. Roles
| Rol | Responsabilidad |
|---|---|
| **Dueña o dueño del producto** | Prioriza, aprueba cambios de alcance y acepta cada entrega. Tiene la última palabra si hay desacuerdo. |
| **Integrador** | Revisa los *Pull Requests*, resuelve conflictos de Git y cuida que `main` siempre funcione. |
| **Calidad** | Cuida que existan las pruebas, que `pytest` pase y que se siga el protocolo de pruebas. |
| **Mentor (Claude)** | Propone el plan, explica, revisa código y advierte riesgos. No recuerda chats anteriores: la continuidad está en GitHub y en `progreso.md`. |

Cada integrante es además **dueño de su frente**: escribe el código, las pruebas y la documentación de sus archivos.

## 2. Cómo trabajar en línea si la aplicación corre en localhost
El código vive en **un solo repositorio de GitHub**; cada integrante lo descarga y lo ejecuta en su propio computador. Lo que se comparte es el código, no la aplicación en ejecución.

### Configuración inicial (día 1)
**Liseth (dueña del producto)** crea el repositorio y el tablero:
1. Crea el repositorio privado `somnus-ai` en GitHub con la estructura de `04` y el `.gitignore`.
2. Invita a los otros dos: **Settings → Collaborators → Add people**, con su usuario de GitHub.
3. Crea el tablero en **Projects** con las columnas *Por hacer → En progreso → En revisión → Hecho*, y un *issue* por tarea del plan de `07`, asignado a su responsable.

**Lorena y Sebastián** clonan el repositorio:
```
cd D:\ruta\donde\guardan\proyectos
git clone https://github.com/LEtax67/somnus-ai.git
cd somnus-ai
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
Si PowerShell bloquea la activación: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y repetir.

**No guardar el proyecto dentro de OneDrive:** la sincronización del entorno virtual vuelve todo lento y puede dañarlo.

## 3. Flujo de trabajo de cada tarea
```mermaid
flowchart LR
    A["git pull<br/>en main"] --> B["Crear rama<br/>feature/a-timer"]
    B --> C["Programar y<br/>commits pequeños"]
    C --> D["pytest pasa"]
    D --> E["git push y<br/>Pull Request"]
    E --> G["Merge a main"]
    G --> F["Revisión posterior<br/>de otra persona"]
```

```
git checkout main
git pull
git checkout -b feature/a-timer
# ... trabajar ...
git add src/timer.py tests/test_timer.py
git commit -m "feat: mide duración de cierres oculares (#4)"
git push -u origin feature/a-timer
```
Luego, en GitHub: **Compare & pull request**. Por D-15 y D-18, cada integrante fusiona su propio PR cuando `pytest` pasa; la revisión de otra persona es posterior y no bloquea. Los archivos se agregan por nombre, nunca con `git add .`. El paso a paso completo está en `rutina_de_trabajo.md`.

**Nombres de ramas:** `feature/<letra>-<tarea>`, por ejemplo `feature/b-alerts`, `feature/c-panel-historial`, `fix/a-fps`, `docs/a-hoja-de-ruta`.
**Mensajes de commit:** `feat:`, `fix:`, `test:`, `docs:`, `chore:` seguido de una descripción y el número del *issue*.

## 4. Reglas para no pisarse
1. **Nadie hace `push` directo a `main`**: todo entra por Pull Request. Por las decisiones D-15 y D-18, cada integrante fusiona sus propios PR cuando `pytest` pasa; el integrador revisa los cambios fusionados después.
2. **Cada quien modifica solo sus archivos** (ver `04`, sección 3).
3. **Archivos compartidos** (`config.py`, `requirements.txt`, `README.md`) solo cambian por *Pull Request* revisado por el integrador.
4. **El contrato entre módulos** (`04`, sección 2) no cambia sin acuerdo de los tres.
5. **`git pull` en `main` antes de empezar** cada bloque de trabajo, y actualizar la rama propia si `main` cambió.
6. **Ningún dato real**: ni fotos, ni videos, ni nombres o placas reales en el repositorio.
7. **Una tarea a la vez por persona** en la columna "En progreso".

### Si aparece un conflicto de Git
Ocurre cuando dos personas cambiaron las mismas líneas. VS Code marca las zonas en conflicto y ofrece **Accept Current**, **Accept Incoming** o **Accept Both**. Ante la duda, no adivinar: llamar al integrador.

## 5. Rituales (adaptados a una semana)
| Ritual | Cuándo | Duración | Qué se hace |
|---|---|---|---|
| **Reunión de arranque** | Día 1 | 30 min | Aprobar decisiones de `07`, asignar frentes, confirmar disponibilidad. |
| **Daily por mensaje** | Cada día, antes de las 10 a. m. | 2 min por persona | Cada quien escribe en el grupo la plantilla de abajo. |
| **Integración** | Cada día, al final | 15 min | Revisar y fusionar los *Pull Requests* del día; `main` debe funcionar. |
| **Revisión de sprint** | Días 1, 3, 5 y 7 | 15 min | Probar la entrega como si fuera el docente y publicar la versión. |
| **Retrospectiva** | Días 3 y 5 | 10 min | ¿Qué funcionó?, ¿qué falló?, ¿qué cambiamos mañana? |

### Plantilla del daily
```
Ayer: ...
Hoy: ...
Bloqueos: ninguno / ...
```

## 6. Definición de Hecho
- [ ] El código se ejecuta sin errores en el computador de su autor.
- [ ] Las pruebas relacionadas existen y pasan.
- [ ] Otra persona revisó el *Pull Request* (puede ser después de fusionar, D-15 y D-18).
- [ ] Textos en español correcto; sin datos reales.
- [ ] Documentación actualizada si cambió alguna decisión.
- [ ] El *issue* está en la columna "Hecho" y `progreso.md` tiene la entrada del día.

## 7. Gestión de cambios
Toda idea nueva pasa por: describirla → evaluar impacto en tiempo → decisión de la dueña o dueño del producto → registro en `07` (decisiones) y en `01` (registro de cambios). Con una semana, **la respuesta por defecto es enviarla a la hoja de ruta** (`09`).

## 8. Versiones
| Versión | Día | Contenido |
|---|---|---|
| `v0.0.1` | 1 | Repositorio, documentación aprobada y prueba de humo |
| `v0.1.0` | 3 | Módulos funcionando por separado con pruebas |
| `v0.2.0` | 5 | Flujo integrado cámara → alertas → panel |
| `v1.0.0` | 7 | Entrega final |

Al cerrar cada versión: `git tag vX.Y.Z`, `git push --tags` y crear la *Release* en GitHub.

## 9. Trabajo con Claude
- Un **proyecto en Claude** llamado SOMNUS AI, conectado al repositorio de GitHub, con estas instrucciones y documentos.
- **Un chat por sesión de trabajo**, empezando con:
```
SOMNUS AI · Día N · Integrante [A/B/C] · Tarea: [issue].
Estado: [última entrada de progreso.md].
Hoy quiero: [objetivo].
```
- Sincronizar los archivos del proyecto en Claude después de cada *merge* a `main`.
