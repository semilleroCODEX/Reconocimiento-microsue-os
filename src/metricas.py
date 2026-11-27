"""Métricas del monitor: resumen por minuto (E2-08) y calidad de la señal (E2-09).

Responsable: Liseth Roa (frente A).
Contrato: docs/04_arquitectura_y_datos.md, sección 2.
Reglas de calidad: docs/05_reglas_de_alertas.md, sección 1c.
Solo maneja números: nunca recibe ni guarda imágenes (D-6).
"""

# timedelta: calcular la hora de inicio de cada minuto
from datetime import timedelta

# deque: lista con salida rápida por el principio, para la ventana de los últimos segundos
from collections import deque

# Umbrales de calidad de la señal (UMBRAL_CALIDAD_ROSTRO, UMBRAL_CALIDAD_BRILLO)
import config


def evaluar_calidad(pct_rostro, brillo):
    """Decide si la señal es confiable (E2-09, docs/05 sección 1c).

    Entrada: porcentaje de cuadros con rostro (0 a 100) y brillo promedio (0 a 255).
    Salida: dict con confiable (bool) y motivo ("poco_rostro", "poca_luz" o None).
    """
    # Primero el rostro: sin rostro no hay ojos que medir, aunque haya buena luz
    if pct_rostro < config.UMBRAL_CALIDAD_ROSTRO:
        return {"confiable": False, "motivo": "poco_rostro"}
    # Luego la luz: con poca luz el parpadeo y el EAR pierden precisión (PA-09)
    if brillo < config.UMBRAL_CALIDAD_BRILLO:
        return {"confiable": False, "motivo": "poca_luz"}
    # Si pasa las dos revisiones, la señal es confiable
    return {"confiable": True, "motivo": None}


def _promedio(valores, decimales):
    """Promedio redondeado de una lista, o None si la lista está vacía. Uso interno."""
    # Sin valores (por ejemplo, un minuto sin rostro) no hay promedio
    if not valores:
        return None
    # Suma, divide y redondea a los decimales del diccionario de datos (docs/04, sección 5)
    return round(sum(valores) / len(valores), decimales)


