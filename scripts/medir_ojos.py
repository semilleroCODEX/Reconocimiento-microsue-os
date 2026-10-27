"""Medición guiada para calibrar la detección de ojos cerrados (issue #15).

Responsable: Liseth Roa (frente A).
Uso: python scripts/medir_ojos.py --nombre Liseth
Mide en tres posturas (de frente, mirando abajo y ojos cerrados) tres señales por cuadro:
el EAR, el puntaje de parpadeo (eyeBlink) y el de mirada hacia abajo (eyeLookDown) de MediaPipe.
Al final imprime un resumen por postura y guarda los números en data/ (no guarda imágenes, D-6).
Protocolo de seguridad (RNF-12): hacerlo sentado frente al computador, nunca conduciendo.
"""

# argparse lee el nombre de quien mide desde la línea de comandos
import argparse
# csv guarda los valores de cada cuadro
import csv
# sys y Path permiten importar los módulos de la carpeta src/
import sys
import time
from datetime import datetime
from pathlib import Path

# Agrega la carpeta src/ a las rutas donde Python busca módulos
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import cv2
import mediapipe as mp
import numpy as np

# Ruta del modelo y de la carpeta data/
import config
# Índices de los ojos y fórmula del EAR: los mismos que usa el monitor
import vision

# Las tres posturas: clave corta y texto para la ventana (sin tildes, putText no las dibuja)
FASES = [
    ("frente", "Mira de frente a la camara"),
    ("abajo", "Mira hacia abajo, como si vieras el celular"),
    ("cerrados", "Cierra los ojos hasta el segundo pitido"),
]

# Segundos para acomodarse antes de cada postura (no se registran)
SEGUNDOS_PREPARACION = 4

NOMBRE_VENTANA = "SOMNUS AI - Medicion de ojos"


def crear_detector():
    """Crea un detector de MediaPipe que además entrega los blendshapes."""
    # Verifica que el modelo exista antes de cargarlo
    if not config.RUTA_MODELO_FACIAL.exists():
        raise FileNotFoundError(f"No se encontró el modelo facial en: {config.RUTA_MODELO_FACIAL}")
    # Igual que vision.py, pero con output_face_blendshapes=True
    opciones = mp.tasks.vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(config.RUTA_MODELO_FACIAL)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_faces=1,
        output_face_blendshapes=True,
    )
    return mp.tasks.vision.FaceLandmarker.create_from_options(opciones)


def _puntaje(categorias, nombre):
    """Promedio del blendshape de ambos ojos (por ejemplo, eyeBlinkLeft y eyeBlinkRight)."""
    # Busca los puntajes de los dos ojos por su nombre
    puntajes = [c.score for c in categorias if c.category_name in (f"{nombre}Left", f"{nombre}Right")]
    return float(np.mean(puntajes)) if puntajes else None


def medir_cuadro(detector, cuadro, marca_ms):
    """Devuelve un dict con ear, parpadeo y mirada_abajo, o None si no hay rostro."""
    # Tamaño del cuadro para pasar los puntos a píxeles
    alto, ancho = cuadro.shape[:2]
    # MediaPipe usa RGB y OpenCV entrega BGR
    imagen = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(cuadro, cv2.COLOR_BGR2RGB))
    resultado = detector.detect_for_video(imagen, marca_ms)
    # Sin rostro no hay nada que medir
    if not resultado.face_landmarks:
        return None

    # EAR promedio con los mismos índices y la misma fórmula del monitor
    puntos = resultado.face_landmarks[0]
    ojos = [
        [(puntos[i].x * ancho, puntos[i].y * alto) for i in indices]
        for indices in (vision.OJO_DERECHO, vision.OJO_IZQUIERDO)
    ]
    ear = (vision.calcular_ear(ojos[0]) + vision.calcular_ear(ojos[1])) / 2

    # Blendshapes del primer rostro (lista vacía si el modelo no los entregó)
    categorias = resultado.face_blendshapes[0] if resultado.face_blendshapes else []
    return {
        "ear": ear,
        "parpadeo": _puntaje(categorias, "eyeBlink"),
        "mirada_abajo": _puntaje(categorias, "eyeLookDown"),
    }


