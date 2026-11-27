"""Programa 1: monitor en tiempo real (ventana de OpenCV).

Responsable: Liseth Roa (frente A).
Ejecución: python src/monitor.py  (o python src/monitor.py --video ruta.mp4)
Flujo: docs/03_casos_de_uso.md, actividad 1.

Issue #12: ventana con EAR, estado del ojo y FPS; sesión y eventos en la base de datos;
alarma N1 y escalamiento N2/N3 con alerts.py (#13). RF-03: también lee un archivo de video.
"""

# argparse: opción --video para leer un archivo en lugar de la cámara (RF-03)
import argparse
# threading: el pitido de respaldo suena sin congelar el video
import threading
# time: reloj monotónico para el temporizador y los FPS
import time
# datetime: hora real de los eventos para la base de datos
from datetime import datetime, timedelta

# OpenCV: cámara, ventana y dibujo
import cv2
# Path: ruta del archivo de video
from pathlib import Path
# NumPy: convierte los puntos de los ojos a enteros para dibujarlos
import numpy as np

# Reglas N2/N3 y textos de la llamada y el correo simulados (frente B)
import alerts
# Umbrales, índice de cámara y rutas del proyecto
import config
# Sesiones, eventos y notificaciones en SQLite (frente B)
import database
# Resumen por minuto de la señal (E2-08)
from metricas import AcumuladorMinuto, VentanaCalidad, VentanaFatiga
# Detección del rostro y cálculo del EAR
import vision
# Ubicación simulada y punto seguro de la N2 (E3-09, #79)
import ubicacion
# Duración de los cierres oculares
from timer import TemporizadorCierre

# Título de la ventana (sin tildes: putText de OpenCV no las dibuja)
NOMBRE_VENTANA = "SOMNUS AI - Monitor"

# Colores en formato BGR (azul, verde, rojo), como los usa OpenCV
VERDE = (0, 200, 0)
NARANJA = (0, 165, 255)
ROJO = (0, 0, 255)
GRIS = (170, 170, 170)
AMARILLO = (0, 220, 255)
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
# Colores del semáforo de fatiga, los mismos del panel oscuro (#3DDC97, #F5C451, #FF7A93) en BGR
FATIGA_COLORES = {"normal": (151, 220, 61), "atencion": (81, 196, 245), "fatiga": (147, 122, 255)}
# Textos del semáforo (sin tildes: putText de OpenCV no las dibuja)
FATIGA_TEXTOS = {
    "midiendo": "Midiendo fatiga...",
    "sin_rostro": "Fatiga: sin rostro",
    "normal": "Normal",
    "atencion": "Atencion: planee una pausa",
    "fatiga": "Signos de fatiga: considere detenerse",
}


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