class AcumuladorMinuto:
    """Junta los datos de cada cuadro y entrega un resumen por cada minuto de la sesión (E2-08)."""

    def __init__(self, inicio_sesion):
        # Fecha y hora (datetime) en que empezó la sesión: sirve para calcular el inicio de cada minuto
        self.inicio_sesion = inicio_sesion
        # Número del minuto que se está acumulando (None hasta que llega el primer cuadro)
        self._numero = None
        # Deja en cero los acumuladores del minuto
        self._reiniciar()

    def _reiniciar(self):
        """Vacía los acumuladores para empezar un minuto nuevo. Uso interno."""
        # Cuadros procesados en el minuto
        self._cuadros = 0
        # Cuadros en los que se detectó un rostro
        self._con_rostro = 0
        # Suma del brillo de los cuadros (se guarda la suma y no cada valor, para no llenar la memoria)
        self._suma_brillo = 0.0
        # Puntajes de parpadeo y EAR de los cuadros con rostro
        self._parpadeos = []
        self._ears = []
        # Cuadros con rostro en que el ojo estaba cerrado (para el PERCLOS, E2-10)
        self._cerrados = 0

    def agregar(self, analisis, brillo, segundos, cerrado=False):
        """Suma un cuadro al minuto en curso.

        Entrada: analisis (dict de vision.analizar_cuadro), brillo (float de vision.calcular_brillo)
        y segundos desde el inicio de la sesión (en --video, el tiempo del video).
        Salida: dict del minuto que se acaba de cerrar, o None si el minuto sigue en curso.
        """
        # Número del minuto al que pertenece este cuadro: 0 para 0–59 s, 1 para 60–119 s…
        numero = int(segundos // 60)
        # El primer cuadro de la sesión fija el minuto inicial
        if self._numero is None:
            self._numero = numero
        # Por defecto no se cierra ningún minuto
        terminado = None
        # Si el cuadro ya es de otro minuto, se cierra el anterior y se empieza uno nuevo
        if numero != self._numero:
            terminado = self._resumir()
            self._numero = numero
            self._reiniciar()
        # Cuenta el cuadro y suma su brillo
        self._cuadros += 1
        self._suma_brillo += brillo
        # Solo los cuadros con rostro aportan parpadeo y EAR
        if analisis.get("rostro"):
            self._con_rostro += 1
            # Guarda el parpadeo si MediaPipe lo entregó
            if analisis.get("parpadeo") is not None:
                self._parpadeos.append(analisis["parpadeo"])
            # Guarda el EAR si se pudo calcular
            if analisis.get("ear") is not None:
                self._ears.append(analisis["ear"])
            # Cuenta el cuadro como cerrado si el temporizador lo dijo (resultado["cerrado"])
            if cerrado:
                self._cerrados += 1
                
        # Devuelve el minuto cerrado (o None)
        return terminado

    def cerrar(self):
        """Entrega el último minuto, aunque esté incompleto, al salir del monitor. None si no hay datos."""
        # Si no llegó ningún cuadro desde el último cierre, no hay nada que entregar
        if self._cuadros == 0:
            return None
        # Resume el minuto en curso
        terminado = self._resumir()
        # Vacía los acumuladores para que llamar dos veces no repita el minuto
        self._reiniciar()
        return terminado

    def _resumir(self):
        """Arma el dict del minuto con los campos de resumen_minuto (docs/04, sección 5). Uso interno."""
        # Porcentaje de cuadros con rostro, con 1 decimal
        pct_rostro = round(100 * self._con_rostro / self._cuadros, 1)
        # Brillo promedio, con 1 decimal
        brillo_promedio = round(self._suma_brillo / self._cuadros, 1)
        # Calidad del minuto completo con la misma regla del aviso en pantalla (E2-09)
        calidad = evaluar_calidad(pct_rostro, brillo_promedio)
        # Hora en que empezó este minuto: inicio de la sesión + número de minutos
        inicio = self.inicio_sesion + timedelta(minutes=self._numero)
        # Dict con los nombres exactos que espera database.registrar_resumen_minuto (contrato)
        return {
            "numero": self._numero,
            "inicio": inicio.strftime("%Y-%m-%d %H:%M:%S"),
            "cuadros": self._cuadros,
            "pct_rostro": pct_rostro,
            "brillo_promedio": brillo_promedio,
            "parpadeo_promedio": _promedio(self._parpadeos, 3),
            "ear_promedio": _promedio(self._ears, 3),
            "confiable": 1 if calidad["confiable"] else 0,
            # PERCLOS: % de los cuadros con rostro con el ojo cerrado, 1 decimal; None sin rostro (E2-10)
            "perclos": round(100 * self._cerrados / self._con_rostro, 1) if self._con_rostro else None,
        }


class VentanaCalidad:
    """Calidad de la señal en los últimos segundos, para el aviso en pantalla (E2-09, issue #78)."""

    def __init__(self, segundos_ventana=None):
        # Duración de la ventana; por defecto la de config.py (docs/05, sección 1c)
        self.segundos_ventana = segundos_ventana or config.VENTANA_CALIDAD_S
        # Cuadros recientes como tuplas (segundos, hubo_rostro, brillo), del más viejo al más nuevo
        self._cuadros = deque()

    def agregar(self, analisis, brillo, segundos):
        """Suma un cuadro y devuelve la calidad de la ventana: dict con confiable y motivo."""
        # Guarda el cuadro nuevo al final
        self._cuadros.append((segundos, bool(analisis.get("rostro")), brillo))
        # Saca por el principio los cuadros más viejos que la ventana
        while self._cuadros and self._cuadros[0][0] <= segundos - self.segundos_ventana:
            self._cuadros.popleft()
        # Porcentaje de cuadros con rostro y brillo promedio dentro de la ventana
        total = len(self._cuadros)
        pct_rostro = 100 * sum(1 for _, rostro, _ in self._cuadros if rostro) / total
        brillo_promedio = sum(b for _, _, b in self._cuadros) / total
        # Aplica la misma regla que el resumen por minuto (evaluar_calidad)
        return evaluar_calidad(pct_rostro, brillo_promedio)


class VentanaFatiga:
    """Índice de fatiga en vivo: PERCLOS de los últimos segundos, con su nivel (D-22, detección preventiva).

    Solo se muestra en la ventana del monitor; no cambia las alertas N1 a N3 ni se guarda en la base.
    """

    def __init__(self, segundos_ventana=None, minimo_segundos=None):
        # Duración de la ventana y segundos mínimos con datos; por defecto los de config.py
        self.segundos_ventana = segundos_ventana or config.VENTANA_FATIGA_S
        self.minimo_segundos = minimo_segundos if minimo_segundos is not None else config.MINIMO_FATIGA_S
        # Cuadros recientes como tuplas (segundos, hubo_rostro, ojo_cerrado), del más viejo al más nuevo
        self._cuadros = deque()
        # Segundos del primer cuadro, para saber cuánto tiempo se lleva midiendo
        self._inicio = None

    def agregar(self, analisis, cerrado, segundos):
        """Suma un cuadro y devuelve dict con perclos (% o None), nivel y segundos medidos.

        nivel: "midiendo" (pocos datos), "sin_rostro", "normal", "atencion" o "fatiga".
        """
        # Marca el inicio con el primer cuadro
        if self._inicio is None:
            self._inicio = segundos
        # Guarda el cuadro nuevo; solo cuenta como cerrado si hubo rostro
        rostro = bool(analisis.get("rostro"))
        self._cuadros.append((segundos, rostro, rostro and bool(cerrado)))
        # Saca los cuadros más viejos que la ventana
        while self._cuadros and self._cuadros[0][0] <= segundos - self.segundos_ventana:
            self._cuadros.popleft()
        # Segundos medidos (como máximo, la ventana completa)
        medidos = min(segundos - self._inicio, self.segundos_ventana)
        # Cuadros con rostro y, de esos, con el ojo cerrado
        con_rostro = sum(1 for _, r, _ in self._cuadros if r)
        cerrados = sum(1 for _, _, c in self._cuadros if c)
        # Todavía no hay datos suficientes
        if medidos < self.minimo_segundos:
            return {"perclos": None, "nivel": "midiendo", "segundos": medidos}
        # Sin rostro en la ventana no hay ojos que medir
        if con_rostro == 0:
            return {"perclos": None, "nivel": "sin_rostro", "segundos": medidos}
        # PERCLOS con 1 decimal y su nivel en el semáforo
        perclos = round(100 * cerrados / con_rostro, 1)
        if perclos >= config.FATIGA_ALTA:
            nivel = "fatiga"
        elif perclos >= config.FATIGA_ATENCION:
            nivel = "atencion"
        else:
            nivel = "normal"
        return {"perclos": perclos, "nivel": nivel, "segundos": medidos}
