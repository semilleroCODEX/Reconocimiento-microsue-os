"""Pruebas de timer.py: duración de los cierres oculares (PT-03 a PT-05, docs/06)."""

# pytest: approx compara decimales con tolerancia
import pytest

# Clase que se va a probar
from timer import TemporizadorCierre


def nuevo_temporizador():
    # Temporizador con los umbrales por defecto del proyecto
    return TemporizadorCierre(umbral_ear=0.21, umbral_segundos=2.0)


def test_pt03_parpadeo_largo_no_genera_evento():
    t = nuevo_temporizador()
    # Ojos cerrados de 0.0 a 1.5 s, un cuadro cada 0.1 s
    resultados = [t.actualizar(0.05, i / 10) for i in range(16)]
    # Los ojos se abren a los 1.6 s
    fin = t.actualizar(0.30, 1.6)
    # Nunca hubo evento: el cierre duró menos de 2 segundos
    assert not any(r["evento_nuevo"] for r in resultados)
    assert fin["evento_terminado"] is None


def test_pt04_cierre_de_2_5_segundos_genera_un_solo_evento():
    t = nuevo_temporizador()
    # Ojos cerrados de 0.0 a 2.5 s, un cuadro cada 0.1 s
    resultados = [t.actualizar(0.05, i / 10) for i in range(26)]
    # Posiciones de los cuadros que avisaron un evento nuevo
    avisos = [i for i, r in enumerate(resultados) if r["evento_nuevo"]]
    # Un solo aviso, justo en el cuadro de los 2.0 s (RN-04)
    assert avisos == [20]


def test_evento_terminado_trae_duracion_y_ear_minimo():
    t = nuevo_temporizador()
    # Cierre de 0.0 a 2.9 s con EAR variable; el más bajo es 0.03
    for i in range(30):
        ear = 0.03 if i == 15 else 0.08
        t.actualizar(ear, i / 10)
    # Los ojos se abren a los 3.0 s
    fin = t.actualizar(0.30, 3.0)
    # El evento termina con su duración total y el EAR más bajo
    assert fin["evento_terminado"]["duracion"] == pytest.approx(3.0)
    assert fin["evento_terminado"]["ear_minimo"] == pytest.approx(0.03)


def test_pt05_sin_rostro_reinicia_el_temporizador():
    t = nuevo_temporizador()
    # Ojos cerrados de 0.0 a 1.4 s
    for i in range(15):
        t.actualizar(0.05, i / 10)
    # El rostro desaparece a los 1.5 s (RN-09)
    t.actualizar(None, 1.5)
    # Se cierran otra vez de 1.6 a 2.5 s: solo 0.9 s seguidos
    resultados = [t.actualizar(0.05, 1.6 + i / 10) for i in range(10)]
    # No hay evento: el conteo volvió a empezar desde cero
    assert not any(r["evento_nuevo"] for r in resultados)


def test_perder_el_rostro_durante_un_evento_lo_cierra():
    t = nuevo_temporizador()
    # Ojos cerrados de 0.0 a 2.5 s: ya hay un evento registrado
    for i in range(26):
        t.actualizar(0.05, i / 10)
    # El rostro desaparece a los 2.6 s
    fin = t.actualizar(None, 2.6)
    # El evento se cierra con la duración hasta ese momento
    assert fin["evento_terminado"]["duracion"] == pytest.approx(2.6)


# ------------------------------------------------------------------
# Modo parpadeo (issue #15): valores típicos medidos el 27/10 en el PC de la demo
# ------------------------------------------------------------------

# Mirando hacia abajo con poca luz: EAR bajo, pero parpadeo moderado
MIRANDO_ABAJO = {"ear": 0.08, "parpadeo": 0.55}
# Ojos cerrados: EAR muy bajo y parpadeo alto
OJOS_CERRADOS = {"ear": 0.02, "parpadeo": 0.74}


def temporizador_parpadeo():
    # Temporizador que decide el cierre con el parpadeo y el umbral calibrado (D-19)
    return TemporizadorCierre(umbral_ear=0.21, umbral_segundos=2.0, senal="parpadeo", umbral_parpadeo=0.64)


def eventos(t, valores, segundos=3.0):
    # Repite los mismos valores un cuadro cada 0.1 s y cuenta los eventos nuevos
    return sum(t.actualizar(valores["ear"], i / 10, valores["parpadeo"])["evento_nuevo"]
               for i in range(int(segundos * 10) + 1))


def test_mirar_abajo_da_falsa_alarma_con_ear_pero_no_con_parpadeo():
    # Con el EAR 0.21 mirar abajo 3 s genera un evento (el problema del #15)
    assert eventos(nuevo_temporizador(), MIRANDO_ABAJO) == 1
    # Con el parpadeo no lo genera
    assert eventos(temporizador_parpadeo(), MIRANDO_ABAJO) == 0


def test_cierre_real_con_parpadeo_genera_evento_y_guarda_ear_minimo():
    t = temporizador_parpadeo()
    # Ojos cerrados 3 s: un solo evento
    assert eventos(t, OJOS_CERRADOS) == 1
    # Al abrir los ojos, el evento trae el EAR mínimo aunque la señal fuera el parpadeo
    fin = t.actualizar(0.31, 3.2, 0.05)
    assert fin["evento_terminado"]["ear_minimo"] == pytest.approx(0.02)


def test_senal_desconocida_o_sin_umbral_da_error():
    # Una señal mal escrita o el modo parpadeo sin umbral deben avisar al crear el temporizador
    with pytest.raises(ValueError):
        TemporizadorCierre(0.21, 2.0, senal="parpadeos")
    with pytest.raises(ValueError):
        TemporizadorCierre(0.21, 2.0, senal="parpadeo")

def test_mirada_muy_baja_no_da_falsa_alarma_con_el_umbral_d19():
    # Caso del issue #64 (Lorena, mirada muy baja): parpadeo cerca de 0.63 durante 3 s
    muy_abajo = {"ear": 0.076, "parpadeo": 0.63}
    # Con el umbral de D-19 (0.64) no hay evento
    assert eventos(temporizador_parpadeo(), muy_abajo) == 0
