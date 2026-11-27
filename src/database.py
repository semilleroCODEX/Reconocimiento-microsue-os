"""Acceso a la base de datos SQLite compartida por el monitor y el panel.

Responsable: Lorena Castro (frente B).
Diseño: docs/04_arquitectura_y_datos.md, secciones 4 y 5.
Reglas: consultas parametrizadas (?) y PRAGMA foreign_keys = ON.
"""

# sqlite3 viene incluido en Python: maneja bases de datos guardadas en un solo archivo
import sqlite3
# datetime entrega la fecha y la hora actuales
from datetime import datetime
# contextmanager permite usar _conectar con "with", que cierra la conexión aunque haya un error
from contextlib import contextmanager


@contextmanager
def _conectar(ruta_bd):
    """Abre la base de datos con las reglas del proyecto. Uso interno de este archivo.

    Se usa con "with": al terminar guarda los cambios; si hay un error los deshace,
    y en ambos casos cierra la conexión, para que la base nunca quede bloqueada.
    """
    # Abre el archivo de la base de datos; si no existe, lo crea vacío
    conexion = sqlite3.connect(ruta_bd)
    try:
        # Activa las llaves foráneas: impide guardar un evento de una sesión que no existe
        conexion.execute("PRAGMA foreign_keys = ON")
        # "with conexion" guarda los cambios si todo sale bien o los deshace si hay un error
        with conexion:
            # Entrega la conexión al bloque "with" de quien la pidió
            yield conexion
    finally:
        # Cierra la conexión siempre, haya error o no
        conexion.close()


def _ahora():
    """Devuelve la fecha y hora actuales en formato ISO 8601. Uso interno de este archivo."""
    # Formato AAAA-MM-DD HH:MM:SS, como pide el diccionario de datos (docs/04, sección 5)
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _agregar_columna(conexion, tabla, columna, tipo):
    """Agrega una columna a una tabla si todavía no existe. Uso interno (bases creadas antes del Sprint 4).

    Solo se llama con nombres fijos escritos en este archivo, nunca con datos del usuario,
    por eso aquí se puede armar el texto de la instrucción sin usar "?".
    """
    # PRAGMA table_info devuelve una fila por columna; el nombre está en la posición 1
    columnas = [fila[1] for fila in conexion.execute(f"PRAGMA table_info({tabla})")]
    # Si la columna no está, la agrega vacía (NULL) en las filas que ya existen
    if columna not in columnas:
        conexion.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} {tipo}")


def crear_tablas(ruta_bd):
    """Crea las tablas si no existen y agrega las columnas nuevas a bases viejas. Pruebas: PT-12 y #77."""
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Ejecuta las cuatro instrucciones de creación de una sola vez (docs/04, secciones 4 y 5)
        conexion.executescript(
            """
            -- Tabla sesion: una fila cada vez que se enciende el monitor
            CREATE TABLE IF NOT EXISTS sesion (
                id              INTEGER PRIMARY KEY,
                inicio          TEXT NOT NULL,
                fin             TEXT,
                alias_conductor TEXT NOT NULL,
                alias_vehiculo  TEXT NOT NULL,
                umbral_ear      REAL NOT NULL,
                umbral_segundos REAL NOT NULL,
                fuente          TEXT NOT NULL
            );

            -- Tabla evento: un cierre de ojos prolongado dentro de una sesión
            CREATE TABLE IF NOT EXISTS evento (
                id         INTEGER PRIMARY KEY,
                sesion_id  INTEGER NOT NULL REFERENCES sesion(id),
                inicio     TEXT NOT NULL,
                duracion_s REAL,
                ear_minimo REAL
            );

            -- Tabla notificacion: una alerta (N1, N2 o N3) generada por un evento
            CREATE TABLE IF NOT EXISTS notificacion (
                id        INTEGER PRIMARY KEY,
                evento_id INTEGER NOT NULL REFERENCES evento(id),
                fecha     TEXT NOT NULL,
                nivel     TEXT NOT NULL CHECK (nivel IN ('N1', 'N2', 'N3')),
                tipo      TEXT NOT NULL CHECK (tipo IN ('alarma', 'llamada_simulada', 'correo_simulado')),
                contenido TEXT,
                estado    TEXT NOT NULL CHECK (estado IN ('emitida', 'pendiente_verificacion'))
            );

            -- Tabla resumen_minuto: promedios de cada minuto de la sesión (E2-08, docs/04)
            CREATE TABLE IF NOT EXISTS resumen_minuto (
                id                INTEGER PRIMARY KEY,
                sesion_id         INTEGER NOT NULL REFERENCES sesion(id),
                numero            INTEGER NOT NULL,
                inicio            TEXT NOT NULL,
                cuadros           INTEGER NOT NULL,
                pct_rostro        REAL NOT NULL,
                brillo_promedio   REAL NOT NULL,
                parpadeo_promedio REAL,
                ear_promedio      REAL,
                confiable         INTEGER NOT NULL CHECK (confiable IN (0, 1))
            );
            """
        )
        # Columnas nuevas de la sesión (E2-08): señal de cierre y su umbral; vacías en sesiones viejas
        _agregar_columna(conexion, "sesion", "senal_cierre", "TEXT")
        _agregar_columna(conexion, "sesion", "umbral_parpadeo", "REAL")
        # Columna nueva del minuto (E2-10, #85): PERCLOS; vacía en bases creadas antes del Sprint 5
        _agregar_columna(conexion, "resumen_minuto", "perclos", "REAL")
        # Columna nueva de la notificación (E2-11, #86): verificación del supervisor; vacía = pendiente
        _agregar_columna(conexion, "notificacion", "verificacion", "TEXT")
        # Columnas nuevas de la notificación (E3-09, #79): ubicación y punto seguro de la N2
        _agregar_columna(conexion, "notificacion", "fuente_ubicacion", "TEXT")
        _agregar_columna(conexion, "notificacion", "latitud", "REAL")
        _agregar_columna(conexion, "notificacion", "longitud", "REAL")
        _agregar_columna(conexion, "notificacion", "punto_seguro", "TEXT")


