"""Programa 1: monitor en tiempo real (ventana de OpenCV).

Responsable: Liseth Roa (frente A).
Ejecución: python src/monitor.py
Flujo: docs/03_casos_de_uso.md, actividad 1.

Avance del issue #12 (día 2): ventana con EAR, estado del ojo y FPS.
Pendiente (día 4): sesión y eventos en la base de datos, alarma N1 y N2/N3 (#13).
"""

# time: reloj monotónico para el temporizador y los FPS
import time

# OpenCV: cámara, ventana y dibujo
import cv2
# NumPy: convierte los puntos de los ojos a enteros para dibujarlos
import numpy as np

# Umbrales, índice de cámara y rutas del proyecto
import config
# Detección del rostro y cálculo del EAR
import vision
# Duración de los cierres oculares
from timer import TemporizadorCierre

# Título de la ventana (sin tildes: putText de OpenCV no las dibuja)
NOMBRE_VENTANA = "SOMNUS AI - Monitor"

# Colores en formato BGR (azul, verde, rojo), como los usa OpenCV
VERDE = (0, 200, 0)
NARANJA = (0, 165, 255)
ROJO = (0, 0, 255)
GRIS = (170, 170, 170)
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)


class ContadorFPS:
    """Mide los cuadros por segundo; recibe el tiempo como parámetro para probarse sin cámara."""

    def __init__(self, intervalo=0.5):
        # Cada cuánto (segundos) se recalcula el valor que se muestra en pantalla
        self.intervalo = intervalo
        # Último valor calculado (0.0 hasta completar el primer intervalo)
        self.fps = 0.0
        # Inicio del intervalo actual y cuadros contados en él
        self._inicio_intervalo = None
        self._cuadros_intervalo = 0
        # Datos de toda la sesión, para el FPS promedio (PA-08)
        self._primer_cuadro = None
        self._ultimo_cuadro = None
        self._cuadros_totales = 0

    def actualizar(self, ahora):
        """Registra un cuadro y devuelve los FPS del último intervalo."""
        # El primer cuadro solo marca el punto de partida
        if self._inicio_intervalo is None:
            self._inicio_intervalo = ahora
            self._primer_cuadro = ahora
            self._ultimo_cuadro = ahora
            return self.fps

        # Cuenta el cuadro en el intervalo y en la sesión
        self._cuadros_intervalo += 1
        self._cuadros_totales += 1
        self._ultimo_cuadro = ahora

        # Al completar el intervalo, recalcula y empieza uno nuevo
        transcurrido = ahora - self._inicio_intervalo
        if transcurrido >= self.intervalo:
            self.fps = self._cuadros_intervalo / transcurrido
            self._inicio_intervalo = ahora
            self._cuadros_intervalo = 0
        return self.fps

    def promedio(self):
        """FPS promedio de toda la sesión (0.0 si no hubo tiempo suficiente)."""
        # Sin al menos dos cuadros no se puede medir
        if self._primer_cuadro is None or self._ultimo_cuadro == self._primer_cuadro:
            return 0.0
        return self._cuadros_totales / (self._ultimo_cuadro - self._primer_cuadro)


def describir_estado(analisis, resultado, umbral_segundos):
    """Traduce el análisis del cuadro a un texto y un color para la ventana.

    Entrada: analisis (salida de vision.analizar_cuadro), resultado (salida de
    TemporizadorCierre.actualizar) y umbral_segundos (float).
    Salida: tupla (texto, color BGR). Textos sin tildes para putText.
    """
    # Sin rostro: el temporizador ya se reinició (RN-09)
    if not analisis["rostro"]:
        return "Rostro no detectado", GRIS

    # Ojos cerrados: diferencia un cierre corto de un evento ya registrado (RN-02)
    if resultado["cerrado"]:
        duracion = resultado["duracion"]
        if duracion >= umbral_segundos:
            return f"EVENTO: ojos cerrados {duracion:.1f} s", ROJO
        return f"Ojos cerrados {duracion:.1f} s", NARANJA

    # Ojos abiertos
    return "Ojos abiertos", VERDE


def _escribir(cuadro, texto, posicion, color, escala=0.7, grosor=2):
    """Escribe texto sobre una franja oscura semitransparente para que se lea sobre cualquier fondo.

    El texto se dibuja una sola vez: en OpenCV 5 un texto más grueso también es más ancho,
    así que un "borde" hecho con una segunda copia más gruesa queda desalineado.
    """
    # Tamaño del texto para saber cuánto ocupa la franja
    (ancho_texto, alto_texto), linea_base = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, escala, grosor)
    x, y = posicion
    # Esquinas de la franja con un margen de 6 px, recortadas a los bordes del cuadro
    alto_cuadro, ancho_cuadro = cuadro.shape[:2]
    x1, y1 = max(x - 6, 0), max(y - alto_texto - 6, 0)
    x2, y2 = min(x + ancho_texto + 6, ancho_cuadro), min(y + linea_base + 4, alto_cuadro)
    # Oscurece esa zona al 45 % de su brillo (franja negra semitransparente)
    if x2 > x1 and y2 > y1:
        zona = cuadro[y1:y2, x1:x2]
        cuadro[y1:y2, x1:x2] = cv2.addWeighted(zona, 0.45, np.zeros_like(zona), 0.55, 0)
    # Escribe el texto encima, una sola vez
    cv2.putText(cuadro, texto, posicion, cv2.FONT_HERSHEY_SIMPLEX, escala, color, grosor, cv2.LINE_AA)


