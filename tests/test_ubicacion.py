"""Pruebas de ubicacion.py y de la N2 con punto seguro (E3-09, issue #79).

Los puntos de estas pruebas son ficticios y solo viven en un CSV temporal.
"""

import pytest

import alerts
import config
import database
import ubicacion

CSV_PRUEBA = (
    "nombre,tipo,latitud,longitud,osm_id\n"
    "Punto Norte,estacion,5.200,-73.683,1\n"
    "Punto Cerca,peaje,5.150,-73.683,2\n"
    "Punto Raro,hotel,5.146,-73.683,3\n"
    "Punto Roto,estacion,no_es_numero,-73.683,4\n"
)


@pytest.fixture
def ruta_csv(tmp_path):
    ruta = tmp_path / "puntos.csv"
    ruta.write_text(CSV_PRUEBA, encoding="utf-8")
    return ruta


def test_ubicacion_simulada_por_defecto():
    pos = ubicacion.obtener_ubicacion()
    assert pos == {"latitud": 5.146, "longitud": -73.683, "fuente": "simulada"}
    # La ubicación de Windows (#81) todavía no existe: devuelve la simulada
    assert ubicacion.obtener_ubicacion("windows")["fuente"] == "simulada"


def test_distancia_un_grado_de_latitud():
    # Un grado de latitud mide unos 111.2 km
    assert ubicacion.distancia_km(5.0, -73.0, 6.0, -73.0) == pytest.approx(111.2, abs=0.1)
    assert ubicacion.distancia_km(5.1, -73.6, 5.1, -73.6) == 0


def test_punto_mas_cercano_ignora_filas_invalidas(ruta_csv):
    # "Punto Raro" está justo en la ubicación, pero su tipo no es permitido; "Punto Roto" no tiene latitud
    punto = ubicacion.punto_seguro_cercano(5.146, -73.683, ruta_csv)
    assert punto == {"nombre": "Punto Cerca", "tipo": "peaje", "distancia_km": 0.4}


def test_sin_puntos_devuelve_none(tmp_path):
    vacio = tmp_path / "vacio.csv"
    vacio.write_text("nombre,tipo,latitud,longitud,osm_id\n", encoding="utf-8")
    assert ubicacion.punto_seguro_cercano(5.146, -73.683, vacio) is None
    assert ubicacion.punto_seguro_cercano(5.146, -73.683, tmp_path / "no_existe.csv") is None


def test_llamada_con_y_sin_punto_seguro():
    # Sin punto, la llamada queda igual que antes
    assert alerts.contenido_llamada() == config.MENSAJE_PAUSA
    texto = alerts.contenido_llamada({"nombre": "Punto Cerca", "tipo": "peaje", "distancia_km": 0.4})
    assert texto.startswith(config.MENSAJE_PAUSA)
    assert "El punto seguro más cercano es Punto Cerca (peaje, a 0.4 km)." in texto


def test_n2_guarda_ubicacion_y_punto_seguro(tmp_path):
    ruta = tmp_path / "prueba.db"
    database.crear_tablas(ruta)
    sesion_id = database.crear_sesion(ruta, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    evento_id = database.registrar_evento(ruta, sesion_id, "2026-11-25 10:00:00")
    database.cerrar_evento(ruta, evento_id, 2.5, 0.15)
    punto = {"nombre": "Punto Cerca", "tipo": "peaje", "distancia_km": 0.4}
    database.registrar_notificacion(ruta, evento_id, "N1", "alarma", "Alarma", "emitida")
    database.registrar_notificacion(ruta, evento_id, "N2", "llamada_simulada", alerts.contenido_llamada(punto),
                                    "emitida", ubicacion=ubicacion.obtener_ubicacion(), punto_seguro=punto)
    n1, n2 = database.obtener_resumen(ruta, sesion_id)["notificaciones"]
    assert n2["fuente_ubicacion"] == "simulada"
    assert n2["punto_seguro"] == "Punto Cerca (peaje, 0.4 km)"
    # La N1 no lleva ubicación
    assert n1["fuente_ubicacion"] is None and n1["punto_seguro"] is None
