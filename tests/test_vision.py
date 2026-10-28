"""Pruebas de vision.py: cálculo del EAR (PT-01 y PT-02, docs/06_plan_de_pruebas.md) y del parpadeo."""

# SimpleNamespace crea objetos sencillos que imitan los blendshapes de MediaPipe
from types import SimpleNamespace

# pytest: herramienta de pruebas; approx compara decimales y raises verifica errores
import pytest

# Funciones que se van a probar
from vision import calcular_ear, calcular_parpadeo


def test_pt01_ear_ojo_abierto():
    # Ojo de 30 px de ancho con dos alturas de 6 px
    puntos = [(0, 0), (10, -3), (20, -3), (30, 0), (20, 3), (10, 3)]
    # Cálculo manual: (6 + 6) / (2 × 30) = 0.2
    assert calcular_ear(puntos) == pytest.approx(0.2, abs=0.001)


def test_pt01_ear_ojo_casi_cerrado():
    # Mismo ancho de 30 px, pero alturas de solo 1 px
    puntos = [(0, 0), (10, -0.5), (20, -0.5), (30, 0), (20, 0.5), (10, 0.5)]
    # Cálculo manual: (1 + 1) / (2 × 30) = 0.0333
    assert calcular_ear(puntos) == pytest.approx(0.0333, abs=0.001)


def test_pt02_distancia_horizontal_cero():
    # Las dos esquinas (p1 y p4) están en el mismo lugar: el ancho es 0
    puntos = [(5, 5), (5, 2), (5, 2), (5, 5), (5, 8), (5, 8)]
    # En vez de fallar al dividir por cero, debe devolver 0.0
    assert calcular_ear(puntos) == 0.0


def test_ear_rechaza_cantidad_incorrecta_de_puntos():
    # Con 3 puntos en lugar de 6, la función debe avisar con un ValueError
    with pytest.raises(ValueError):
        calcular_ear([(0, 0), (1, 1), (2, 2)])


def test_parpadeo_promedia_ambos_ojos_e_ignora_otros_gestos():
    # Blendshapes simulados: los dos ojos y un gesto que no debe contar
    categorias = [
        SimpleNamespace(category_name="eyeBlinkLeft", score=0.70),
        SimpleNamespace(category_name="eyeBlinkRight", score=0.80),
        SimpleNamespace(category_name="eyeLookDownLeft", score=0.90),
    ]
    # Promedio de 0.70 y 0.80
    assert calcular_parpadeo(categorias) == pytest.approx(0.75)
    # Sin blendshapes de parpadeo no hay valor
    assert calcular_parpadeo([]) is None


def test_analizar_cuadro_sin_rostro():
    # Importa NumPy y la función solo en esta prueba (usa MediaPipe y el modelo)
    import numpy as np
    from vision import analizar_cuadro
    # Imagen negra de 640 x 480 píxeles: no contiene ningún rostro
    imagen_vacia = np.zeros((480, 640, 3), dtype=np.uint8)
    resultado = analizar_cuadro(imagen_vacia)
    # Debe indicar que no hay rostro, sin EAR, parpadeo ni puntos (RF-04)
    assert resultado == {"rostro": False, "ear": None, "parpadeo": None, "puntos_ojos": []}
