# Ruta de trabajo de SOMNUS AI

> Paso a paso para cada sesión de trabajo: cómo empezar, cómo probar y cómo cerrar sin perder trabajo ni pisar el de los demás. Sirve para los tres frentes (A, B y C).
> Complementa `docs/08_gestion_del_equipo.md` (flujo de Git) y `docs/06_plan_de_pruebas.md` (pruebas).

## Reglas que no se rompen
1. Nunca trabajar ni hacer *push* directo en `main`: todo entra por *Pull Request*.
2. Si `pytest` falla, no se fusiona.
3. Nunca se sube nada de `data\` (base de datos, mediciones ni videos).
4. Avisar por el grupo antes de editar `progreso.md`.
5. Probar siempre sentados frente al computador, nunca conduciendo (RNF-12).

---

## 0. Solo la primera vez en un PC

```
cd D:\ruta\donde\guardas\tus\proyectos
git clone https://github.com/LEtax67/somnus-ai.git
cd somnus-ai
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
```

- El modelo de MediaPipe (`assets/face_landmarker.task`) y la alarma (`assets/alarma.wav`) vienen con el repositorio.
- El video de la demo (`data\demo.mp4`) **no** viene: se copia a mano si hace falta.
- Si PowerShell no deja activar el entorno, ejecutar una vez: `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`.

---

## 1. Al empezar cada sesión

**1.1 · Abrir el proyecto.** En VS Code: **File → Open Recent → somnus-ai**.

**1.2 · Abrir la terminal** con **Ctrl + ñ**. La línea debe empezar con `(.venv)`; si no:
```
.venv\Scripts\activate
```

**1.3 · Ver dónde quedó la sesión anterior.**
```
git status
```
| Lo que dice | Qué hacer |
|---|---|
| `On branch main` y `nothing to commit` | Todo limpio: seguir al paso 1.4. |
| Otra rama o archivos modificados | Quedó trabajo pendiente: terminarlo (sección 3) o seguir en esa rama. |
| `Your branch is ahead of 'origin/main'` | Hay un *commit* en `main` sin PR. **No hacer `git push`**: ver la sección 4. |

**1.4 · Traer lo último de GitHub y comprobar.**
```
git checkout main
git pull origin main
pip install -r requirements.txt
pytest -q
```
Todas las pruebas deben pasar. Si alguna falla, avisar al grupo antes de tocar nada.

**1.5 · Ponerse al día.** Leer las últimas entradas de `progreso.md`, los *issues* abiertos en GitHub y los mensajes del grupo.

**1.6 · Crear la rama de la tarea.**
```
git checkout -b feature/a-nombre-corto
```
Formato: `feature/<letra>-<tarea>` para funciones nuevas, `fix/<letra>-<tarea>` para correcciones y `docs/<letra>-<tarea>` para documentación. La letra es la del frente: `a`, `b` o `c`.

**1.7 · Abrir un chat nuevo con Claude** en el proyecto SOMNUS AI:
```
SOMNUS AI · Día N · Integrante [A/B/C] · Tarea: [issue].
Estado: [última entrada de progreso.md].
Hoy quiero: [objetivo].
```

---

## 2. Cómo probar

### 2.1 · Pruebas automáticas (siempre, antes de cada *commit*)
```
pytest -q
```
Para ver el detalle por archivo: `pytest` (sin `-q`). Para un solo archivo: `pytest tests/test_monitor.py`.

### 2.2 · Prueba rápida del monitor con cámara (1 minuto)
Cerrar antes Teams, el navegador con cámara y la aplicación Cámara de Windows. Con buena luz frente a la cara:
```
python src/monitor.py
```
| Acción | Resultado esperado |
|---|---|
| Mirar de frente | "Ojos abiertos" en verde; FPS arriba a la derecha (≥ 15) |
| Mirar hacia abajo 5 s | Sin evento |
| Cerrar los ojos 3 s | Estado rojo con marco, alarma y "Evento nuevo" en la consola |
| Tapar la cara | "Rostro no detectado" |
| Presionar `q` | "Monitor cerrado" y FPS promedio en la consola |

La línea de abajo de la ventana muestra la regla activa (por ejemplo, "Cerrado si parpadeo > 0.64").

### 2.3 · Flujo completo: monitor y panel (5 minutos · PA-02, PA-04, PA-05)
Abrir **dos terminales** (botón **+** del panel de terminales), ambas con `(.venv)`.

Terminal 1:
```
python src/monitor.py
```
Terminal 2:
```
streamlit run src/panel.py
```
Hacer **4 cierres de unos 3 s**, con unos 20 s de ojos abiertos entre cada uno, dentro de 5 minutos:

| Cierre | Consola del monitor |
|---|---|
| 1 | `N1` |
| 2 | `N1` |
| 3 | `N1 y N2` (llamada simulada) |
| 4 | `N1 y N3` (correo simulado, se guarda al abrir los ojos) |

Presionar `q` en el monitor y **Actualizar** en el panel: deben verse los 4 eventos, el nivel N3, la llamada y el correo con la duración final.
No presionar Actualizar con los ojos cerrados: el evento todavía no tiene duración.

### 2.4 · Plan B: monitor con video (RF-03)
```
python src/monitor.py --video data\demo.mp4
```
Debe decir "Monitor iniciado con video demo.mp4", producir los mismos eventos que el video y terminar con "Fin del video". El panel los muestra igual que con la cámara.

### 2.5 · Panel con datos de ejemplo (sin cámara)
```
python scripts/datos_demo.py
streamlit run src/panel.py
```
Crea una sesión ficticia con 4 eventos, la llamada y el correo. En cuanto se corre el monitor, su sesión pasa a ser la más reciente.

### 2.6 · Errores esperados (PA-03)
| Prueba | Cómo | Resultado esperado |
|---|---|---|
| Cámara ocupada | Abrir la aplicación Cámara de Windows y correr el monitor | Mensaje "no entrega imagen" y salida sin crear sesión |
| Cámara inexistente | `INDICE_CAMARA = 5` en `config.py` (devolverlo a `0` después) | Mensaje "No se encontró la cámara" y salida |
| Video inexistente | `python src/monitor.py --video data\no_existe.mp4` | Mensaje "No se encontró el video" y salida |

### 2.7 · Rendimiento (PA-08)
```
python scripts/prueba_humo.py mediapipe
```
Mirar a la cámara unos 60 s y presionar `q`. El resumen muestra los FPS y el porcentaje de cuadros con rostro. El dato de referencia para PA-08 es el FPS promedio que imprime el monitor al cerrarse.

### 2.8 · Calibración del umbral (solo si se va a revisar D-17)
```
python scripts/medir_ojos.py --nombre Alias_luz
python scripts/medir_ojos.py --nombre Alias_noche
```
Tres posturas de 10 s guiadas por la ventana (de frente, mirando abajo y ojos cerrados entre los dos pitidos). Guarda un CSV en `data\` que no se sube a GitHub. Usar alias, nunca nombres reales.

### 2.9 · Detener lo que está corriendo
| Programa | Cómo detenerlo |
|---|---|
| Monitor | `q` en su ventana, o la X |
| Panel (Streamlit) | Clic en su terminal y **Ctrl + C** |
| Cualquier programa colgado | **Ctrl + C** en su terminal |

---

## 3. Al terminar cada sesión

**3.1 · Comprobar.**
```
pytest -q
git status
```
En `git status` no debe aparecer nada de `data\`.

**3.2 · Actualizar `progreso.md`** (avisar antes por el grupo):
```markdown
## Día N — AAAA-MM-DD · Nombre (letra)
- Hecho: qué se terminó, con el número del issue y del PR.
- Hallazgo: lo que se descubrió (errores, valores medidos).
- Pendiente: lo que queda y de quién depende.
- Siguiente: lo que toca en la próxima sesión.
```

**3.3 · Subir el trabajo.**
```
git add archivo1 archivo2
git commit -m "tipo: qué se hizo (#issue)"
git push -u origin nombre-de-la-rama
```
- Tipos: `feat:` (función nueva), `fix:` (corrección), `docs:` (documentación), `test:` (pruebas).
- Agregar los archivos **por nombre**, nunca con `git add .`.
- Si la rama ya se había subido antes, basta con `git push`.

**3.4 · *Pull Request* y fusión.** En GitHub: **Compare & pull request** → título y descripción → **Reviewers**, **Assignees** y **Projects** → **Create pull request** → **Merge pull request** → **Confirm merge** → **Delete branch**.
- "Closes #N" en la descripción cierra el *issue* al fusionar: usarlo solo si el *issue* queda completo.
- No usar el botón gris **Close pull request**: descarta el PR sin fusionarlo.
- Según D-15, cada integrante fusiona sus propios PR si `pytest` pasa; la revisión es posterior.

**3.5 · Dejar el PC limpio.**
```
git checkout main
git pull origin main
git branch -d nombre-de-la-rama
```
`git status` debe decir "up to date with 'origin/main'".

**3.6 · Cerrar el ciclo.**
- Avisar al grupo qué se subió y si deben hacer `git pull`.
- Marcar las casillas del *issue* y cerrarlo si quedó terminado, con un comentario que diga qué PR lo resolvió.
- Sincronizar los archivos del proyecto de Claude con GitHub.

---

## 4. Problemas comunes

| Problema | Solución |
|---|---|
| La terminal no muestra `(.venv)` | `.venv\Scripts\activate` |
| `pytest` falla después de `git pull` | `pip install -r requirements.txt`; si sigue, avisar al grupo |
| `Your branch is ahead of 'origin/main'` | Hay un *commit* en `main`. **No hacer push.** Si ese *commit* ya está en una rama subida, crear el PR desde esa rama y luego `git pull origin main`. Si no, pedir ayuda antes de seguir |
| Aparecen archivos de `data\` en `git status` | No agregarlos; revisar que `.gitignore` incluya `data/*.db`, `data/*.csv` y `*.mp4` |
| La cámara no abre o no entrega imagen | Cerrar Teams, el navegador y la aplicación Cámara; revisar `INDICE_CAMARA` en `config.py` |
| FPS bajos | Mejorar la luz frente a la cara: con poca luz la cámara entrega menos cuadros |
| No detecta los cierres con gafas | Limitación conocida con poca luz (PA-09): usar buena luz o el video (2.4) |
| Streamlit dice que el puerto 8501 está ocupado | Ya hay un panel abierto: usar esa pestaña, o detenerlo con **Ctrl + C** en su terminal |
| Conflicto de Git en `progreso.md` | No borrar nada: conservar las entradas de ambos lados, quitar las marcas `<<<<<<<`, `=======` y `>>>>>>>`, guardar y hacer *commit* |
| Error con `opencv-python` | `pip uninstall -y opencv-python` y `pip install -r requirements.txt` (el proyecto usa `opencv-contrib-python`) |

---

## 5. Antes de la demo
- Correr el paso 1.4: `main` actualizado y `pytest` en verde.
- Cerrar Teams, el navegador con cámara y la aplicación Cámara de Windows.
- Buena luz frente a la cara; con gafas y poca luz no se detectan los cierres (PA-09).
- Volumen del PC alto para que se oiga la alarma.
- Comprobar que existe `data\demo.mp4` (plan B, sección 2.4).
- Hacer una vez la prueba rápida (2.2) y abrir el panel (2.3).
- Seguir el guion de `docs/10_guion_de_la_demo.md`.
