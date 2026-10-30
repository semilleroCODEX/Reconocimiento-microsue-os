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


def crear_tablas(ruta_bd):
    """Crea las tablas sesion, evento y notificacion si no existen. Prueba: PT-12."""
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Ejecuta las tres instrucciones de creación de una sola vez (docs/04, secciones 4 y 5)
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
            """
        )


def crear_sesion(ruta_bd, alias_conductor, alias_vehiculo, umbral_ear, umbral_segundos, fuente):
    """Registra una sesión nueva y devuelve su id. Prueba: PT-12."""
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Inserta la sesión; cada ? se reemplaza, en orden, por un valor de la tupla (consulta parametrizada)
        cursor = conexion.execute(
            "INSERT INTO sesion (inicio, alias_conductor, alias_vehiculo, umbral_ear, umbral_segundos, fuente) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (_ahora(), alias_conductor, alias_vehiculo, umbral_ear, umbral_segundos, fuente),
        )
        # Guarda el id que SQLite le asignó a la sesión nueva
        sesion_id = cursor.lastrowid
    # Devuelve el id, como pide el contrato entre módulos (docs/04, sección 2)
    return sesion_id


def cerrar_sesion(ruta_bd, sesion_id):
    """Registra la hora de fin de la sesión. Prueba: PT-12."""
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Escribe la hora actual en la columna fin de esa sesión
        conexion.execute("UPDATE sesion SET fin = ? WHERE id = ?", (_ahora(), sesion_id))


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


def registrar_notificacion(ruta_bd, evento_id, nivel, tipo, contenido, estado):
    """Registra una notificación (alarma, llamada o correo simulado). Prueba: PT-14."""
    # Abre la base de datos
    with _conectar(ruta_bd) as conexion:
        # Inserta la notificación con la fecha actual; CHECK de la tabla rechaza valores no permitidos
        cursor = conexion.execute(
            "INSERT INTO notificacion (evento_id, fecha, nivel, tipo, contenido, estado) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (evento_id, _ahora(), nivel, tipo, contenido, estado),
        )
        # Guarda el id que SQLite le asignó a la notificación nueva
        notificacion_id = cursor.lastrowid
    # Devuelve el id de la notificación
    return notificacion_id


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
            "SELECT inicio, fin FROM sesion WHERE id = ?", (sesion_id,)
        ).fetchone()
        # Si la sesión no existe, no hay nada que resumir: el panel lo trata como "sin datos"
        if sesion is None:
            return None
        inicio, fin = sesion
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
            "SELECT n.fecha, n.nivel, n.tipo, n.contenido, n.estado FROM notificacion n "
            "JOIN evento e ON n.evento_id = e.id WHERE e.sesion_id = ? ORDER BY n.fecha, n.id",
            (sesion_id,),
        ).fetchall()

    # Arma la lista de notificaciones como diccionarios
    notificaciones = [
        {"fecha": fecha, "nivel": nivel, "tipo": tipo, "contenido": contenido, "estado": estado}
        for fecha, nivel, tipo, contenido, estado in filas_notificaciones
    ]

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