"""Pruebas de monitor.py sin cámara: estado en pantalla y FPS (issue #12)."""

# pytest: approx compara decimales con tolerancia
import pytest

# Piezas del monitor que no necesitan cámara
from monitor import ContadorFPS, describir_estado, GRIS, NARANJA, ROJO, VERDE


def analisis(rostro=True, ear=0.30):
    # Salida simulada de vision.analizar_cuadro
    return {"rostro": rostro, "ear": ear if rostro else None, "parpadeo": 0.05 if rostro else None, "puntos_ojos": []}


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


# ------------------------------------------------------------------
# RegistroSesion: base de datos, alarma N1 y escalamiento N2/N3 (#12, #13)
# ------------------------------------------------------------------

from datetime import datetime, timedelta

import database

# Configuración, para comparar con lo que guarda el monitor
import config
from monitor import RegistroSesion


def nuevo_registro(tmp_path):
    # Registro sobre una base temporal y una alarma falsa que solo cuenta cuántas veces sonó
    sonidos = []
    registro = RegistroSesion(tmp_path / "prueba.db", sonar=lambda: sonidos.append(1))
    return registro, sonidos


def niveles(registro):
    # Niveles de las notificaciones guardadas, en orden
    resumen = database.obtener_resumen(registro.ruta_bd, registro.sesion_id)
    return [n["nivel"] for n in resumen["notificaciones"]]


def test_evento_suena_n1_una_vez_y_se_cierra_con_sus_datos(tmp_path):
    registro, sonidos = nuevo_registro(tmp_path)
    # Un evento sin escalamiento
    assert registro.evento_nuevo(datetime.now()) is None
    registro.evento_terminado(3.04, 0.031)
    # La alarma sonó una vez y quedó registrada como N1 (RF-08, RN-04)
    assert sonidos == [1]
    assert niveles(registro) == ["N1"]
    # El evento guardó su duración y su EAR mínimo (RF-07)
    resumen = database.obtener_resumen(registro.ruta_bd, registro.sesion_id)
    assert resumen["eventos"][0]["duracion_s"] == 3.04
    assert resumen["eventos"][0]["ear_minimo"] == 0.031


def test_tercer_evento_da_n2_y_cuarto_da_n3_al_cerrarse(tmp_path):
    registro, _ = nuevo_registro(tmp_path)
    base = datetime.now()
    # Tres eventos en 2 minutos: el tercero escala a N2 (RN-05)
    resultados = []
    for minuto in (0, 1, 2):
        resultados.append(registro.evento_nuevo(base + timedelta(minutes=minuto)))
        registro.evento_terminado(2.5, 0.04)
    assert resultados == [None, None, "N2"]

    # Un cuarto evento dentro de los 5 minutos siguientes a la N2: N3 (RN-06)
    assert registro.evento_nuevo(base + timedelta(minutes=3)) == "N3"
    # El correo espera a que el evento termine, para llevar la duración y el EAR finales
    assert "N3" not in niveles(registro)
    registro.evento_terminado(4.2, 0.02)
    assert niveles(registro) == ["N1", "N1", "N1", "N2", "N1", "N3"]
    correo = database.obtener_resumen(registro.ruta_bd, registro.sesion_id)["notificaciones"][-1]
    assert "Duración de ojos cerrados: 4.20 s" in correo["contenido"]
    assert correo["estado"] == "pendiente_verificacion"


def test_cerrar_deja_la_sesion_finalizada(tmp_path):
    registro, _ = nuevo_registro(tmp_path)
    registro.cerrar()
    # El panel la mostrará como finalizada (CU-07)
    assert database.obtener_resumen(registro.ruta_bd, registro.sesion_id)["estado"] == "finalizada"


# ------------------------------------------------------------------
# Archivo de video en lugar de la cámara (RF-03)
# ------------------------------------------------------------------

import sqlite3

from monitor import milisegundos_de_espera


def test_espera_para_reproducir_el_video_a_velocidad_real():
    # El cuadro va en el segundo 2.0 del video y han pasado 1.5 s reales: espera medio segundo
    assert milisegundos_de_espera(2.0, 1.5) == 500
    # Si el procesamiento va atrasado, no espera (1 ms es lo mínimo que acepta OpenCV)
    assert milisegundos_de_espera(2.0, 2.4) == 1


