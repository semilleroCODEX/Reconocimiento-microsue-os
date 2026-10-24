"""Medición de la duración de los cierres oculares.

Responsable: Liseth Roa (frente A).
Contrato: docs/04_arquitectura_y_datos.md, sección 2.
Reglas: RN-02, RN-03, RN-04 y RN-09 (docs/02_requisitos.md).
Recibe el tiempo como parámetro para poder probarse sin cámara (RNF-02).
"""


class TemporizadorCierre:
    """Acumula el tiempo continuo con los ojos cerrados."""

    def __init__(self, umbral_ear, umbral_segundos):
        # Guarda los umbrales con los que se evaluará cada cuadro
        self.umbral_ear = umbral_ear
        self.umbral_segundos = umbral_segundos

    def actualizar(self, ear, ahora):
        """Procesa un cuadro.

        Entrada: ear (float o None si no hay rostro) y ahora (segundos, time.monotonic()).
        Salida: dict con las claves
            "cerrado" (bool), "duracion" (float), "evento_nuevo" (bool)
            y "evento_terminado" (dict con duración y EAR mínimo, o None).
        Pruebas: PT-03, PT-04, PT-05.
        """
        # Pendiente: día 3
        raise NotImplementedError("Pendiente: día 3 (Liseth)")