def crear_sesion(ruta_bd, alias_conductor, alias_vehiculo, umbral_ear, umbral_segundos, fuente,
                 senal_cierre=None, umbral_parpadeo=None, inicio=None):
    """Registra una sesión nueva y devuelve su id. Pruebas: PT-12 y #77.

    senal_cierre y umbral_parpadeo son opcionales (Sprint 4): quien no los envía sigue funcionando igual.
    inicio es opcional (#85): solo lo usa datos_demo.py para una sesión con fecha fija; si no llega, es ahora.
    """
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Inserta la sesión; cada ? se reemplaza, en orden, por un valor de la tupla (consulta parametrizada)
        cursor = conexion.execute(
            "INSERT INTO sesion (inicio, alias_conductor, alias_vehiculo, umbral_ear, umbral_segundos, fuente, "
            "senal_cierre, umbral_parpadeo) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (inicio or _ahora(), alias_conductor, alias_vehiculo, umbral_ear, umbral_segundos, fuente,
             senal_cierre, umbral_parpadeo),
        )
        # Guarda el id que SQLite le asignó a la sesión nueva
        sesion_id = cursor.lastrowid
    # Devuelve el id, como pide el contrato entre módulos (docs/04, sección 2)
    return sesion_id


def cerrar_sesion(ruta_bd, sesion_id, fin=None):
    """Registra la hora de fin de la sesión. Prueba: PT-12.

    fin es opcional (#85): solo lo usa datos_demo.py; si no llega, es la hora actual.
    """
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Escribe la hora actual en la columna fin de esa sesión
        conexion.execute("UPDATE sesion SET fin = ? WHERE id = ?", (fin or _ahora(), sesion_id))


def registrar_evento(ruta_bd, sesion_id, inicio):
    """Registra el inicio de un evento y devuelve su id. Prueba: PT-13."""
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Inserta el evento; duración y EAR mínimo quedan vacíos hasta que se abran los ojos
        cursor = conexion.execute(
            "INSERT INTO evento (sesion_id, inicio) VALUES (?, ?)",
            (sesion_id, inicio),
        )
        # Guarda el id que SQLite le asignó al evento nuevo
        evento_id = cursor.lastrowid
    # Devuelve el id para poder cerrar el evento después
    return evento_id


def cerrar_evento(ruta_bd, evento_id, duracion_s, ear_minimo):
    """Completa la duración y el EAR mínimo del evento. Prueba: PT-13."""
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Guarda la duración con 2 decimales y el EAR con 3, como pide el diccionario de datos
        conexion.execute(
            "UPDATE evento SET duracion_s = ?, ear_minimo = ? WHERE id = ?",
            (round(duracion_s, 2), round(ear_minimo, 3), evento_id),
        )