def dibujar(cuadro, analisis, texto_estado, color_estado, fps):
    """Dibuja los ojos, el EAR, el estado, los FPS y la ayuda sobre el cuadro (modifica el cuadro)."""
    # Tamaño del cuadro para ubicar los textos
    alto, ancho = cuadro.shape[:2]

    # Contorno de cada ojo con el color del estado
    for ojo in analisis["puntos_ojos"]:
        puntos = np.asarray(ojo, dtype=np.int32).reshape(-1, 1, 2)
        cv2.polylines(cuadro, [puntos], isClosed=True, color=color_estado, thickness=1, lineType=cv2.LINE_AA)

    # EAR con 3 decimales, o guiones si no hay rostro
    texto_ear = f"EAR: {analisis['ear']:.3f}" if analisis["ear"] is not None else "EAR: --"
    _escribir(cuadro, texto_ear, (15, 35), BLANCO)

    # Estado del ojo debajo del EAR
    _escribir(cuadro, texto_estado, (15, 70), color_estado)

    # FPS en la esquina superior derecha
    texto_fps = f"FPS: {fps:.1f}"
    (ancho_texto, _), _ = cv2.getTextSize(texto_fps, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    _escribir(cuadro, texto_fps, (ancho - ancho_texto - 15, 35), BLANCO)

    # Umbrales en uso y ayuda en la parte de abajo (útil para calibrar, #15)
    ayuda = f"Umbral EAR {config.UMBRAL_EAR:.2f} | {config.UMBRAL_SEGUNDOS:.1f} s | q para salir"
    _escribir(cuadro, ayuda, (15, alto - 15), BLANCO, escala=0.5, grosor=1)

    # Marco rojo mientras hay un evento en curso
    if color_estado == ROJO:
        cv2.rectangle(cuadro, (0, 0), (ancho - 1, alto - 1), ROJO, 8)


def main():
    """Abre la cámara, analiza cada cuadro y muestra EAR, estado y FPS hasta que se presione q.

    Pasos pendientes (día 4, #12 y #13):
    1. Crear la sesión en la base de datos al iniciar.
    2. Ante un evento nuevo: alarma N1, registrar_evento y evaluar N2/N3 con alerts.
    3. Al terminar un evento: cerrar_evento con su duración y EAR mínimo.
    4. Al salir: cerrar_sesion.
    """
    # Abre la cámara configurada en config.py
    camara = cv2.VideoCapture(config.INDICE_CAMARA)
    if not camara.isOpened():
        print(f"No se pudo abrir la cámara {config.INDICE_CAMARA}. "
              "Revisa que no la esté usando otro programa (Teams, navegador).")
        return

    # Temporizador con los umbrales del proyecto y contador de FPS
    temporizador = TemporizadorCierre(config.UMBRAL_EAR, config.UMBRAL_SEGUNDOS)
    contador = ContadorFPS()

    print("Monitor iniciado. Presiona q en la ventana para salir.")
    try:
        while True:
            # Lee un cuadro; si falla, la cámara se desconectó
            leido, cuadro = camara.read()
            if not leido:
                print("La cámara dejó de enviar cuadros.")
                break

            # Efecto espejo: más natural para quien se mira (el EAR promedio no cambia)
            cuadro = cv2.flip(cuadro, 1)
            # Momento del cuadro, el mismo para el temporizador y los FPS
            ahora = time.monotonic()

            # Rostro, EAR y puntos de los ojos
            analisis = vision.analizar_cuadro(cuadro)
            # Duración del cierre y avisos de evento
            resultado = temporizador.actualizar(analisis["ear"], ahora)

            # Por ahora solo se informa en la consola (día 4: alarma N1 y base de datos)
            if resultado["evento_nuevo"]:
                print(f"Evento nuevo: ojos cerrados {resultado['duracion']:.2f} s")
            if resultado["evento_terminado"] is not None:
                fin = resultado["evento_terminado"]
                print(f"Evento terminado: {fin['duracion']:.2f} s, EAR mínimo {fin['ear_minimo']:.3f}")

            # FPS, estado y dibujo
            fps = contador.actualizar(ahora)
            texto, color = describir_estado(analisis, resultado, config.UMBRAL_SEGUNDOS)
            dibujar(cuadro, analisis, texto, color, fps)
            cv2.imshow(NOMBRE_VENTANA, cuadro)

            # Sale con q (o Q) o al cerrar la ventana con la X
            tecla = cv2.waitKey(1) & 0xFF
            if tecla in (ord("q"), ord("Q")):
                break
            if cv2.getWindowProperty(NOMBRE_VENTANA, cv2.WND_PROP_VISIBLE) < 1:
                break
    finally:
        # Libera la cámara y cierra la ventana aunque ocurra un error
        camara.release()
        cv2.destroyAllWindows()
        # FPS promedio de la sesión, para comparar con PA-08
        print(f"Monitor cerrado. FPS promedio de la sesión: {contador.promedio():.1f}")


# Solo se ejecuta cuando el archivo se corre directamente
if __name__ == "__main__":
    main()
