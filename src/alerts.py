"""Motor de alertas: reglas de escalamiento N2 y N3.

Responsable: Lorena Castro (frente B).
Contrato: docs/04_arquitectura_y_datos.md, sección 2.
Reglas: RN-05 a RN-07 y docs/05_reglas_de_alertas.md.
"""


def evaluar_nivel(eventos, notificaciones, ahora):
    """Decide si un evento nuevo escala a N2 o N3.

    Entrada:
        eventos: lista de eventos recientes (con su hora de inicio).
        notificaciones: lista de notificaciones recientes (con nivel y fecha).
        ahora: momento del evento nuevo.
    Salida: "N2", "N3" o None.
    Pruebas: PT-06 a PT-11.
    """
    # Pendiente: día 3
    raise NotImplementedError("Pendiente: día 3 (Lorena)")
