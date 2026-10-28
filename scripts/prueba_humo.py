"""Prueba de humo comparativa de SOMNUS AI (issue #1).

Comprueba si un motor de visión calcula el EAR en video en tiempo real
y mide cuántos cuadros por segundo (FPS) alcanza en este computador.

Uso (desde la raíz del repositorio, con el entorno del motor activo):
    python scripts/prueba_humo.py mediapipe
    python scripts/prueba_humo.py dlib
Para salir: haz clic en la ventana del video y presiona la tecla q.

Archivos de modelo:
    MediaPipe: assets/face_landmarker.task (viene con el repositorio; ruta en config.RUTA_MODELO_FACIAL)
    dlib:      scripts/shape_predictor_68_face_landmarks.dat (está en .gitignore)
"""

# sys lee el motor elegido desde la línea de comandos
import sys
# Path ubica archivos en relación con este script
from pathlib import Path
# Agrega la carpeta src/ para leer la ruta del modelo desde config.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import config
# time mide el tiempo para calcular los FPS
import time
# OpenCV: cámara, ventana de video y textos sobre la imagen
import cv2
# NumPy: distancias entre puntos
import numpy as np

# Motor elegido al ejecutar el script; si no se indica, se usa MediaPipe
MOTOR = sys.argv[1] if len(sys.argv) > 1 else "mediapipe"


def calcular_ear(p):
    # Distancias verticales entre el párpado de arriba y el de abajo
    a = np.linalg.norm(p[1] - p[5])
    b = np.linalg.norm(p[2] - p[4])
    # Distancia horizontal entre las dos esquinas del ojo
    c = np.linalg.norm(p[0] - p[3])
    # Si la distancia horizontal es 0, devuelve 0 para no dividir por cero
    return 0.0 if c == 0 else (a + b) / (2.0 * c)


def crear_detector_mediapipe():
    # Importa MediaPipe solo cuando se elige este motor
    import mediapipe as mp

    # MediaPipe 1.x necesita un archivo de modelo (.task); se usa el mismo del monitor (config.py)
    ruta_modelo = config.RUTA_MODELO_FACIAL
    if not ruta_modelo.exists():
        print(f"No se encontró el modelo de MediaPipe en: {ruta_modelo}")
        sys.exit(1)

    # Opciones del detector: qué modelo usar, modo video y un solo rostro
    opciones = mp.tasks.vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(ruta_modelo)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_faces=1,
    )
    # Crea el detector de puntos faciales (FaceLandmarker reemplaza al antiguo face_mesh)
    malla = mp.tasks.vision.FaceLandmarker.create_from_options(opciones)

    # Índices de MediaPipe para los 6 puntos de cada ojo, en el orden p1 a p6
    ojo_der = [33, 160, 158, 133, 153, 144]
    ojo_izq = [362, 385, 387, 263, 373, 380]

    # En modo video, cada cuadro necesita una marca de tiempo en milisegundos que siempre aumente
    reloj = {"inicio": time.monotonic(), "ultima_ms": -1}

    def detectar(cuadro):
        # Tamaño de la imagen, para pasar coordenadas a píxeles
        alto, ancho = cuadro.shape[:2]
        # MediaPipe usa colores RGB y OpenCV entrega BGR
        rgb = cv2.cvtColor(cuadro, cv2.COLOR_BGR2RGB)
        # Convierte la imagen al formato que entiende MediaPipe
        imagen = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        # Calcula la marca de tiempo del cuadro y garantiza que sea mayor que la anterior
        marca_ms = int((time.monotonic() - reloj["inicio"]) * 1000)
        marca_ms = max(marca_ms, reloj["ultima_ms"] + 1)
        reloj["ultima_ms"] = marca_ms
        # Detecta los puntos del rostro en este cuadro
        resultado = malla.detect_for_video(imagen, marca_ms)
        # Sin rostro, devuelve None
        if not resultado.face_landmarks:
            return None
        # Puntos del primer rostro encontrado (478 puntos)
        puntos = resultado.face_landmarks[0]
        # Convierte los puntos de un ojo de valores entre 0 y 1 a píxeles
        def ojo(indices):
            return np.array([[puntos[i].x * ancho, puntos[i].y * alto] for i in indices])
        # EAR promedio de ambos ojos
        return (calcular_ear(ojo(ojo_der)) + calcular_ear(ojo(ojo_izq))) / 2

    return detectar


