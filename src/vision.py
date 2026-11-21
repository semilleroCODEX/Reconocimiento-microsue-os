"""Visión por computador: puntos de los ojos, EAR y puntaje de parpadeo.

Responsable: Liseth Roa (frente A).
Contrato: docs/04_arquitectura_y_datos.md, sección 2.
Reutiliza: eye_aspect_ratio de referencia/app_v0_prototipo.py.
Motor: MediaPipe FaceLandmarker (D-2, prueba de humo del issue #1).
Parpadeo: blendshapes eyeBlinkLeft y eyeBlinkRight de MediaPipe (issue #15).
"""

# time: marcas de tiempo que MediaPipe necesita en modo video
import time

# OpenCV: conversión de colores de la imagen
import cv2
# MediaPipe: detector de los 478 puntos del rostro
import mediapipe as mp
# NumPy: cálculo de distancias entre puntos
import numpy as np

# Rutas del proyecto (ubicación del modelo facial)
import config

# Índices de MediaPipe para los 6 puntos de cada ojo, en el orden p1 a p6 (docs/05)
OJO_DERECHO = [33, 160, 158, 133, 153, 144]
OJO_IZQUIERDO = [362, 385, 387, 263, 373, 380]

# Estado interno: el detector se crea una sola vez y se reutiliza en cada cuadro
_estado = {"detector": None, "inicio": None, "ultima_ms": -1}


def calcular_ear(puntos_ojo):
    """Calcula el Eye Aspect Ratio de un ojo.

    Entrada: 6 puntos (x, y) en el orden p1 a p6 (docs/05, sección 1).
    Salida: float. Devuelve 0.0 si la distancia horizontal es 0.
    Pruebas: PT-01, PT-02.
    """
    # Convierte los puntos en un arreglo de NumPy (acepta listas o tuplas)
    p = np.asarray(puntos_ojo, dtype=float)

    # Verifica que lleguen exactamente 6 puntos con coordenadas (x, y)
    if p.shape != (6, 2):
        raise ValueError("calcular_ear necesita exactamente 6 puntos (x, y)")

    # Distancias verticales: párpado de arriba contra párpado de abajo
    a = np.linalg.norm(p[1] - p[5])
    b = np.linalg.norm(p[2] - p[4])

    # Distancia horizontal: de una esquina del ojo a la otra
    c = np.linalg.norm(p[0] - p[3])

    # Si la distancia horizontal es 0, no se puede dividir: devuelve 0.0
    if c == 0:
        return 0.0

    # Fórmula del EAR (Soukupová y Čech, 2016)
    return float((a + b) / (2.0 * c))


def calcular_parpadeo(categorias):
    """Promedio del puntaje de parpadeo de ambos ojos (0 = abierto, 1 = cerrado).

    Entrada: lista de blendshapes de MediaPipe (objetos con category_name y score).
    Salida: float, o None si no vienen eyeBlinkLeft ni eyeBlinkRight.
    """
    # Toma los puntajes de los dos ojos por su nombre
    puntajes = [c.score for c in categorias if c.category_name in ("eyeBlinkLeft", "eyeBlinkRight")]
    return float(np.mean(puntajes)) if puntajes else None


def calcular_brillo(cuadro):
    """Brillo promedio de la imagen, de 0 (negro) a 255 (blanco). E2-08 y E2-09.

    Entrada: imagen BGR de OpenCV (cuadro de la cámara o del video).
    Salida: float con el brillo promedio. Solo se guarda este número, nunca la imagen (D-6).
    """
    # Si la imagen viene vacía (por ejemplo, un cuadro dañado del video), no hay brillo que medir
    if cuadro is None or cuadro.size == 0:
        return 0.0
    # Convierte la imagen a escala de gris: cada píxel queda con un solo valor de 0 a 255
    gris = cv2.cvtColor(cuadro, cv2.COLOR_BGR2GRAY)
    # Promedia todos los píxeles y lo devuelve como número decimal normal de Python
    return float(np.mean(gris))


def _obtener_detector():
    """Crea el detector de MediaPipe la primera vez y lo reutiliza después."""
    # Si ya existe, lo devuelve sin crearlo otra vez
    if _estado["detector"] is not None:
        return _estado["detector"]

    # Verifica que el modelo esté en assets/ antes de intentar cargarlo
    if not config.RUTA_MODELO_FACIAL.exists():
        raise FileNotFoundError(f"No se encontró el modelo facial en: {config.RUTA_MODELO_FACIAL}")

    # Opciones: modelo, modo video (sigue el rostro entre cuadros), un solo rostro y blendshapes
    opciones = mp.tasks.vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(config.RUTA_MODELO_FACIAL)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_faces=1,
        # Puntajes de gestos, entre ellos el parpadeo (issue #15); medido sin costo apreciable en FPS
        output_face_blendshapes=True,
    )

    # Crea el detector, lo guarda y arranca el reloj de las marcas de tiempo
    _estado["detector"] = mp.tasks.vision.FaceLandmarker.create_from_options(opciones)
    _estado["inicio"] = time.monotonic()
    return _estado["detector"]


def _marca_de_tiempo_ms():
    """Devuelve la marca de tiempo del cuadro en milisegundos, siempre creciente."""
    # Milisegundos transcurridos desde que se creó el detector
    marca = int((time.monotonic() - _estado["inicio"]) * 1000)
    # MediaPipe exige que cada marca sea mayor que la anterior
    marca = max(marca, _estado["ultima_ms"] + 1)
    _estado["ultima_ms"] = marca
    return marca


def analizar_cuadro(cuadro):
    """Detecta el rostro y calcula el EAR promedio y el puntaje de parpadeo.

    Entrada: imagen BGR de OpenCV.
    Salida: dict con las claves
        "rostro" (bool), "ear" (float o None), "parpadeo" (float o None) y
        "puntos_ojos" (lista con los 6 puntos de cada ojo en píxeles, para dibujarlos).
    Requisitos: RF-04, RF-05.
    """
    # Obtiene el detector (lo crea solo la primera vez)
    detector = _obtener_detector()

    # Tamaño de la imagen, para convertir coordenadas a píxeles
    alto, ancho = cuadro.shape[:2]
    # MediaPipe usa colores RGB y OpenCV entrega BGR
    rgb = cv2.cvtColor(cuadro, cv2.COLOR_BGR2RGB)
    # Convierte la imagen al formato de MediaPipe
    imagen = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    # Detecta los puntos del rostro en este cuadro
    resultado = detector.detect_for_video(imagen, _marca_de_tiempo_ms())

    # Sin rostro: no hay EAR, parpadeo ni puntos (el monitor mostrará "Rostro no detectado")
    if not resultado.face_landmarks:
        return {"rostro": False, "ear": None, "parpadeo": None, "puntos_ojos": []}

    # Puntos del primer rostro encontrado
    puntos = resultado.face_landmarks[0]
    # Convierte los 6 puntos de cada ojo de valores entre 0 y 1 a píxeles
    ojos = [
        np.array([[puntos[i].x * ancho, puntos[i].y * alto] for i in indices])
        for indices in (OJO_DERECHO, OJO_IZQUIERDO)
    ]
    # EAR promedio de ambos ojos
    ear = (calcular_ear(ojos[0]) + calcular_ear(ojos[1])) / 2
    # Puntaje de parpadeo del primer rostro (None si el modelo no entregó blendshapes)
    parpadeo = calcular_parpadeo(resultado.face_blendshapes[0]) if resultado.face_blendshapes else None

    return {"rostro": True, "ear": ear, "parpadeo": parpadeo, "puntos_ojos": ojos}
