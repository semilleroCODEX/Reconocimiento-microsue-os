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

# Cómo se nombra cada tipo de punto seguro en el mensaje de la llamada (E3-09)
NOMBRES_TIPO = {
    "estacion": "estación de servicio",
    "peaje": "peaje",
    "area_descanso": "área de descanso",
}


def contenido_llamada(punto_seguro=None):
    """Devuelve el mensaje de la llamada simulada (N2). Usa config.MENSAJE_PAUSA (docs/05, sección 3).

    punto_seguro es opcional (E3-09, #79): dict de ubicacion.punto_seguro_cercano. Si llega, el mensaje
    agrega el punto seguro más cercano; si es None, la llamada queda igual que antes.
    """
    # El texto vive en config.py para que el panel y las alertas usen exactamente el mismo
    if punto_seguro is None:
        return config.MENSAJE_PAUSA
    tipo = NOMBRES_TIPO.get(punto_seguro["tipo"], punto_seguro["tipo"])
    return (f"{config.MENSAJE_PAUSA} El punto seguro más cercano es {punto_seguro['nombre']} "
            f"({tipo}, a {punto_seguro['distancia_km']} km).")


def contenido_correo(fecha_hora, ear_minimo, duracion_s):
    """Devuelve el texto del correo simulado al supervisor (N3), según la plantilla de docs/05.

    Entrada: fecha_hora (datetime del evento), ear_minimo (float) y duracion_s (float).
    Salida: texto del correo. Solo usa alias ficticios (RNF-04) y nunca se envía.
    """
    # Arma el correo línea por línea con los datos del evento
    return (
        f"Asunto: ALERTA DE POSIBLE MICROSUEÑO – Vehículo {config.ALIAS_VEHICULO}\n"
        "\n"
        f"Conductor: {config.ALIAS_CONDUCTOR}\n"
        f"Vehículo: {config.ALIAS_VEHICULO}\n"
        f"Fecha y hora: {fecha_hora:%Y-%m-%d %H:%M:%S}\n"
        "Tipo de evento: Posible microsueño\n"
        f"EAR mínimo: {ear_minimo:.3f}\n"
        f"Duración de ojos cerrados: {duracion_s:.2f} s\n"
        "Acciones ejecutadas: alarma sonora, llamada simulada, pausa activa recomendada\n"
        "Estado: PENDIENTE DE VERIFICACIÓN\n"
        "\n"
        "Mensaje generado por un prototipo académico. No se ha enviado a ningún destinatario."
    )