def crear_detector_dlib():
    # Importa dlib solo cuando se elige este motor
    import dlib

    # Detector de rostros de dlib
    detector = dlib.get_frontal_face_detector()
    # Modelo de 68 puntos: el archivo .dat debe estar en la misma carpeta que este script
    ruta_modelo = Path(__file__).with_name("shape_predictor_68_face_landmarks.dat")
    if not ruta_modelo.exists():
        print(f"No se encontró el modelo de dlib en: {ruta_modelo}")
        sys.exit(1)
    predictor = dlib.shape_predictor(str(ruta_modelo))

    def detectar(cuadro):
        # dlib trabaja más rápido en escala de grises
        gris = cv2.cvtColor(cuadro, cv2.COLOR_BGR2GRAY)
        # Busca rostros (el 0 indica que no amplíe la imagen, para ir más rápido)
        rostros = detector(gris, 0)
        # Sin rostro, devuelve None
        if len(rostros) == 0:
            return None
        # Ubica los 68 puntos del primer rostro
        forma = predictor(gris, rostros[0])
        puntos = np.array([[forma.part(i).x, forma.part(i).y] for i in range(68)])
        # En el modelo de 68 puntos, los ojos son los puntos 36 a 41 y 42 a 47
        return (calcular_ear(puntos[36:42]) + calcular_ear(puntos[42:48])) / 2

    return detectar


# Crea el detector según el motor elegido
if MOTOR == "mediapipe":
    detectar = crear_detector_mediapipe()
elif MOTOR == "dlib":
    detectar = crear_detector_dlib()
else:
    print("Motor no válido. Usa: python scripts/prueba_humo.py mediapipe  o  python scripts/prueba_humo.py dlib")
    sys.exit(1)

# Abre la cámara principal del computador
camara = cv2.VideoCapture(0)
if not camara.isOpened():
    print("No se pudo abrir la cámara. Revisa que no la esté usando otro programa.")
    sys.exit(1)

# Contadores para el resumen final
inicio = time.monotonic()
cuadros = 0
cuadros_con_rostro = 0
# Variables para calcular los FPS cada segundo
fps = 0.0
marca = inicio
cuadros_desde_marca = 0

# Repite hasta que se presione la tecla q
while True:
    # Lee un cuadro de la cámara
    ok, cuadro = camara.read()
    if not ok:
        print("No se pudo leer la cámara.")
        break

    # Calcula el EAR (o None si no hay rostro)
    ear = detectar(cuadro)
    cuadros += 1
    cuadros_desde_marca += 1

    # Cada segundo, actualiza el valor de FPS
    ahora = time.monotonic()
    if ahora - marca >= 1.0:
        fps = cuadros_desde_marca / (ahora - marca)
        marca = ahora
        cuadros_desde_marca = 0

    # Texto verde con el EAR, o rojo si no hay rostro
    if ear is None:
        texto, color = "Rostro no detectado", (0, 0, 255)
    else:
        cuadros_con_rostro += 1
        texto, color = f"EAR: {ear:.3f}", (0, 200, 0)

    # Escribe el EAR y los FPS sobre la imagen
    cv2.putText(cuadro, texto, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
    cv2.putText(cuadro, f"{MOTOR} | FPS: {fps:.1f}", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    # Muestra la imagen en una ventana
    cv2.imshow("Prueba de humo SOMNUS AI (q para salir)", cuadro)
    # Si se presiona q, sale del ciclo
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Tiempo total de la prueba
duracion = time.monotonic() - inicio
# Libera la cámara y cierra la ventana
camara.release()
cv2.destroyAllWindows()

# Resumen para registrar en el issue #1
print("\n===== RESUMEN DE LA PRUEBA DE HUMO =====")
print(f"Motor:               {MOTOR}")
print(f"Duración:            {duracion:.1f} s")
print(f"Cuadros procesados:  {cuadros}")
print(f"FPS promedio:        {cuadros / duracion:.1f}" if duracion > 0 else "FPS promedio: -")
print(f"Cuadros con rostro:  {100 * cuadros_con_rostro / cuadros:.0f} %" if cuadros else "Cuadros con rostro: -")
