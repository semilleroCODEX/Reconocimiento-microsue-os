"""Medición de la duración de los cierres oculares.

Responsable: Liseth Roa (frente A).
Contrato: docs/04_arquitectura_y_datos.md, sección 2.
Reglas: RN-01 a RN-04 y RN-09 (docs/02_requisitos.md).
Recibe el tiempo como parámetro para poder probarse sin cámara (RNF-02).
Señal de cierre configurable (issue #15): EAR bajo el umbral o parpadeo sobre el umbral.
"""

# Señales válidas para decidir si los ojos están cerrados
SENALES = ("ear", "parpadeo")


class TemporizadorCierre:
    """Acumula el tiempo continuo con los ojos cerrados."""

    def __init__(self, umbral_ear, umbral_segundos, senal="ear", umbral_parpadeo=None):
        # Señal que decide el cierre: "ear" (por defecto, RN-01) o "parpadeo" (issue #15)
        if senal not in SENALES:
            raise ValueError(f"senal debe ser una de {SENALES}")
        if senal == "parpadeo" and umbral_parpadeo is None:
            raise ValueError("con senal='parpadeo' hay que indicar umbral_parpadeo")
        self.senal = senal
        # Por debajo de este EAR, el ojo se considera cerrado (modo "ear")
        self.umbral_ear = umbral_ear
        # Por encima de este puntaje de parpadeo, el ojo se considera cerrado (modo "parpadeo")
        self.umbral_parpadeo = umbral_parpadeo
        # Segundos continuos con los ojos cerrados para registrar un evento (RN-02)
        self.umbral_segundos = umbral_segundos
        # Arranca con los ojos abiertos y sin ningún cierre en curso
        self._reiniciar()

    def _reiniciar(self):
        # Momento en que empezó el cierre actual (None si los ojos están abiertos)
        self.inicio_cierre = None
        # EAR más bajo durante el cierre actual (se guarda en la base de datos en ambos modos)
        self.ear_minimo = None
        # Indica si el cierre actual ya se registró como evento (RN-04: una sola vez)
        self.evento_activo = False

    def _ojos_cerrados(self, ear, parpadeo):
        """Decide si los ojos están cerrados en este cuadro según la señal elegida."""
        if self.senal == "parpadeo":
            return parpadeo is not None and parpadeo > self.umbral_parpadeo
        return ear is not None and ear < self.umbral_ear

    def actualizar(self, ear, ahora, parpadeo=None):
        """Procesa un cuadro.

        Entrada: ear (float o None si no hay rostro), ahora (segundos, time.monotonic())
            y parpadeo (float o None; solo se usa con senal="parpadeo").
        Salida: dict con las claves
            "cerrado" (bool), "duracion" (float), "evento_nuevo" (bool)
            y "evento_terminado" (dict con inicio, duración y EAR mínimo, o None).
        Pruebas: PT-03, PT-04, PT-05 y las del modo parpadeo.
        """
        # Valores por defecto: en la mayoría de los cuadros no pasa nada especial
        evento_nuevo = False
        evento_terminado = None

        # Los ojos están cerrados según la señal elegida
        ojos_cerrados = self._ojos_cerrados(ear, parpadeo)

        if ojos_cerrados:
            # Si es el primer cuadro con los ojos cerrados, empieza a contar
            if self.inicio_cierre is None:
                self.inicio_cierre = ahora
                self.ear_minimo = ear
            # Si el cierre ya estaba en curso, actualiza el EAR más bajo (ignora cuadros sin EAR)
            elif ear is not None:
                self.ear_minimo = ear if self.ear_minimo is None else min(self.ear_minimo, ear)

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
