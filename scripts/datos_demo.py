"""Inserta una sesión de ejemplo con los 4 eventos de docs/05, sección 4, y 7 minutos de resumen.

Responsable: Lorena Castro (frente B).
Uso: python scripts/datos_demo.py
Permite que Sebastián construya el panel sin esperar al monitor (riesgo R-06).
Solo usa datos ficticios (RNF-04).
"""

# sys y Path permiten importar los módulos de la carpeta src/
import sys
from pathlib import Path

# Agrega la carpeta src/ a las rutas donde Python busca módulos
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

# datetime convierte la fecha y hora de cada evento para el correo simulado
from datetime import datetime

# Configuración del proyecto: ruta de la base de datos, alias y umbrales
import config
# Funciones de la base de datos
import database
# Textos de la llamada y del correo simulados
import alerts
# Ubicación simulada y punto seguro de la N2 (E3-09, #79)
import ubicacion

# Los 4 eventos del ejemplo calculado de docs/05: hora, duración (s), EAR mínimo y alertas que generó
EVENTOS_EJEMPLO = [
    ("10:00:05", 2.58, 0.142, ["N1"]),
    ("10:01:40", 2.10, 0.135, ["N1"]),
    ("10:03:10", 3.05, 0.150, ["N1", "N2"]),
    ("10:05:30", 2.40, 0.128, ["N1", "N3"]),
]

# Tipo y estado de cada nivel de alerta (docs/04, sección 5)
TIPOS = {
    "N1": ("alarma", "emitida"),
    "N2": ("llamada_simulada", "emitida"),
    "N3": ("correo_simulado", "pendiente_verificacion"),
}

# Fecha fija para los eventos de ejemplo
FECHA_DEMO = "2026-10-26"

# Inicio y fin de la sesión de ejemplo, para que la analítica (#85) dé valores coherentes con los eventos
INICIO_DEMO = f"{FECHA_DEMO} 10:00:00"
FIN_DEMO = f"{FECHA_DEMO} 10:06:30"

# Resumen de 7 minutos de ejemplo (E2-08, #77): hora de inicio, cuadros, % rostro, brillo,
# parpadeo promedio, EAR promedio y PERCLOS (E2-10, #85). El minuto 4 tiene poca luz para probar
# el indicador de calidad (E2-09). El minuto 6 está incompleto, como pasa al cerrar el monitor.
# Los minutos con un evento (0, 1, 3 y 5) tienen un PERCLOS más alto.
MINUTOS_EJEMPLO = [
    ("10:00:00", 1740, 97.5, 112.4, 0.210, 0.268, 6.2),
    ("10:01:00", 1735, 96.8, 110.9, 0.195, 0.271, 5.4),
    ("10:02:00", 1742, 98.1, 108.3, 0.188, 0.274, 1.9),
    ("10:03:00", 1738, 95.4, 104.7, 0.246, 0.259, 7.3),
    ("10:04:00", 1104, 71.2, 38.6, 0.302, 0.233, 3.6),
    ("10:05:00", 1731, 94.9, 101.2, 0.263, 0.251, 6.0),
    ("10:06:00", 870, 96.3, 99.8, 0.201, 0.270, 2.1),
]


def contenido(nivel, fecha_hora, duracion, ear, punto=None):
    """Devuelve el texto de cada notificación usando los textos de alerts.py."""
    # N1: alarma sonora del monitor
    if nivel == "N1":
        return "Alarma sonora en el monitor"
    # N2: llamada simulada con el mensaje de pausa
    if nivel == "N2":
        return alerts.contenido_llamada(punto)
    # N3: correo simulado al supervisor con la plantilla de docs/05
    return alerts.contenido_correo(fecha_hora, ear, duracion)


def minuto_ejemplo(numero, hora, cuadros, pct_rostro, brillo, parpadeo, ear, perclos):
    """Arma el dict de un minuto con los mismos campos de resumen_minuto (docs/04, sección 2)."""
    # El minuto es confiable si cumple los dos umbrales de calidad de config.py (E2-09)
    confiable = pct_rostro >= config.UMBRAL_CALIDAD_ROSTRO and brillo >= config.UMBRAL_CALIDAD_BRILLO
    return {
        "numero": numero,
        "inicio": f"{FECHA_DEMO}T{hora}",
        "cuadros": cuadros,
        "pct_rostro": pct_rostro,
        "brillo_promedio": brillo,
        "parpadeo_promedio": parpadeo,
        "ear_promedio": ear,
        # SQLite guarda 1 o 0
        "confiable": 1 if confiable else 0,
        # % de los cuadros con rostro con el ojo cerrado (E2-10, #85)
        "perclos": perclos,
    }


