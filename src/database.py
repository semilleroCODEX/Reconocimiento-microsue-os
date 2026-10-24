"""Acceso a la base de datos SQLite compartida por el monitor y el panel.

Responsable: Lorena Castro (frente B).
Diseño: docs/04_arquitectura_y_datos.md, secciones 4 y 5.
Reglas: consultas parametrizadas (?) y PRAGMA foreign_keys = ON.
"""


def crear_tablas(ruta_bd):
    """Crea las tablas sesion, evento y notificacion si no existen. Prueba: PT-12."""
    raise NotImplementedError("Pendiente: día 2 (Lorena)")


def crear_sesion(ruta_bd, alias_conductor, alias_vehiculo, umbral_ear, umbral_segundos, fuente):
    """Registra una sesión nueva y devuelve su id. Prueba: PT-12."""
    raise NotImplementedError("Pendiente: día 2 (Lorena)")


def cerrar_sesion(ruta_bd, sesion_id):
    """Registra la hora de fin de la sesión. Prueba: PT-12."""
    raise NotImplementedError("Pendiente: día 2 (Lorena)")


def registrar_evento(ruta_bd, sesion_id, inicio):
    """Registra el inicio de un evento y devuelve su id. Prueba: PT-13."""
    raise NotImplementedError("Pendiente: día 2 (Lorena)")


def cerrar_evento(ruta_bd, evento_id, duracion_s, ear_minimo):
    """Completa la duración y el EAR mínimo del evento. Prueba: PT-13."""
    raise NotImplementedError("Pendiente: día 2 (Lorena)")


def registrar_notificacion(ruta_bd, evento_id, nivel, tipo, contenido, estado):
    """Registra una notificación (alarma, llamada o correo simulado). Prueba: PT-14."""
    raise NotImplementedError("Pendiente: día 4 (Lorena)")


def obtener_resumen(ruta_bd, sesion_id):
    """Devuelve los indicadores de la sesión para el panel. Pruebas: PT-15, PT-16."""
    raise NotImplementedError("Pendiente: día 3 (Lorena)")