def registrar_resumen_minuto(ruta_bd, sesion_id, minuto):
    """Guarda el resumen de un minuto de la sesión y devuelve su id (E2-08, #77).

    Entrada: id de la sesión y dict de metricas.AcumuladorMinuto con numero, inicio, cuadros,
    pct_rostro, brillo_promedio, parpadeo_promedio, ear_promedio y confiable (docs/04, sección 2),
    y desde el Sprint 5 perclos (opcional, E2-10).
    """
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Inserta el minuto; los nombres del dict son los mismos de las columnas (contrato)
        cursor = conexion.execute(
            "INSERT INTO resumen_minuto (sesion_id, numero, inicio, cuadros, pct_rostro, brillo_promedio, "
            "parpadeo_promedio, ear_promedio, confiable, perclos) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (sesion_id, minuto["numero"], minuto["inicio"], minuto["cuadros"], minuto["pct_rostro"],
             minuto["brillo_promedio"], minuto["parpadeo_promedio"], minuto["ear_promedio"],
             minuto["confiable"],
             # perclos es opcional (E2-10, #85): .get devuelve None si el minuto no lo trae
             minuto.get("perclos")),
        )
        # Guarda el id que SQLite le asignó al minuto
        minuto_id = cursor.lastrowid
    # Devuelve el id, como pide el contrato
    return minuto_id


def registrar_notificacion(ruta_bd, evento_id, nivel, tipo, contenido, estado, ubicacion=None, punto_seguro=None, fecha=None):
    """Registra una notificación (alarma, llamada o correo simulado). Prueba: PT-14.

    ubicacion y punto_seguro son opcionales (E3-09, #79), solo para la N2: los dict de
    ubicacion.obtener_ubicacion y ubicacion.punto_seguro_cercano. Quien no los envía funciona igual.
    """
    # Datos de ubicación; quedan vacíos (None) si no llegan
    fuente = ubicacion["fuente"] if ubicacion else None
    latitud = ubicacion["latitud"] if ubicacion else None
    longitud = ubicacion["longitud"] if ubicacion else None
    # El punto seguro se guarda como texto: "Nombre (tipo, X.X km)" (docs/04, sección 5)
    texto_punto = (f"{punto_seguro['nombre']} ({punto_seguro['tipo']}, {punto_seguro['distancia_km']} km)"
                   if punto_seguro else None)
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Inserta la notificación con la fecha actual; CHECK de la tabla rechaza valores no permitidos
        cursor = conexion.execute(
            "INSERT INTO notificacion (evento_id, fecha, nivel, tipo, contenido, estado, "
            "fuente_ubicacion, latitud, longitud, punto_seguro) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (evento_id, fecha or _ahora(), nivel, tipo, contenido, estado, fuente, latitud, longitud, texto_punto),
        )
        # Guarda el id que SQLite le asignó a la notificación nueva
        notificacion_id = cursor.lastrowid
    # Devuelve el id de la notificación
    return notificacion_id


# Valores permitidos para la verificación de una N3 (E2-11, docs/04 sección 5)
VERIFICACIONES = ("confirmada", "falsa_alarma")


def registrar_verificacion(ruta_bd, notificacion_id, verificacion):
    """Guarda la revisión del supervisor en una notificación N3 (E2-11, #86).

    verificacion debe ser "confirmada" o "falsa_alarma". Lanza ValueError si el valor no es válido,
    si la notificación no existe o si no es N3. Se puede corregir: una segunda llamada reemplaza la primera.
    """
    # Revisa el valor antes de abrir la base de datos
    if verificacion not in VERIFICACIONES:
        raise ValueError(f"Verificación no válida: {verificacion!r}. Use 'confirmada' o 'falsa_alarma'.")
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Busca el nivel de la notificación
        fila = conexion.execute("SELECT nivel FROM notificacion WHERE id = ?", (notificacion_id,)).fetchone()
        if fila is None:
            raise ValueError(f"No existe la notificación {notificacion_id}.")
        # Solo el correo al supervisor (N3) se verifica
        if fila[0] != "N3":
            raise ValueError(f"Solo se verifican notificaciones N3; la {notificacion_id} es {fila[0]}.")
        # Guarda la verificación
        conexion.execute("UPDATE notificacion SET verificacion = ? WHERE id = ?", (verificacion, notificacion_id))


def obtener_ultima_sesion(ruta_bd):
    """Devuelve el id de la sesión más reciente, o None si no hay sesiones. Uso: panel."""
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Busca el id más alto, que corresponde a la última sesión creada
        fila = conexion.execute("SELECT MAX(id) FROM sesion").fetchone()
    # MAX devuelve None cuando la tabla está vacía
    return fila[0]


