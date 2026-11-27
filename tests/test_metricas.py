"""Pruebas de metricas.py: calidad de la señal (E2-09) y resumen por minuto (E2-08). Sin cámara."""

# datetime: hora de inicio fija para que las pruebas den siempre lo mismo
from datetime import datetime

# Configuración del proyecto (duración de la ventana de calidad)
import config
# Clases y función que se van a probar
from metricas import AcumuladorMinuto, VentanaCalidad, VentanaFatiga, evaluar_calidad

# Hora de inicio de las sesiones de prueba
INICIO = datetime(2026, 11, 21, 15, 0, 0)

# Cuadros de ejemplo, como los entrega vision.analizar_cuadro
CON_ROSTRO = {"rostro": True, "ear": 0.30, "parpadeo": 0.10}
SIN_ROSTRO = {"rostro": False, "ear": None, "parpadeo": None}


def test_calidad_confiable_con_buen_rostro_y_buena_luz():
    # 95 % de cuadros con rostro y brillo 120: señal confiable
    assert evaluar_calidad(95, 120) == {"confiable": True, "motivo": None}


def test_calidad_poco_rostro():
    # Solo 40 % de cuadros con rostro: no confiable por poco rostro
    assert evaluar_calidad(40, 120) == {"confiable": False, "motivo": "poco_rostro"}


def test_calidad_poca_luz():
    # Rostro completo pero brillo 30: no confiable por poca luz
    assert evaluar_calidad(100, 30) == {"confiable": False, "motivo": "poca_luz"}


def test_calidad_con_ambos_problemas_informa_poco_rostro():
    # Si fallan las dos, se informa poco rostro (docs/05, sección 1c)
    assert evaluar_calidad(10, 10)["motivo"] == "poco_rostro"


def test_calidad_justo_en_los_umbrales_es_confiable():
    # 80 % y brillo 50 son los mínimos: todavía cuenta como confiable
    assert evaluar_calidad(80, 50)["confiable"] is True


def test_minuto_completo_se_entrega_al_empezar_el_siguiente():
    acumulador = AcumuladorMinuto(INICIO)
    # Un cuadro por segundo durante el minuto 0 (de 0 a 59 s): ninguno cierra el minuto
    resultados = [acumulador.agregar(CON_ROSTRO, 100.0, s) for s in range(60)]
    assert all(r is None for r in resultados)
    # El cuadro del segundo 60 ya es del minuto 1: entrega el resumen del minuto 0
    minuto = acumulador.agregar(CON_ROSTRO, 100.0, 60)
    assert minuto == {
        "numero": 0,
        "inicio": "2026-11-21 15:00:00",
        "cuadros": 60,
        "pct_rostro": 100.0,
        "brillo_promedio": 100.0,
        "parpadeo_promedio": 0.1,
        "ear_promedio": 0.3,
        "confiable": 1,
        "perclos": 0.0,
    }


def test_minuto_con_mitad_de_cuadros_sin_rostro():
    acumulador = AcumuladorMinuto(INICIO)
    # 30 cuadros con rostro y 30 sin rostro en el minuto 0
    for s in range(30):
        acumulador.agregar(CON_ROSTRO, 100.0, s)
    for s in range(30, 60):
        acumulador.agregar(SIN_ROSTRO, 100.0, s)
    # Al cerrar: 50 % de rostro, por debajo de 80 %, así que el minuto no es confiable
    minuto = acumulador.cerrar()
    assert minuto["pct_rostro"] == 50.0
    assert minuto["confiable"] == 0
    # El parpadeo y el EAR se promedian solo con los cuadros que tenían rostro
    assert minuto["parpadeo_promedio"] == 0.1