def main():
    # Crea las tablas si todavía no existen
    database.crear_tablas(config.RUTA_BD)
    # Crea una sesión nueva con los alias ficticios y los umbrales de config.py
    sesion_id = database.crear_sesion(
        config.RUTA_BD,
        config.ALIAS_CONDUCTOR,
        config.ALIAS_VEHICULO,
        config.UMBRAL_EAR,
        config.UMBRAL_SEGUNDOS,
        "datos_demo",
        # Señal y umbral vigentes, para que el panel los lea de la sesión (E2-08, #77)
        senal_cierre=config.SENAL_CIERRE,
        umbral_parpadeo=config.UMBRAL_PARPADEO,
        # Inicio fijo, el mismo día de los eventos (#85)
        inicio=INICIO_DEMO,
    )
    # Guarda los 7 minutos de ejemplo; enumerate da el número de cada minuto: 0, 1, 2…
    for numero, datos in enumerate(MINUTOS_EJEMPLO):
        database.registrar_resumen_minuto(config.RUTA_BD, sesion_id, minuto_ejemplo(numero, *datos))
    # Recorre los eventos del ejemplo
    for hora, duracion, ear, niveles in EVENTOS_EJEMPLO:
        # Fecha y hora completas del evento
        fecha_hora = datetime.fromisoformat(f"{FECHA_DEMO} {hora}")
        # Registra el inicio del evento con fecha y hora
        evento_id = database.registrar_evento(config.RUTA_BD, sesion_id, f"{FECHA_DEMO} {hora}")
        # Lo cierra con su duración y su EAR mínimo
        database.cerrar_evento(config.RUTA_BD, evento_id, duracion, ear)
        # Registra las alertas que generó ese evento, con su texto
        for nivel in niveles:
            tipo, estado = TIPOS[nivel]
            # Solo la N2 lleva la ubicación simulada y el punto seguro más cercano (E3-09, #79)
            posicion = ubicacion.obtener_ubicacion() if nivel == "N2" else None
            punto = (ubicacion.punto_seguro_cercano(posicion["latitud"], posicion["longitud"])
                     if posicion else None)
            texto = contenido(nivel, fecha_hora, duracion, ear, punto)
            database.registrar_notificacion(config.RUTA_BD, evento_id, nivel, tipo, texto, estado,
                                            ubicacion=posicion, punto_seguro=punto , fecha=f"{FECHA_DEMO} {hora}")

    # Cierra la sesión con su hora de fin fija, para calcular los eventos por hora (#85)
    database.cerrar_sesion(config.RUTA_BD, sesion_id, fin=FIN_DEMO)

    # Muestra el resumen para comprobar que coincide con docs/05
    resumen = database.obtener_resumen(config.RUTA_BD, sesion_id)
    print(f"Sesión de ejemplo creada con id {sesion_id} en {config.RUTA_BD}")
    print(f"Eventos: {resumen['total_eventos']} | Promedio: {resumen['duracion_promedio']} s | "
          f"Máximo: {resumen['duracion_maxima']} s | EAR mínimo: {resumen['ear_minimo']} | "
          f"Nivel más alto: {resumen['nivel_maximo']}")
    print(f"Notificaciones guardadas: {len(resumen['notificaciones'])}")
    # Cuenta los minutos que no cumplen la calidad
    no_confiables = sum(1 for minuto in resumen["por_minuto"] if not minuto["confiable"])
    print(f"Señal: {resumen['senal_cierre']} | Umbral: {resumen['umbral_parpadeo']} | "
          f"Minutos: {len(resumen['por_minuto'])} ({no_confiables} no confiable)")
    analitica = resumen["analitica"]
    print(f"PERCLOS: {analitica['perclos']} % | Eventos por hora: {analitica['eventos_por_hora']} | "
          f"Minutos hasta el primer evento: {analitica['minutos_hasta_primer_evento']}")


# Solo se ejecuta cuando el archivo se corre directamente
if __name__ == "__main__":
    main()