def obtener_resumen(ruta_bd, sesion_id):
    """Devuelve los indicadores de la sesión para el panel, o None si la sesión no existe. Pruebas: PT-15, PT-16."""
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Lee los datos generales de la sesión
        sesion = conexion.execute(
                        "SELECT inicio, fin, senal_cierre, umbral_parpadeo FROM sesion WHERE id = ?", (sesion_id,)
        ).fetchone()
        # Si la sesión no existe, no hay nada que resumir: el panel lo trata como "sin datos"
        if sesion is None:
            return None
        inicio, fin, senal_cierre, umbral_parpadeo = sesion
        # Lee el resumen por minuto de la sesión, en orden (E2-08, para el gráfico del panel)
        filas_minutos = conexion.execute(
            "SELECT numero, inicio, cuadros, pct_rostro, brillo_promedio, parpadeo_promedio, ear_promedio, "
            "confiable, perclos FROM resumen_minuto WHERE sesion_id = ? ORDER BY numero",
            (sesion_id,),
        ).fetchall()
        # Lee los eventos ya cerrados (con duración), ordenados por hora (RF-17)
        filas = conexion.execute(
            "SELECT inicio, duracion_s, ear_minimo FROM evento "
            "WHERE sesion_id = ? AND duracion_s IS NOT NULL ORDER BY inicio",
            (sesion_id,),
        ).fetchall()
        # Busca el nivel más alto de las notificaciones de esta sesión; 'N3' > 'N2' > 'N1' como texto
        (nivel_maximo,) = conexion.execute(
            "SELECT MAX(n.nivel) FROM notificacion n JOIN evento e ON n.evento_id = e.id "
            "WHERE e.sesion_id = ?",
            (sesion_id,),
        ).fetchone()
        # Lee las notificaciones de la sesión, de la más antigua a la más reciente (para el panel, #14)
        filas_notificaciones = conexion.execute(
            "SELECT n.id, n.fecha, n.nivel, n.tipo, n.contenido, n.estado, n.verificacion, "
            "n.fuente_ubicacion, n.punto_seguro FROM notificacion n "
            "JOIN evento e ON n.evento_id = e.id WHERE e.sesion_id = ? ORDER BY n.fecha, n.id",
            (sesion_id,),
        ).fetchall()

    # Arma la lista de notificaciones como diccionarios; id y verificacion son del Sprint 5 (E2-11, #86)
    notificaciones = [
        {"id": notificacion_id, "fecha": fecha, "nivel": nivel, "tipo": tipo, "contenido": contenido,
         "estado": estado, "verificacion": verificacion,
         # Ubicación de la N2 (E3-09, #79); vacíos en N1, N3 y notificaciones anteriores
         "fuente_ubicacion": fuente_ubicacion, "punto_seguro": punto_seguro}
        for (notificacion_id, fecha, nivel, tipo, contenido, estado, verificacion,
             fuente_ubicacion, punto_seguro) in filas_notificaciones
    ]

    # Arma la lista de minutos como diccionarios, con los nombres de las columnas (E2-08 y E2-10)
    claves_minuto = ("numero", "inicio", "cuadros", "pct_rostro", "brillo_promedio",
                     "parpadeo_promedio", "ear_promedio", "confiable", "perclos")
    por_minuto = [dict(zip(claves_minuto, fila)) for fila in filas_minutos]

    # Arma la lista de eventos con las mismas claves que ya usa el panel
    eventos = [
        # La hora es la parte HH:MM:SS de la fecha ISO 8601
        {"hora": inicio_evento[11:19], "duracion_s": duracion, "ear_minimo": ear}
        for inicio_evento, duracion, ear in filas
    ]

    # Cuenta los eventos
    total = len(eventos)

    # Calcula los indicadores de RF-16; sin eventos, quedan en cero (PT-15)
    if total == 0:
        duracion_promedio = 0.0
        duracion_maxima = 0.0
        ear_minimo = 0.0
        mensaje = "Sin eventos"
    else:
        # Promedio de duración con 2 decimales
        duracion_promedio = round(sum(e["duracion_s"] for e in eventos) / total, 2)
        # Duración más larga
        duracion_maxima = max(e["duracion_s"] for e in eventos)
        # EAR más bajo de toda la sesión
        ear_minimo = min(e["ear_minimo"] for e in eventos)
        mensaje = "1 evento registrado" if total == 1 else f"{total} eventos registrados"

    # Devuelve todo en un diccionario para el panel (RF-15, RF-16 y RF-17)
    return {
        "sesion_id": sesion_id,
        "estado": "en curso" if fin is None else "finalizada",
        "inicio": inicio,
        "fin": fin,
        "total_eventos": total,
        "duracion_promedio": duracion_promedio,
        "duracion_maxima": duracion_maxima,
        "ear_minimo": ear_minimo,
        "nivel_maximo": nivel_maximo,
        "mensaje": mensaje,
        "eventos": eventos,
        "notificaciones": notificaciones,
        "senal_cierre": senal_cierre,
        "umbral_parpadeo": umbral_parpadeo,
        "por_minuto": por_minuto,
        # Analítica de la sesión (E2-10, #85, docs/05 sección 1d)
        "analitica": calcular_analitica(inicio, fin, [inicio_evento for inicio_evento, _, _ in filas], por_minuto),
    }