def test_minuto_sin_rostro_no_tiene_promedios():
    acumulador = AcumuladorMinuto(INICIO)
    # 10 cuadros sin rostro y con poca luz
    for s in range(10):
        acumulador.agregar(SIN_ROSTRO, 20.0, s)
    minuto = acumulador.cerrar()
    # Sin rostro no hay parpadeo ni EAR que promediar
    assert minuto["parpadeo_promedio"] is None
    assert minuto["ear_promedio"] is None
    assert minuto["pct_rostro"] == 0.0


def test_cerrar_entrega_el_minuto_incompleto_una_sola_vez():
    acumulador = AcumuladorMinuto(INICIO)
    # Solo 15 segundos del minuto 2 (de 120 a 134 s), como al salir del monitor a mitad de minuto
    for s in range(120, 135):
        acumulador.agregar(CON_ROSTRO, 90.0, s)
    minuto = acumulador.cerrar()
    # Es el minuto 2, con 15 cuadros, y empezó 2 minutos después del inicio de la sesión
    assert minuto["numero"] == 2
    assert minuto["cuadros"] == 15
    assert minuto["inicio"] == "2026-11-21 15:02:00"
    # Un segundo cierre no repite el minuto
    assert acumulador.cerrar() is None


def test_cerrar_sin_cuadros_devuelve_none():
    # Si el monitor se cierra antes de procesar un cuadro, no hay minuto que guardar
    assert AcumuladorMinuto(INICIO).cerrar() is None

# ------------------------------------------------------------------
# Ventana de calidad para el aviso en pantalla (E2-09, issue #78)
# ------------------------------------------------------------------

def test_ventana_con_buena_senal_es_confiable():
    ventana = VentanaCalidad(segundos_ventana=10)
    # 10 segundos a 10 cuadros por segundo, con rostro y buena luz
    for i in range(100):
        calidad = ventana.agregar(CON_ROSTRO, 120.0, i / 10)
    assert calidad == {"confiable": True, "motivo": None}


def test_ventana_avisa_poco_rostro_y_se_recupera():
    ventana = VentanaCalidad(segundos_ventana=10)
    # 10 s con rostro y luego 5 s tapando la cámara: 50 % de rostro en la ventana
    for i in range(100):
        ventana.agregar(CON_ROSTRO, 120.0, i / 10)
    for i in range(100, 150):
        calidad = ventana.agregar(SIN_ROSTRO, 120.0, i / 10)
    assert calidad["motivo"] == "poco_rostro"
    # 10 s más con rostro: los cuadros sin rostro salen de la ventana y vuelve a ser confiable
    for i in range(150, 250):
        calidad = ventana.agregar(CON_ROSTRO, 120.0, i / 10)
    assert calidad["confiable"] is True


def test_ventana_avisa_poca_luz():
    ventana = VentanaCalidad(segundos_ventana=10)
    # Rostro detectado pero imagen oscura (brillo 30)
    for i in range(50):
        calidad = ventana.agregar(CON_ROSTRO, 30.0, i / 10)
    assert calidad == {"confiable": False, "motivo": "poca_luz"}


def test_ventana_usa_el_valor_de_config_por_defecto():
    # Sin indicar la duración, usa VENTANA_CALIDAD_S de config.py
    assert VentanaCalidad().segundos_ventana == config.VENTANA_CALIDAD_S

# ------------------------------------------------------------------
# PERCLOS del minuto (E2-10, issue #84)
# ------------------------------------------------------------------

# Prueba 1: el PERCLOS se calcula solo con los cuadros que tienen rostro
def test_perclos_cuenta_solo_los_cuadros_con_rostro():
    # Acumulador nuevo para la sesión de prueba
    acumulador = AcumuladorMinuto(INICIO)
    # 10 cuadros con rostro y el ojo cerrado
    for s in range(10):
        acumulador.agregar(CON_ROSTRO, 100.0, s, cerrado=True)
    # 30 cuadros con rostro y el ojo abierto
    for s in range(10, 40):
        acumulador.agregar(CON_ROSTRO, 100.0, s)
    # 20 cuadros sin rostro: no cuentan, aunque lleguen con cerrado=True
    for s in range(40, 60):
        acumulador.agregar(SIN_ROSTRO, 100.0, s, cerrado=True)
    # 10 cerrados de 40 con rostro = 25.0 %
    assert acumulador.cerrar()["perclos"] == 25.0


