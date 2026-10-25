"""Visión por computador: puntos de los ojos y cálculo del EAR.

Responsable: Liseth Roa (frente A).
Contrato: docs/04_arquitectura_y_datos.md, sección 2.
Reutiliza: eye_aspect_ratio de referencia/app_v0_prototipo.py.
Motor: MediaPipe o dlib-bin, según la prueba de humo (D-2).
"""
# NumPy: cálculo de distancias entre puntos
import numpy as np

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