"""Inserta una sesión de ejemplo con los 4 eventos de docs/05, sección 4.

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


def contenido(nivel, fecha_hora, duracion, ear):
    """Devuelve el texto de cada notificación usando los textos de alerts.py."""
    # N1: alarma sonora del monitor
    if nivel == "N1":
        return "Alarma sonora en el monitor"
    # N2: llamada simulada con el mensaje de pausa
    if nivel == "N2":
        return alerts.contenido_llamada()
    # N3: correo simulado al supervisor con la plantilla de docs/05
    return alerts.contenido_correo(fecha_hora, ear, duracion)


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
    )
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
            texto = contenido(nivel, fecha_hora, duracion, ear)
            database.registrar_notificacion(config.RUTA_BD, evento_id, nivel, tipo, texto, estado)

    # Muestra el resumen para comprobar que coincide con docs/05
    resumen = database.obtener_resumen(config.RUTA_BD, sesion_id)
    print(f"Sesión de ejemplo creada con id {sesion_id} en {config.RUTA_BD}")
    print(f"Eventos: {resumen['total_eventos']} | Promedio: {resumen['duracion_promedio']} s | "
          f"Máximo: {resumen['duracion_maxima']} s | EAR mínimo: {resumen['ear_minimo']} | "
          f"Nivel más alto: {resumen['nivel_maximo']}")
    print(f"Notificaciones guardadas: {len(resumen['notificaciones'])}")


# Solo se ejecuta cuando el archivo se corre directamente
if __name__ == "__main__":
    main()