def dibujar_fatiga(cuadro, fatiga):
    """Dibuja el índice de fatiga en vivo (D-22) en una tarjeta oscura arriba a la derecha.

    fatiga: salida de VentanaFatiga.agregar. Muestra el PERCLOS de los últimos segundos, una barra
    de 0 a 25 % con la marca del valor y el nivel del semáforo.
    """
    # Medidas de la tarjeta, debajo de los FPS
    alto, ancho = cuadro.shape[:2]
    x1, y1, x2, y2 = ancho - 300, 50, ancho - 12, 140
    if x1 < 0:
        return
    # Fondo oscuro semitransparente (como el panel)
    zona = cuadro[y1:y2, x1:x2]
    cuadro[y1:y2, x1:x2] = cv2.addWeighted(zona, 0.25, np.full_like(zona, (28, 16, 10)), 0.75, 0)
    # Color según el nivel (gris si no hay valor)
    color = FATIGA_COLORES.get(fatiga["nivel"], GRIS)
    # Raya de color arriba de la tarjeta
    cv2.rectangle(cuadro, (x1, y1), (x2, y1 + 3), color, -1)
    # Título y valor
    cv2.putText(cuadro, f"FATIGA {config.VENTANA_FATIGA_S} s", (x1 + 12, y1 + 24), cv2.FONT_HERSHEY_SIMPLEX, 0.5, GRIS, 1, cv2.LINE_AA)
    valor = "--" if fatiga["perclos"] is None else f"{fatiga['perclos']:.1f} %"
    cv2.putText(cuadro, valor, (x2 - 120, y1 + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.75, BLANCO, 2, cv2.LINE_AA)
    # Barra del semáforo: verde, ámbar y rojo, en una escala de 0 a 25 %
    bx1, bx2, by = x1 + 12, x2 - 12, y1 + 44
    escala = (bx2 - bx1) / 25
    for desde, hasta, nivel in ((0, config.FATIGA_ATENCION, "normal"), (config.FATIGA_ATENCION, config.FATIGA_ALTA, "atencion"),
                                (config.FATIGA_ALTA, 25, "fatiga")):
        tono = tuple(int(c * 0.55) for c in FATIGA_COLORES[nivel])
        cv2.rectangle(cuadro, (int(bx1 + desde * escala), by), (int(bx1 + hasta * escala), by + 8), tono, -1)
    # Marca blanca en el valor actual
    if fatiga["perclos"] is not None:
        mx = int(bx1 + min(fatiga["perclos"], 25) * escala)
        cv2.rectangle(cuadro, (mx - 2, by - 5), (mx + 2, by + 13), BLANCO, -1)
    # Nivel en palabras
    cv2.putText(cuadro, FATIGA_TEXTOS.get(fatiga["nivel"], ""), (x1 + 12, y2 - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA)


def dibujar(cuadro, analisis, texto_estado, color_estado, fps, aviso=None, calidad=None, fatiga=None):
    """Dibuja los ojos, el EAR, el estado, los FPS, el último aviso, la fatiga y la ayuda (modifica el cuadro)."""
    # Tamaño del cuadro para ubicar los textos
    alto, ancho = cuadro.shape[:2]

    # Contorno de cada ojo con el color del estado
    for ojo in analisis["puntos_ojos"]:
        puntos = np.asarray(ojo, dtype=np.int32).reshape(-1, 1, 2)
        cv2.polylines(cuadro, [puntos], isClosed=True, color=color_estado, thickness=1, lineType=cv2.LINE_AA)

    # EAR con 3 decimales y, si existe, el parpadeo con 2; guiones si no hay rostro
    texto_ear = f"EAR: {analisis['ear']:.3f}" if analisis["ear"] is not None else "EAR: --"
    if analisis.get("parpadeo") is not None:
        texto_ear += f" | Parpadeo: {analisis['parpadeo']:.2f}"
    _escribir(cuadro, texto_ear, (15, 35), BLANCO)

    # Estado del ojo debajo del EAR
    _escribir(cuadro, texto_estado, (15, 70), color_estado)

    # Último aviso de alerta (N1, N2 o N3), debajo del estado
    if aviso:
        _escribir(cuadro, aviso, (15, 105), NARANJA, escala=0.6)

    # Aviso de calidad (E2-09): solo cuando la señal no es confiable; la detección sigue funcionando
    if calidad is not None and not calidad["confiable"]:
        _escribir(cuadro, TEXTOS_CALIDAD[calidad["motivo"]], (15, alto - 45), AMARILLO, escala=0.6)

    # FPS en la esquina superior derecha
    texto_fps = f"FPS: {fps:.1f}"
    (ancho_texto, _), _ = cv2.getTextSize(texto_fps, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    _escribir(cuadro, texto_fps, (ancho - ancho_texto - 15, 35), BLANCO)

    # Índice de fatiga en vivo, debajo de los FPS (D-22)
    if fatiga is not None:
        dibujar_fatiga(cuadro, fatiga)

    # Señal y umbral en uso, y ayuda en la parte de abajo (útil para calibrar, #15)
    if config.SENAL_CIERRE == "parpadeo":
        regla = f"Cerrado si parpadeo > {config.UMBRAL_PARPADEO:.2f}"
    else:
        regla = f"Cerrado si EAR < {config.UMBRAL_EAR:.2f}"
    ayuda = f"{regla} | {config.UMBRAL_SEGUNDOS:.1f} s | q para salir"
    _escribir(cuadro, ayuda, (15, alto - 15), BLANCO, escala=0.5, grosor=1)

    # Marco rojo mientras hay un evento en curso
    if color_estado == ROJO:
        cv2.rectangle(cuadro, (0, 0), (ancho - 1, alto - 1), ROJO, 8)

# Textos del aviso de calidad (sin tildes: putText de OpenCV no las dibuja), docs/05 sección 1c
TEXTOS_CALIDAD = {
    "poco_rostro": "Condiciones no confiables: rostro poco visible",
    "poca_luz": "Condiciones no confiables: poca luz",
}

# Texto de la notificación N1, el mismo que usa datos_demo.py
TEXTO_N1 = "Alarma sonora en el monitor"

# Segundos que el último aviso de alerta queda en pantalla
SEGUNDOS_AVISO = 6


def sonar_alarma():
    """Alarma N1 sin congelar el video: assets/alarma.wav si existe; si no, un pitido de respaldo."""
    try:
        # winsound solo existe en Windows
        import winsound
    except ImportError:
        # En otros sistemas, el carácter de campana de la consola
        print("\a", end="", flush=True)
        return
    if config.RUTA_ALARMA.exists():
        # SND_ASYNC: suena en segundo plano mientras el monitor sigue leyendo cuadros
        winsound.PlaySound(str(config.RUTA_ALARMA), winsound.SND_FILENAME | winsound.SND_ASYNC)
    else:
        # Respaldo: Beep bloquea, así que suena en un hilo aparte
        threading.Thread(target=winsound.Beep, args=(1500, 800), daemon=True).start()


class RegistroSesion:
    """Guarda la sesión, los eventos y las notificaciones del monitor (flujo de docs/03, actividades 1 y 2).

    Recibe la ruta de la base de datos y la función de la alarma para poder probarse sin cámara.
    """

    def __init__(self, ruta_bd, sonar=sonar_alarma, fuente="camara"):
        # Ruta de la base de datos y función que hace sonar la alarma N1
        self.ruta_bd = ruta_bd
        self.sonar = sonar
        # Crea las tablas si no existen y abre una sesión con los alias, los umbrales de config.py
        # y la fuente: "camara" o la ruta del video (RF-01, RF-03; docs/04, sección 5)
        database.crear_tablas(ruta_bd)
        self.sesion_id = database.crear_sesion(
            ruta_bd, config.ALIAS_CONDUCTOR, config.ALIAS_VEHICULO,
            config.UMBRAL_EAR, config.UMBRAL_SEGUNDOS, fuente,
            senal_cierre=config.SENAL_CIERRE, umbral_parpadeo=config.UMBRAL_PARPADEO,
        )
        # Resumen por minuto (E2-08): los minutos se cuentan desde este momento
        self.acumulador = AcumuladorMinuto(datetime.now())
        # Evento en curso: id, hora de inicio y si su N3 espera el cierre del evento
        self.evento_id = None
        self.inicio_evento = None
        self.n3_pendiente = False

    def evento_nuevo(self, inicio):
        """Registra el evento, hace sonar N1 y evalúa N2/N3. Devuelve "N2", "N3" o None.

        Entrada: inicio (datetime), la hora real en que se cerraron los ojos.
        """
        # La base de datos guarda la hora con segundos enteros (docs/04, sección 5)
        self.inicio_evento = inicio.replace(microsecond=0)
        self.evento_id = database.registrar_evento(
            self.ruta_bd, self.sesion_id, f"{self.inicio_evento:%Y-%m-%d %H:%M:%S}"
        )
        # N1: alarma sonora, una sola vez por evento (RF-08, RN-04)
        self.sonar()
        database.registrar_notificacion(self.ruta_bd, self.evento_id, "N1", "alarma", TEXTO_N1, "emitida")

        # N2/N3: eventos de la sesión (incluido el nuevo) y N2/N3 ya emitidas (RF-10, RF-11)
        eventos, notificaciones = database.obtener_historial_alertas(self.ruta_bd, self.sesion_id)
        nivel = alerts.evaluar_nivel(eventos, notificaciones, self.inicio_evento)
        if nivel == "N2":
            # La llamada simulada se registra de inmediato, con el punto seguro más cercano (E3-09, #79)
            posicion = ubicacion.obtener_ubicacion()
            punto = ubicacion.punto_seguro_cercano(posicion["latitud"], posicion["longitud"])
            database.registrar_notificacion(
                self.ruta_bd, self.evento_id, "N2", "llamada_simulada", alerts.contenido_llamada(punto), "emitida",
                ubicacion=posicion, punto_seguro=punto,
            )
        elif nivel == "N3":
            # El correo lleva la duración y el EAR mínimo finales: se registra al cerrar el evento
            self.n3_pendiente = True
        return nivel

    def evento_terminado(self, duracion, ear_minimo):
        """Cierra el evento en curso y, si tenía N3 pendiente, registra el correo simulado."""
        # Si no hay evento abierto, no hay nada que cerrar
        if self.evento_id is None:
            return
        database.cerrar_evento(self.ruta_bd, self.evento_id, duracion, ear_minimo)
        if self.n3_pendiente:
            # Correo simulado al supervisor con la plantilla de docs/05; nunca se envía (D-4)
            correo = alerts.contenido_correo(self.inicio_evento, ear_minimo, duracion)
            database.registrar_notificacion(
                self.ruta_bd, self.evento_id, "N3", "correo_simulado", correo, "pendiente_verificacion"
            )
        # Queda listo para el siguiente evento
        self.evento_id = None
        self.inicio_evento = None
        self.n3_pendiente = False

    def agregar_cuadro(self, analisis, brillo, segundos, cerrado=False):
        """Suma el cuadro al resumen por minuto y guarda el minuto que se cierre (E2-08).

        Entrada: analisis (dict de vision.analizar_cuadro), brillo (float) y segundos desde el inicio de la sesión.
        Salida: dict del minuto guardado, o None si el minuto sigue en curso.
        """
        # El acumulador devuelve un minuto solo cuando llega el primer cuadro del minuto siguiente
        minuto = self.acumulador.agregar(analisis, brillo, segundos, cerrado)
        # Si se cerró un minuto, se guarda en la base de datos (#77)
        if minuto is not None:
            database.registrar_resumen_minuto(self.ruta_bd, self.sesion_id, minuto)
            # Muestra el PERCLOS del minuto en la consola (la base aún no lo guarda: issue #85)
            print(f"Minuto {minuto['numero']}: PERCLOS {minuto['perclos']} %")
        return minuto

    def cerrar(self):
        """Guarda el último minuto, aunque esté incompleto, y la hora de fin de la sesión (RF-01, CU-07, E2-08)."""
        # El último minuto no se cierra solo: se entrega al salir
        minuto = self.acumulador.cerrar()
        if minuto is not None:
            database.registrar_resumen_minuto(self.ruta_bd, self.sesion_id, minuto)
        database.cerrar_sesion(self.ruta_bd, self.sesion_id)


def milisegundos_de_espera(segundos_video, segundos_reales):
    """Cuánto esperar para que un video se reproduzca a su velocidad real (RF-03).

    Entrada: segundos_video (posición del cuadro en el video) y segundos_reales
    (tiempo transcurrido desde que empezó la reproducción).
    Salida: milisegundos para cv2.waitKey; al menos 1, que es lo mínimo que acepta.
    """
    # Si el procesamiento va adelantado respecto al video, espera la diferencia
    return max(1, int((segundos_video - segundos_reales) * 1000))


def _abrir_fuente(ruta_video):
    """Abre la cámara o el video y lee el primer cuadro. Devuelve (captura, cuadro) o None si falla."""
    if ruta_video is None:
        # Cámara configurada en config.py
        captura = cv2.VideoCapture(config.INDICE_CAMARA)
        if not captura.isOpened():
            print(f"No se encontró la cámara {config.INDICE_CAMARA}. Revisa que esté conectada "
                  "y que INDICE_CAMARA en config.py sea el correcto (0 es la cámara principal).")
            return None
        # En Windows una cámara ocupada se "abre" pero no entrega imagen (PA-03)
        leido, cuadro = captura.read()
        if not leido:
            captura.release()
            print(f"La cámara {config.INDICE_CAMARA} no entrega imagen: puede estar ocupada por otro "
                  "programa (Cámara de Windows, Teams, navegador). Ciérralo y vuelve a intentarlo.")
            return None
        return captura, cuadro

    # Archivo de video (RF-03)
    if not ruta_video.exists():
        print(f"No se encontró el video: {ruta_video}")
        return None
    captura = cv2.VideoCapture(str(ruta_video))
    leido, cuadro = captura.read() if captura.isOpened() else (False, None)
    if not leido:
        captura.release()
        print(f"No se pudo leer el video: {ruta_video}. Prueba con un archivo .mp4.")
        return None
    return captura, cuadro


def main():
    """Abre la cámara o un video, analiza cada cuadro, emite la alarma N1 y guarda los eventos.

    Uso: python src/monitor.py                      (cámara)
         python src/monitor.py --video ruta.mp4     (archivo de video, RF-03)
    """
    parser = argparse.ArgumentParser(description="Monitor de SOMNUS AI.")
    parser.add_argument("--video", type=Path, help="Archivo de video para usar en lugar de la cámara (RF-03)")
    args = parser.parse_args()
    es_video = args.video is not None

    # Abre la fuente; si falla, sale antes de crear la sesión (PA-03)
    abierta = _abrir_fuente(args.video)
    if abierta is None:
        return
    captura, cuadro = abierta
    # Carga el modelo con el primer cuadro, para que la espera no cuente en los FPS (PA-08)
    vision.analizar_cuadro(cuadro)

    # En un video, el tiempo sale del número de cuadro: así las duraciones son las del video
    # aunque el PC lo procese más rápido o más lento (RNF-02)
    fps_video = captura.get(cv2.CAP_PROP_FPS) if es_video else 0
    if es_video and not fps_video > 0:
        fps_video = 30.0
    numero_cuadro = 0

    # Sesión en la base de datos (la fuente queda guardada), temporizador y contador de FPS
    registro = RegistroSesion(config.RUTA_BD, fuente=str(args.video) if es_video else "camara")
    temporizador = TemporizadorCierre(
        config.UMBRAL_EAR, config.UMBRAL_SEGUNDOS,
        senal=config.SENAL_CIERRE, umbral_parpadeo=config.UMBRAL_PARPADEO,
    )
    contador = ContadorFPS()
    # Calidad de la señal en los últimos segundos, para el aviso en pantalla (E2-09)
    ventana_calidad = VentanaCalidad()
    # Índice de fatiga en vivo: PERCLOS de los últimos 60 s (D-22, solo en pantalla)
    ventana_fatiga = VentanaFatiga()
    # Último aviso de alerta y hasta cuándo se muestra
    aviso, aviso_hasta = None, 0.0
    # Momento real en que empieza la reproducción y último tiempo usado por el temporizador
    inicio_real = time.monotonic()
    ahora = 0.0

    if not config.RUTA_ALARMA.exists():
        print(f"Aviso: no se encontró {config.RUTA_ALARMA}; la alarma N1 usará un pitido de respaldo.")
    origen = f"video {args.video.name}" if es_video else "cámara"
    print(f"Monitor iniciado con {origen} (sesión {registro.sesion_id}, señal de cierre: "
          f"{config.SENAL_CIERRE}). Presiona q en la ventana para salir.")
    try:
        while True:
            # Lee un cuadro; en un video, que no llegue significa que terminó
            leido, cuadro = captura.read()
            if not leido:
                print("Fin del video." if es_video else "La cámara dejó de enviar cuadros.")
                break
            numero_cuadro += 1

            if es_video:
                # Tiempo del video, no del reloj (RNF-02)
                ahora = numero_cuadro / fps_video
            else:
                # Efecto espejo: más natural para quien se mira (no cambia el EAR ni el parpadeo)
                cuadro = cv2.flip(cuadro, 1)
                ahora = time.monotonic()

            # Rostro, EAR, parpadeo y puntos de los ojos
            analisis = vision.analizar_cuadro(cuadro)
            # Resumen por minuto (E2-08): segundos desde el inicio (en video, el tiempo del video)
            segundos = ahora if es_video else ahora - inicio_real
            brillo = vision.calcular_brillo(cuadro)
            # Calidad de los últimos segundos para el aviso en pantalla (E2-09)
            calidad = ventana_calidad.agregar(analisis, brillo, segundos)
            # Duración del cierre y avisos de evento
            resultado = temporizador.actualizar(analisis["ear"], ahora, analisis["parpadeo"])
            # Resumen por minuto (E2-08) con el ojo cerrado según el temporizador, para el PERCLOS (E2-10)
            registro.agregar_cuadro(analisis, brillo, segundos, resultado["cerrado"])
            # Índice de fatiga de los últimos segundos, para la tarjeta de la ventana (D-22)
            fatiga = ventana_fatiga.agregar(analisis, resultado["cerrado"], segundos)

            # Evento nuevo: hora real de inicio = ahora menos lo que llevan cerrados los ojos
            if resultado["evento_nuevo"]:
                inicio = datetime.now() - timedelta(seconds=resultado["duracion"])
                nivel = registro.evento_nuevo(inicio)
                aviso = {"N2": "N2: llamada simulada registrada",
                         "N3": "N3: correo simulado al supervisor"}.get(nivel, "N1: alarma sonora")
                aviso_hasta = ahora + SEGUNDOS_AVISO
                print(f"Evento nuevo a las {inicio:%H:%M:%S}: N1" + (f" y {nivel}" if nivel else ""))

            # Evento terminado: guarda su duración y su EAR mínimo
            if resultado["evento_terminado"] is not None:
                fin = resultado["evento_terminado"]
                registro.evento_terminado(fin["duracion"], fin["ear_minimo"])
                print(f"Evento terminado: {fin['duracion']:.2f} s, EAR mínimo {fin['ear_minimo']:.3f}")

            # FPS de procesamiento (siempre con el reloj real), estado y dibujo
            fps = contador.actualizar(time.monotonic())
            texto, color = describir_estado(analisis, resultado, config.UMBRAL_SEGUNDOS)
            dibujar(cuadro, analisis, texto, color, fps, aviso if ahora < aviso_hasta else None, calidad, fatiga)
            cv2.imshow(NOMBRE_VENTANA, cuadro)

            # En un video, espera lo necesario para reproducirlo a su velocidad real
            espera = milisegundos_de_espera(ahora, time.monotonic() - inicio_real) if es_video else 1
            # Sale con q (o Q) o al cerrar la ventana con la X
            tecla = cv2.waitKey(espera) & 0xFF
            if tecla in (ord("q"), ord("Q")):
                break
            if cv2.getWindowProperty(NOMBRE_VENTANA, cv2.WND_PROP_VISIBLE) < 1:
                break
    finally:
        # Si termina con los ojos cerrados, cierra el evento en curso con la duración hasta ese momento
        momento_final = ahora if es_video else time.monotonic()
        fin = temporizador.actualizar(None, momento_final)["evento_terminado"]
        if fin is not None:
            registro.evento_terminado(fin["duracion"], fin["ear_minimo"])
            print(f"Evento terminado al salir: {fin['duracion']:.2f} s, EAR mínimo {fin['ear_minimo']:.3f}")
        # Hora de fin de la sesión, cámara o video y ventana
        registro.cerrar()
        captura.release()
        cv2.destroyAllWindows()
        # FPS promedio de la sesión, para comparar con PA-08
        print(f"Monitor cerrado. Sesión {registro.sesion_id} guardada. "
              f"FPS promedio: {contador.promedio():.1f}")


# Solo se ejecuta cuando el archivo se corre directamente
if __name__ == "__main__":
    main()