def test_la_sesion_guarda_la_fuente_del_video(tmp_path):
    # La sesión registra de dónde vienen los cuadros (docs/04: "camara" o la ruta del video)
    registro = RegistroSesion(tmp_path / "prueba.db", sonar=lambda: None, fuente="data/prueba.mp4")
    conexion = sqlite3.connect(registro.ruta_bd)
    (fuente,) = conexion.execute("SELECT fuente FROM sesion WHERE id = ?", (registro.sesion_id,)).fetchone()
    conexion.close()
    assert fuente == "data/prueba.mp4"
    # Sin indicar nada, la fuente es la cámara
    assert RegistroSesion(tmp_path / "prueba.db", sonar=lambda: None).sesion_id is not None


# ------------------------------------------------------------------
# Resumen por minuto en el monitor (E2-08, issues #76 y #77)
# ------------------------------------------------------------------

def test_la_sesion_guarda_la_senal_y_el_umbral(tmp_path):
    # El monitor registra con qué señal y umbral decidió los cierres (D-17, D-19)
    registro, _ = nuevo_registro(tmp_path)
    resumen = database.obtener_resumen(registro.ruta_bd, registro.sesion_id)
    assert resumen["senal_cierre"] == config.SENAL_CIERRE
    assert resumen["umbral_parpadeo"] == config.UMBRAL_PARPADEO


def test_el_monitor_guarda_un_minuto_y_el_ultimo_al_cerrar(tmp_path):
    registro, _ = nuevo_registro(tmp_path)
    # Cuadro con rostro y buena luz, como los entrega vision.analizar_cuadro
    cuadro = {"rostro": True, "ear": 0.30, "parpadeo": 0.10}
    # Un cuadro por segundo de 0 a 59 s: el minuto 0 sigue en curso
    guardados = [registro.agregar_cuadro(cuadro, 100.0, s) for s in range(60)]
    assert all(m is None for m in guardados)
    # El cuadro del segundo 60 cierra y guarda el minuto 0
    assert registro.agregar_cuadro(cuadro, 100.0, 60)["numero"] == 0
    # Al salir del monitor se guarda el minuto 1, aunque solo tenga 1 cuadro
    registro.cerrar()
    por_minuto = database.obtener_resumen(registro.ruta_bd, registro.sesion_id)["por_minuto"]
    assert [m["numero"] for m in por_minuto] == [0, 1]
    assert [m["cuadros"] for m in por_minuto] == [60, 1]

# Prueba: el monitor pasa el ojo cerrado al minuto y este trae su PERCLOS (E2-10, #84)
def test_el_monitor_pasa_el_ojo_cerrado_al_minuto(tmp_path):
    # Registro sobre una base temporal (no toca data/somnus.db)
    registro, _ = nuevo_registro(tmp_path)
    # Cuadro con rostro, como lo entrega vision.analizar_cuadro
    cuadro = {"rostro": True, "ear": 0.30, "parpadeo": 0.10}
    # Minuto 0: los primeros 15 de 60 cuadros con el ojo cerrado, como lo diría resultado["cerrado"]
    for s in range(60):
        registro.agregar_cuadro(cuadro, 100.0, s, cerrado=s < 15)
    # El primer cuadro del minuto 1 entrega el minuto 0: 15 de 60 = 25.0 %
    assert registro.agregar_cuadro(cuadro, 100.0, 60)["perclos"] == 25.0


# Prueba: la tarjeta de fatiga se dibuja en cualquier nivel sin fallar (D-22)
def test_dibujar_con_la_tarjeta_de_fatiga():
    # numpy crea el cuadro de prueba y monitor trae la función de dibujo
    import numpy as np
    import monitor
    # Cuadro negro de 640 x 480, como uno de la cámara
    cuadro = np.zeros((480, 640, 3), dtype=np.uint8)
    analisis = {"rostro": True, "ear": 0.30, "parpadeo": 0.10, "puntos_ojos": []}
    for fatiga in ({"perclos": None, "nivel": "midiendo", "segundos": 5},
                   {"perclos": 3.2, "nivel": "normal", "segundos": 60},
                   {"perclos": 18.4, "nivel": "fatiga", "segundos": 60}):
        monitor.dibujar(cuadro, analisis, "Ojos abiertos", monitor.VERDE, 30.0, fatiga=fatiga)
    # La tarjeta pintó algo en la esquina superior derecha
    assert cuadro[60:130, 360:620].any()
