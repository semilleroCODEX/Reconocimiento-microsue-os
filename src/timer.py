"""Medición de la duración de los cierres oculares.

Responsable: Liseth Roa (frente A).
Contrato: docs/04_arquitectura_y_datos.md, sección 2.
Reglas: RN-02, RN-03, RN-04 y RN-09 (docs/02_requisitos.md).
Recibe el tiempo como parámetro para poder probarse sin cámara (RNF-02).
"""


class TemporizadorCierre:
    """Acumula el tiempo continuo con los ojos cerrados."""

    def __init__(self, umbral_ear, umbral_segundos):
        # Por debajo de este EAR, el ojo se considera cerrado (RN-01)
        self.umbral_ear = umbral_ear
        # Segundos continuos con los ojos cerrados para registrar un evento (RN-02)
        self.umbral_segundos = umbral_segundos
        # Arranca con los ojos abiertos y sin ningún cierre en curso
        self._reiniciar()

    def _reiniciar(self):
        # Momento en que empezó el cierre actual (None si los ojos están abiertos)
        self.inicio_cierre = None
        # EAR más bajo durante el cierre actual
        self.ear_minimo = None
        # Indica si el cierre actual ya se registró como evento (RN-04: una sola vez)
        self.evento_activo = False

    def actualizar(self, ear, ahora):
        """Procesa un cuadro.

        Entrada: ear (float o None si no hay rostro) y ahora (segundos, time.monotonic()).
        Salida: dict con las claves
            "cerrado" (bool), "duracion" (float), "evento_nuevo" (bool)
            y "evento_terminado" (dict con inicio, duración y EAR mínimo, o None).
        Pruebas: PT-03, PT-04, PT-05.
        """
        # Valores por defecto: en la mayoría de los cuadros no pasa nada especial
        evento_nuevo = False
        evento_terminado = None

        # Los ojos están cerrados si hay rostro y el EAR está por debajo del umbral
        ojos_cerrados = ear is not None and ear < self.umbral_ear

        if ojos_cerrados:
            # Si es el primer cuadro con los ojos cerrados, empieza a contar
            if self.inicio_cierre is None:
                self.inicio_cierre = ahora
                self.ear_minimo = ear
            # Si el cierre ya estaba en curso, actualiza el EAR más bajo
            else:
                self.ear_minimo = min(self.ear_minimo, ear)

            # Tiempo que llevan cerrados los ojos
            duracion = ahora - self.inicio_cierre

            # Al llegar al umbral por primera vez, avisa que hay un evento nuevo
            if not self.evento_activo and duracion >= self.umbral_segundos:
                self.evento_activo = True
                evento_nuevo = True
        else:
            # Ojos abiertos o sin rostro (RN-03, RN-09): si había un evento, se cierra
            if self.evento_activo:
                evento_terminado = {
                    "inicio": self.inicio_cierre,
                    "duracion": ahora - self.inicio_cierre,
                    "ear_minimo": self.ear_minimo,
                }
            # En cualquier caso, el temporizador vuelve a cero
            self._reiniciar()
            duracion = 0.0

        # Resultado del cuadro, con las claves del contrato
        return {
            "cerrado": ojos_cerrados,
            "duracion": duracion,
            "evento_nuevo": evento_nuevo,
            "evento_terminado": evento_terminado,
        }