# Prueba 2: un minuto sin rostro no tiene PERCLOS
def test_perclos_sin_rostro_es_none():
    # Acumulador nuevo para la sesión de prueba
    acumulador = AcumuladorMinuto(INICIO)
    # 10 cuadros sin rostro: no hay ojos que medir
    for s in range(10):
        acumulador.agregar(SIN_ROSTRO, 100.0, s)
    # El PERCLOS queda vacío (None), no en 0
    assert acumulador.cerrar()["perclos"] is None


# Prueba 3: cada minuto empieza su PERCLOS desde cero
def test_perclos_se_reinicia_en_cada_minuto():
    # Acumulador nuevo para la sesión de prueba
    acumulador = AcumuladorMinuto(INICIO)
    # Minuto 0: 6 cuadros, los 3 primeros cerrados (50 %)
    for s in range(6):
        acumulador.agregar(CON_ROSTRO, 100.0, s, cerrado=s < 3)
    # El primer cuadro del minuto 1 entrega el minuto 0
    assert acumulador.agregar(CON_ROSTRO, 100.0, 60)["perclos"] == 50.0
    # Minuto 1: 1 cerrado de 3 cuadros (el del segundo 60 venía abierto)
    acumulador.agregar(CON_ROSTRO, 100.0, 61, cerrado=True)
    acumulador.agregar(CON_ROSTRO, 100.0, 62)
    # 1 de 3 = 33.3 % (redondeado a 1 decimal)
    assert acumulador.cerrar()["perclos"] == 33.3


# ------------------------------------------------------------------
# Índice de fatiga en vivo (D-22): PERCLOS de los últimos segundos
# ------------------------------------------------------------------

# Prueba: antes de los segundos mínimos, el índice dice "midiendo"
def test_fatiga_midiendo_al_empezar():
    ventana = VentanaFatiga(segundos_ventana=60, minimo_segundos=20)
    # 10 s de cuadros: menos que el mínimo
    for s in range(11):
        resultado = ventana.agregar(CON_ROSTRO, False, s)
    assert resultado == {"perclos": None, "nivel": "midiendo", "segundos": 10}


# Prueba: PERCLOS y nivel del semáforo (normal, atención y fatiga)
def test_fatiga_niveles_del_semaforo():
    # Un cuadro por segundo durante 100 s; cerrado = porcentaje de cuadros cerrados que se quiere
    for pct, nivel in ((5, "normal"), (10, "atencion"), (20, "fatiga")):
        ventana = VentanaFatiga(segundos_ventana=100, minimo_segundos=20)
        for s in range(100):
            resultado = ventana.agregar(CON_ROSTRO, s < pct, s)
        assert resultado["perclos"] == pct
        assert resultado["nivel"] == nivel


# Prueba: solo cuenta los últimos segundos de la ventana
def test_fatiga_olvida_lo_que_sale_de_la_ventana():
    ventana = VentanaFatiga(segundos_ventana=60, minimo_segundos=20)
    # Primeros 60 s con el ojo cerrado; después 60 s abierto
    for s in range(120):
        resultado = ventana.agregar(CON_ROSTRO, s < 60, s)
    # En los últimos 60 s no hubo cierres
    assert resultado["perclos"] == 0.0
    assert resultado["nivel"] == "normal"


# Prueba: sin rostro no hay índice, y un cierre sin rostro no cuenta
def test_fatiga_sin_rostro():
    ventana = VentanaFatiga(segundos_ventana=60, minimo_segundos=20)
    for s in range(30):
        resultado = ventana.agregar(SIN_ROSTRO, True, s)
    assert resultado["perclos"] is None
    assert resultado["nivel"] == "sin_rostro"