def _fecha(texto):
    """Convierte una fecha ISO 8601 (con espacio o con T) en datetime. Uso interno."""
    return datetime.fromisoformat(texto)


def calcular_analitica(inicio, fin, inicios_eventos, por_minuto, ahora=None):
    """Calcula la analítica de la sesión según docs/05, sección 1d (E2-10, #85).

    Entrada: inicio y fin de la sesión (fin es None si sigue en curso), la hora de inicio de cada
    evento cerrado, la lista por_minuto de obtener_resumen y, solo en las pruebas, la hora actual.
    Salida: dict con perclos, eventos_por_hora y minutos_hasta_primer_evento; cada uno None si no aplica.
    """
    # PERCLOS de la sesión: promedio de los minutos, ponderado por los cuadros con rostro de cada minuto
    suma = 0.0
    peso_total = 0.0
    for minuto in por_minuto:
        # Los minutos sin PERCLOS (sin rostro o de bases viejas) no cuentan
        if minuto["perclos"] is None:
            continue
        # Cuadros con rostro del minuto = cuadros x % de rostro
        peso = minuto["cuadros"] * minuto["pct_rostro"] / 100
        suma += minuto["perclos"] * peso
        peso_total += peso
    perclos = round(suma / peso_total, 1) if peso_total > 0 else None

    # Eventos por hora: eventos / horas de sesión, hasta fin o hasta ahora si sigue en curso
    momento_final = _fecha(fin) if fin else (ahora or datetime.now())
    segundos = (momento_final - _fecha(inicio)).total_seconds()
    # Vacío si la sesión dura menos de 1 minuto (sería un número engañoso)
    eventos_por_hora = round(len(inicios_eventos) / (segundos / 3600), 1) if segundos >= 60 else None

    # Minutos hasta el primer evento, con 1 decimal; vacío si no hubo eventos
    if inicios_eventos:
        primero = min(_fecha(texto) for texto in inicios_eventos)
        minutos_hasta_primer_evento = round((primero - _fecha(inicio)).total_seconds() / 60, 1)
    else:
        minutos_hasta_primer_evento = None

    return {
        "perclos": perclos,
        "eventos_por_hora": eventos_por_hora,
        "minutos_hasta_primer_evento": minutos_hasta_primer_evento,
    }


def obtener_historial_alertas(ruta_bd, sesion_id):
    """Devuelve los datos que necesita alerts.evaluar_nivel para una sesión. Uso: monitor (#13).

    Salida: tupla (eventos, notificaciones)
        eventos: lista de datetime con la hora de inicio de cada evento de la sesión.
        notificaciones: lista de tuplas (nivel, datetime) con las N2 y N3 ya emitidas.
    """
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Lee la hora de inicio de todos los eventos de la sesión
        filas_eventos = conexion.execute(
            "SELECT inicio FROM evento WHERE sesion_id = ? ORDER BY inicio", (sesion_id,)
        ).fetchall()
        # Lee las notificaciones N2 y N3 de la sesión (N1 no participa en el escalamiento)
        filas_notificaciones = conexion.execute(
            "SELECT n.nivel, n.fecha FROM notificacion n JOIN evento e ON n.evento_id = e.id "
            "WHERE e.sesion_id = ? AND n.nivel IN ('N2', 'N3') ORDER BY n.fecha",
            (sesion_id,),
        ).fetchall()
    # Convierte los textos ISO 8601 de la base de datos en datetime
    eventos = [datetime.fromisoformat(inicio) for (inicio,) in filas_eventos]
    notificaciones = [(nivel, datetime.fromisoformat(fecha)) for nivel, fecha in filas_notificaciones]
    # Devuelve ambas listas
    return eventos, notificaciones