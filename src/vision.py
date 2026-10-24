"""Visión por computador: puntos de los ojos y cálculo del EAR.

Responsable: Liseth Roa (frente A).
Contrato: docs/04_arquitectura_y_datos.md, sección 2.
Reutiliza: eye_aspect_ratio de referencia/app_v0_prototipo.py.
Motor: MediaPipe o dlib-bin, según la prueba de humo (D-2).
"""


def calcular_ear(puntos_ojo):
    """Calcula el Eye Aspect Ratio de un ojo.

    Entrada: 6 puntos (x, y) en el orden p1 a p6 (docs/05, sección 1).
    Salida: float. Devuelve 0.0 si la distancia horizontal es 0.
    Pruebas: PT-01, PT-02.
    """
    # Pendiente: día 2
    raise NotImplementedError("Pendiente: día 2 (Liseth)")


def analizar_cuadro(cuadro):
    """Detecta el rostro y calcula el EAR promedio de ambos ojos.

    Entrada: imagen BGR de OpenCV.
    Salida: dict con las claves
        "rostro" (bool), "ear" (float o None) y "puntos_ojos" (lista).
    """
    # Pendiente: día 2
    raise NotImplementedError("Pendiente: día 2 (Liseth)")
