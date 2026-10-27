"""Pruebas de monitor.py sin cámara: estado en pantalla y FPS (issue #12)."""

# pytest: approx compara decimales con tolerancia
import pytest

# Piezas del monitor que no necesitan cámara
from monitor import ContadorFPS, describir_estado, GRIS, NARANJA, ROJO, VERDE


def analisis(rostro=True, ear=0.30):
    # Salida simulada de vision.analizar_cuadro
    return {"rostro": rostro, "ear": ear if rostro else None, "puntos_ojos": []}


def resultado(cerrado=False, duracion=0.0):
    # Salida simulada de TemporizadorCierre.actualizar
    return {"cerrado": cerrado, "duracion": duracion, "evento_nuevo": False, "evento_terminado": None}


def test_estado_sin_rostro():
    assert describir_estado(analisis(rostro=False), resultado(), 2.0) == ("Rostro no detectado", GRIS)


def test_estado_ojos_abiertos():
    assert describir_estado(analisis(), resultado(), 2.0) == ("Ojos abiertos", VERDE)


def test_estado_cierre_corto_y_evento():
    # Antes de 2 s: cierre en curso, en naranja
    assert describir_estado(analisis(ear=0.05), resultado(True, 1.24), 2.0) == ("Ojos cerrados 1.2 s", NARANJA)
    # Desde 2 s: evento, en rojo (RN-02)
    assert describir_estado(analisis(ear=0.05), resultado(True, 2.0), 2.0) == ("EVENTO: ojos cerrados 2.0 s", ROJO)


def test_fps_con_cuadros_cada_treintavo_de_segundo():
    contador = ContadorFPS(intervalo=0.5)
    # 31 cuadros: el primero marca el inicio y los otros 30 ocupan 1 segundo
    for i in range(31):
        fps = contador.actualizar(i / 30)
    assert fps == pytest.approx(30.0, abs=0.5)
    assert contador.promedio() == pytest.approx(30.0, abs=0.5)


def test_fps_sin_tiempo_suficiente_es_cero():
    contador = ContadorFPS()
    # Un solo cuadro: todavía no hay nada que medir
    assert contador.actualizar(0.0) == 0.0
    assert contador.promedio() == 0.0
