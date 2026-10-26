"""Motor de alertas: reglas de escalamiento N2 y N3.

Responsable: Lorena Castro (frente B).
Contrato: docs/04_arquitectura_y_datos.md, sección 2.
Reglas: RN-05 a RN-07 y docs/05_reglas_de_alertas.md.
"""

# timedelta representa una duración, por ejemplo "5 minutos"
from datetime import timedelta

# Parámetros de escalamiento: eventos para N2, ventanas y enfriamiento
import config


def _ultima_fecha(notificaciones, nivel):
    """Devuelve la fecha más reciente de un nivel, o None si nunca ocurrió. Uso interno."""
    # Toma solo las fechas de las notificaciones de ese nivel
    fechas = [fecha for nivel_notificacion, fecha in notificaciones if nivel_notificacion == nivel]
    # max da la más reciente; si la lista está vacía, devuelve None
    return max(fechas) if fechas else None


def _en_enfriamiento(notificaciones, nivel, ahora):
    """Indica si ese nivel ya se emitió hace menos de ENFRIAMIENTO_MIN (RN-07). Uso interno."""
    # Busca la última vez que se emitió ese nivel
    ultima = _ultima_fecha(notificaciones, nivel)
    # Está en enfriamiento si existe y no han pasado los minutos de espera
    return ultima is not None and ahora - ultima < timedelta(minutes=config.ENFRIAMIENTO_MIN)


def evaluar_nivel(eventos, notificaciones, ahora):
    """Decide si un evento nuevo escala a N2 o N3.

    Entrada:
        eventos: lista de horas de inicio (datetime) de los eventos de la sesión, incluido el nuevo.
        notificaciones: lista de tuplas (nivel, fecha) con las notificaciones N2 y N3 ya emitidas.
        ahora: momento del evento nuevo (datetime).
    Salida: "N2", "N3" o None.
    Pruebas: PT-06 a PT-11.
    """
    # --- N3 (RN-06): un evento nuevo dentro de los minutos siguientes a una N2 ---
    # Busca la última N2 emitida
    ultima_n2 = _ultima_fecha(notificaciones, "N2")
    # Hay N3 si hubo N2 antes de este evento, dentro de la ventana, y N3 no está en enfriamiento
    if (
        ultima_n2 is not None
        and timedelta(0) < ahora - ultima_n2 <= timedelta(minutes=config.VENTANA_N3_MIN)
        and not _en_enfriamiento(notificaciones, "N3", ahora)
    ):
        return "N3"

    # --- N2 (RN-05): suficientes eventos dentro de la ventana ---
    # Momento en que empieza la ventana, contando hacia atrás desde ahora
    inicio_ventana = ahora - timedelta(minutes=config.VENTANA_N2_MIN)
    # Cuenta los eventos que ocurrieron dentro de la ventana (bordes incluidos)
    eventos_en_ventana = [e for e in eventos if inicio_ventana <= e <= ahora]
    # Hay N2 si se alcanzó el número de eventos y N2 no está en enfriamiento (RN-07)
    if len(eventos_en_ventana) >= config.EVENTOS_PARA_N2 and not _en_enfriamiento(
        notificaciones, "N2", ahora
    ):
        return "N2"

    # Si no se cumple ninguna regla, no hay escalamiento
    return None