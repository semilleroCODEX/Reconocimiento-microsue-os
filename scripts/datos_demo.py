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

# Configuración del proyecto: ruta de la base de datos, alias y umbrales
import config
# Funciones de la base de datos
import database

# Los 4 eventos del ejemplo calculado de docs/05: hora, duración (s), EAR mínimo y alertas que generó
EVENTOS_EJEMPLO = [
    ("10:00:05", 2.58, 0.142, ["N1"]),
    ("10:01:40", 2.10, 0.135, ["N1"]),
    ("10:03:10", 3.05, 0.150, ["N1", "N2"]),
    ("10:05:30", 2.40, 0.128, ["N1", "N3"]),
]

# Tipo, contenido y estado de cada nivel de alerta (docs/04, sección 5)
NOTIFICACIONES = {
    "N1": ("alarma", "Alarma sonora en el monitor", "emitida"),
    "N2": ("llamada_simulada", config.MENSAJE_PAUSA, "emitida"),
    "N3": ("correo_simulado", "Correo simulado al supervisor (datos ficticios)", "pendiente_verificacion"),
}

# Fecha fija para los eventos de ejemplo
FECHA_DEMO = "2026-10-26"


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
        # Registra el inicio del evento con fecha y hora
        evento_id = database.registrar_evento(config.RUTA_BD, sesion_id, f"{FECHA_DEMO} {hora}")
        # Lo cierra con su duración y su EAR mínimo
        database.cerrar_evento(config.RUTA_BD, evento_id, duracion, ear)
        # Registra las alertas que generó ese evento
        for nivel in niveles:
            tipo, contenido, estado = NOTIFICACIONES[nivel]
            database.registrar_notificacion(config.RUTA_BD, evento_id, nivel, tipo, contenido, estado)

    # Muestra el resumen para comprobar que coincide con docs/05
    resumen = database.obtener_resumen(config.RUTA_BD, sesion_id)
    print(f"Sesión de ejemplo creada con id {sesion_id} en {config.RUTA_BD}")
    print(f"Eventos: {resumen['total_eventos']} | Promedio: {resumen['duracion_promedio']} s | "
          f"Máximo: {resumen['duracion_maxima']} s | EAR mínimo: {resumen['ear_minimo']} | "
          f"Nivel más alto: {resumen['nivel_maximo']}")


# Solo se ejecuta cuando el archivo se corre directamente
if __name__ == "__main__":
    main()