def resumir(valores):
    """Percentil 5, mediana y percentil 95 de una lista; None si está vacía."""
    # Descarta los cuadros sin dato
    valores = [v for v in valores if v is not None]
    if not valores:
        return None
    p5, mediana, p95 = np.percentile(valores, [5, 50, 95])
    return {"p5": float(p5), "mediana": float(mediana), "p95": float(p95)}


def pitido():
    """Pitido corto para avisar el inicio y el fin de una postura (sirve con los ojos cerrados)."""
    try:
        # winsound solo existe en Windows
        import winsound
        winsound.Beep(1000, 250)
    except (ImportError, RuntimeError):
        # En otros sistemas, el carácter de campana de la consola
        print("\a", end="", flush=True)


def mostrar(cuadro, lineas, medida):
    """Dibuja las instrucciones y los valores en vivo, y muestra la ventana."""
    # Franja oscura arriba para que el texto se lea
    cv2.rectangle(cuadro, (0, 0), (cuadro.shape[1], 30 + 32 * len(lineas)), (0, 0, 0), -1)
    for i, linea in enumerate(lineas):
        cv2.putText(cuadro, linea, (15, 32 + 32 * i), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                    (255, 255, 255), 2, cv2.LINE_AA)
    # Valores en vivo abajo, o aviso si no hay rostro
    if medida is None:
        texto = "Rostro no detectado"
    else:
        texto = (f"EAR {medida['ear']:.3f} | parpadeo {medida['parpadeo'] or 0:.2f} | "
                 f"abajo {medida['mirada_abajo'] or 0:.2f}")
    alto = cuadro.shape[0]
    cv2.rectangle(cuadro, (0, alto - 40), (cuadro.shape[1], alto), (0, 0, 0), -1)
    cv2.putText(cuadro, texto, (15, alto - 13), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imshow(NOMBRE_VENTANA, cuadro)


def imprimir_resumen(filas, nombre, segundos):
    """Imprime el resumen por postura y la separación entre 'abajo' y 'cerrados'."""
    print(f"\nResultados de {nombre} ({segundos} s por postura)")
    print(f"{'Postura':<10}{'Cuadros':>8}{'Rostro':>8}   {'EAR p5/med/p95':<22}"
          f"{'Parpadeo p5/med/p95':<22}{'Abajo p5/med/p95'}")

    # Resumen de cada señal en cada postura
    resumenes = {}
    for fase, _ in FASES:
        de_la_fase = [f for f in filas if f["fase"] == fase]
        con_rostro = [f for f in de_la_fase if f["rostro"]]
        resumenes[fase] = {s: resumir([f[s] for f in con_rostro]) for s in ("ear", "parpadeo", "mirada_abajo")}
        porcentaje = 100 * len(con_rostro) / len(de_la_fase) if de_la_fase else 0
        columnas = []
        for senal in ("ear", "parpadeo", "mirada_abajo"):
            r = resumenes[fase][senal]
            columnas.append(f"{r['p5']:.3f}/{r['mediana']:.3f}/{r['p95']:.3f}" if r else "sin datos")
        print(f"{fase:<10}{len(de_la_fase):>8}{porcentaje:>7.0f}%   {columnas[0]:<22}{columnas[1]:<22}{columnas[2]}")

    # Separación: ¿alguna señal deja un hueco entre mirar abajo y cerrar los ojos?
    print("\nSeparación entre 'abajo' y 'cerrados' (hueco positivo = la señal sirve):")
    abajo, cerrados = resumenes["abajo"], resumenes["cerrados"]
    # EAR: cerrados debe quedar por debajo de abajo
    if abajo["ear"] and cerrados["ear"]:
        hueco = abajo["ear"]["p5"] - cerrados["ear"]["p95"]
        sugerido = (abajo["ear"]["p5"] + cerrados["ear"]["p95"]) / 2
        print(f"  EAR:      hueco {hueco:+.3f}" + (f" -> umbral sugerido {sugerido:.3f}" if hueco > 0 else
                                                     " -> se cruzan: el EAR solo no separa las posturas"))
    # Parpadeo: cerrados debe quedar por encima de abajo
    if abajo["parpadeo"] and cerrados["parpadeo"]:
        hueco = cerrados["parpadeo"]["p5"] - abajo["parpadeo"]["p95"]
        sugerido = (cerrados["parpadeo"]["p5"] + abajo["parpadeo"]["p95"]) / 2
        print(f"  Parpadeo: hueco {hueco:+.3f}" + (f" -> umbral sugerido {sugerido:.2f}" if hueco > 0 else
                                                     " -> se cruzan: el parpadeo solo no separa las posturas"))


def main():
    # Nombre de quien mide (para el archivo) y segundos por postura
    parser = argparse.ArgumentParser(description="Medición guiada de EAR y blendshapes (issue #15).")
    parser.add_argument("--nombre", default="sin_nombre", help="Quién mide, por ejemplo Liseth")
    parser.add_argument("--segundos", type=int, default=10, help="Segundos registrados por postura")
    args = parser.parse_args()

    # Abre la cámara configurada
    camara = cv2.VideoCapture(config.INDICE_CAMARA)
    if not camara.isOpened():
        print(f"No se pudo abrir la cámara {config.INDICE_CAMARA}. Revisa que no la use otro programa.")
        return

    detector = crear_detector()
    inicio_reloj = time.monotonic()
    ultima_ms = -1
    filas = []
    cancelado = False

    print("Medición iniciada. Sigue las instrucciones de la ventana; q cancela.")
    try:
        for fase, instruccion in FASES:
            # Primero la preparación (no se registra) y después la medición
            for etapa, duracion in (("preparacion", SEGUNDOS_PREPARACION), ("medicion", args.segundos)):
                if etapa == "medicion":
                    pitido()
                inicio_etapa = time.monotonic()
                while (restante := duracion - (time.monotonic() - inicio_etapa)) > 0:
                    leido, cuadro = camara.read()
                    if not leido:
                        print("La cámara dejó de enviar cuadros.")
                        cancelado = True
                        break
                    cuadro = cv2.flip(cuadro, 1)
                    # Marca de tiempo siempre creciente, como exige MediaPipe en modo video
                    ultima_ms = max(int((time.monotonic() - inicio_reloj) * 1000), ultima_ms + 1)
                    medida = medir_cuadro(detector, cuadro, ultima_ms)

                    if etapa == "medicion":
                        # Guarda solo números: nunca la imagen (D-6)
                        filas.append({
                            "fase": fase,
                            "t": round(args.segundos - restante, 3),
                            "rostro": medida is not None,
                            "ear": medida["ear"] if medida else None,
                            "parpadeo": medida["parpadeo"] if medida else None,
                            "mirada_abajo": medida["mirada_abajo"] if medida else None,
                        })
                        lineas = [f"MIDIENDO: {instruccion}", f"Faltan {restante:.0f} s"]
                    else:
                        lineas = [f"Siguiente: {instruccion}", f"Empieza en {restante:.0f} s (con un pitido)"]
                    mostrar(cuadro, lineas, medida)

                    if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                        cancelado = True
                        break
                if cancelado:
                    break
            # Pitido de fin de la postura (en 'cerrados' indica que ya puedes abrir los ojos)
            pitido()
            if cancelado:
                break
    finally:
        camara.release()
        cv2.destroyAllWindows()
        detector.close()

    if cancelado:
        print("Medición cancelada: no se guardó nada.")
        return

    # Guarda los valores de cada cuadro en data/ para comparar los tres PC
    carpeta = config.RUTA_BD.parent
    carpeta.mkdir(exist_ok=True)
    ruta_csv = carpeta / f"medicion_{args.nombre}_{datetime.now():%Y%m%d_%H%M}.csv"
    with open(ruta_csv, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=["fase", "t", "rostro", "ear", "parpadeo", "mirada_abajo"])
        escritor.writeheader()
        escritor.writerows(filas)

    imprimir_resumen(filas, args.nombre, args.segundos)
    print(f"\nValores por cuadro guardados en: {ruta_csv}")


# Solo se ejecuta cuando el archivo se corre directamente
if __name__ == "__main__":
    main()
