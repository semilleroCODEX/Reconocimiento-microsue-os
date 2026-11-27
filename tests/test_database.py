"""Pruebas de database.py (frente B): PT-12 y PT-13 de docs/06_plan_de_pruebas.md.

Cada prueba usa una base de datos temporal, nunca data/somnus.db.
"""

# sqlite3 permite leer la base de datos directamente para comprobar lo guardado
import sqlite3

# pytest entrega la carpeta temporal tmp_path a cada prueba
import pytest

# Módulo que se está probando
import database


@pytest.fixture
def ruta_bd(tmp_path):
    # Crea una base de datos temporal con las tres tablas; pytest la borra al terminar
    ruta = tmp_path / "prueba.db"
    database.crear_tablas(ruta)
    # Entrega la ruta a la prueba que la pida
    return ruta


def test_pt12_crear_y_cerrar_sesion(ruta_bd):
    # PT-12: crea una sesión con los alias ficticios y umbrales por defecto
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    # El id devuelto debe ser un número entero
    assert isinstance(sesion_id, int)

    # Lee la sesión directamente de la base de datos
    conexion = sqlite3.connect(ruta_bd)
    inicio, fin, alias = conexion.execute(
        "SELECT inicio, fin, alias_conductor FROM sesion WHERE id = ?", (sesion_id,)
    ).fetchone()
    conexion.close()
    # Recién creada: tiene inicio, todavía no tiene fin y guarda el alias ficticio
    assert inicio is not None
    assert fin is None
    assert alias == "Conductor de prueba"

    # Cierra la sesión
    database.cerrar_sesion(ruta_bd, sesion_id)

    # Vuelve a leer la columna fin
    conexion = sqlite3.connect(ruta_bd)
    (fin,) = conexion.execute("SELECT fin FROM sesion WHERE id = ?", (sesion_id,)).fetchone()
    conexion.close()
    # Resultado esperado de PT-12: fin queda registrado
    assert fin is not None


def test_pt13_registrar_y_cerrar_evento(ruta_bd):
    # Un evento siempre pertenece a una sesión: primero se crea una
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    # PT-13: registra el inicio de un evento en esa sesión
    evento_id = database.registrar_evento(ruta_bd, sesion_id, "2026-10-26 08:15:00")
    # Cierra el evento con su duración y su EAR mínimo
    database.cerrar_evento(ruta_bd, evento_id, 2.53, 0.128)

    # Lee el evento directamente de la base de datos
    conexion = sqlite3.connect(ruta_bd)
    fila = conexion.execute(
        "SELECT sesion_id, inicio, duracion_s, ear_minimo FROM evento WHERE id = ?", (evento_id,)
    ).fetchone()
    conexion.close()
    # Resultado esperado de PT-13: los valores recuperados son iguales a los guardados
    assert fila == (sesion_id, "2026-10-26 08:15:00", 2.53, 0.128)


def test_evento_sin_sesion_es_rechazado(ruta_bd):
    # Con PRAGMA foreign_keys = ON, un evento de una sesión que no existe (id 999) debe fallar
    with pytest.raises(sqlite3.IntegrityError):
        database.registrar_evento(ruta_bd, 999, "2026-10-26 08:15:00")

def test_pt14_registrar_notificacion_n3(ruta_bd):
    # Crea una sesión y un evento para asociar la notificación
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    evento_id = database.registrar_evento(ruta_bd, sesion_id, "2026-10-26 10:05:30")
    # PT-14: registra una notificación N3 (correo simulado)
    database.registrar_notificacion(
        ruta_bd, evento_id, "N3", "correo_simulado", "Correo simulado", "pendiente_verificacion"
    )
    # Lee la notificación guardada
    conexion = sqlite3.connect(ruta_bd)
    tipo, estado = conexion.execute(
        "SELECT tipo, estado FROM notificacion WHERE evento_id = ?", (evento_id,)
    ).fetchone()
    conexion.close()
    # Resultado esperado de PT-14
    assert tipo == "correo_simulado"
    assert estado == "pendiente_verificacion"


def test_pt15_resumen_sin_eventos(ruta_bd):
    # PT-15: una sesión recién creada, sin eventos
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    resumen = database.obtener_resumen(ruta_bd, sesion_id)
    # Resultado esperado: ceros y "Sin eventos", sin errores
    assert resumen["total_eventos"] == 0
    assert resumen["duracion_promedio"] == 0.0
    assert resumen["duracion_maxima"] == 0.0
    assert resumen["ear_minimo"] == 0.0
    assert resumen["nivel_maximo"] is None
    assert resumen["mensaje"] == "Sin eventos"
    assert resumen["estado"] == "en curso"


def test_pt16_resumen_con_ejemplo(ruta_bd):
    # PT-16: los 4 eventos del ejemplo de docs/05, sección 4, con sus alertas
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    ejemplo = [
        ("10:00:05", 2.58, 0.142, ["N1"]),
        ("10:01:40", 2.10, 0.135, ["N1"]),
        ("10:03:10", 3.05, 0.150, ["N1", "N2"]),
        ("10:05:30", 2.40, 0.128, ["N1", "N3"]),
    ]
    # Tipo y estado de cada nivel, como los guarda el sistema
    tipos = {
        "N1": ("alarma", "emitida"),
        "N2": ("llamada_simulada", "emitida"),
        "N3": ("correo_simulado", "pendiente_verificacion"),
    }
    # Guarda cada evento con sus notificaciones
    for hora, duracion, ear, niveles in ejemplo:
        evento_id = database.registrar_evento(ruta_bd, sesion_id, f"2026-10-26 {hora}")
        database.cerrar_evento(ruta_bd, evento_id, duracion, ear)
        for nivel in niveles:
            tipo, estado = tipos[nivel]
            database.registrar_notificacion(ruta_bd, evento_id, nivel, tipo, "Prueba", estado)

    resumen = database.obtener_resumen(ruta_bd, sesion_id)
    # Resultado esperado de PT-16
    assert resumen["total_eventos"] == 4
    assert resumen["duracion_promedio"] == 2.53
    assert resumen["duracion_maxima"] == 3.05
    assert resumen["ear_minimo"] == 0.128
    assert resumen["nivel_maximo"] == "N3"
    # El historial viene ordenado por hora (RF-17)
    assert [e["hora"] for e in resumen["eventos"]] == ["10:00:05", "10:01:40", "10:03:10", "10:05:30"]


def test_ultima_sesion(ruta_bd):
    # Sin sesiones devuelve None
    assert database.obtener_ultima_sesion(ruta_bd) is None
    # Con dos sesiones devuelve la más reciente
    database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    segunda = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    assert database.obtener_ultima_sesion(ruta_bd) == segunda


def test_historial_alertas_para_el_monitor(ruta_bd):
    # Crea una sesión con dos eventos y una N1 y una N2
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    evento_1 = database.registrar_evento(ruta_bd, sesion_id, "2026-10-26 10:00:05")
    evento_2 = database.registrar_evento(ruta_bd, sesion_id, "2026-10-26 10:01:40")
    database.registrar_notificacion(ruta_bd, evento_1, "N1", "alarma", "Alarma", "emitida")
    database.registrar_notificacion(ruta_bd, evento_2, "N2", "llamada_simulada", "Pausa", "emitida")

    eventos, notificaciones = database.obtener_historial_alertas(ruta_bd, sesion_id)
    # Los eventos llegan como datetime, en orden
    assert [e.strftime("%H:%M:%S") for e in eventos] == ["10:00:05", "10:01:40"]
    # Solo llegan N2 y N3, como tuplas (nivel, datetime); la N1 no participa en el escalamiento
    assert len(notificaciones) == 1
    assert notificaciones[0][0] == "N2"


def test_resumen_incluye_notificaciones(ruta_bd):
    # Una sesión con un evento y su correo simulado N3
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    evento_id = database.registrar_evento(ruta_bd, sesion_id, "2026-10-26 10:05:30")
    database.cerrar_evento(ruta_bd, evento_id, 2.40, 0.128)
    database.registrar_notificacion(
        ruta_bd, evento_id, "N3", "correo_simulado", "Texto del correo", "pendiente_verificacion"
    )
    resumen = database.obtener_resumen(ruta_bd, sesion_id)
    # El panel recibe la notificación con su nivel, tipo, contenido y estado (#14)
    assert len(resumen["notificaciones"]) == 1
    assert resumen["notificaciones"][0]["nivel"] == "N3"
    assert resumen["notificaciones"][0]["contenido"] == "Texto del correo"
    assert resumen["notificaciones"][0]["estado"] == "pendiente_verificacion"

def test_resumen_ignora_el_evento_abierto(ruta_bd):
    # Una sesión con un evento cerrado y otro abierto (los ojos siguen cerrados, sin duración todavía)
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    cerrado = database.registrar_evento(ruta_bd, sesion_id, "2026-10-28 10:00:00")
    database.cerrar_evento(ruta_bd, cerrado, 2.50, 0.120)
    database.registrar_evento(ruta_bd, sesion_id, "2026-10-28 10:01:00")
    # El panel pide el resumen mientras el segundo evento sigue abierto: no debe fallar
    resumen = database.obtener_resumen(ruta_bd, sesion_id)
    # Solo cuenta el evento cerrado; el abierto aparece cuando el monitor lo cierre
    assert resumen["total_eventos"] == 1
    assert resumen["duracion_promedio"] == 2.5
    # Con un solo evento, el mensaje va en singular
    assert resumen["mensaje"] == "1 evento registrado"

def test_un_error_no_deja_bloqueada_la_base(ruta_bd):
    # Una sesión con un evento abierto
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    evento_id = database.registrar_evento(ruta_bd, sesion_id, "2026-10-30 10:00:00")
    # Un nivel que no existe ("N4") debe ser rechazado por la regla CHECK de la tabla
    with pytest.raises(sqlite3.IntegrityError):
        database.registrar_notificacion(ruta_bd, evento_id, "N4", "alarma", "Prueba", "emitida")
    # Después del error, la base debe seguir aceptando escrituras (no puede quedar bloqueada)
    database.cerrar_evento(ruta_bd, evento_id, 2.50, 0.120)
    resumen = database.obtener_resumen(ruta_bd, sesion_id)
    assert resumen["total_eventos"] == 1


def test_cerrar_evento_redondea_los_valores(ruta_bd):
    # La duración se guarda con 2 decimales y el EAR con 3 (diccionario de datos, docs/04)
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    evento_id = database.registrar_evento(ruta_bd, sesion_id, "2026-10-30 10:00:00")
    database.cerrar_evento(ruta_bd, evento_id, 2.456, 0.12345)
    conexion = sqlite3.connect(ruta_bd)
    fila = conexion.execute("SELECT duracion_s, ear_minimo FROM evento WHERE id = ?", (evento_id,)).fetchone()
    conexion.close()
    assert fila == (2.46, 0.123)


def test_resumen_de_una_sesion_que_no_existe(ruta_bd):
    # Pedir el resumen de una sesión inexistente devuelve None en lugar de fallar
    assert database.obtener_resumen(ruta_bd, 999) is None


# ------------------------------------------------------------------
# Sprint 4, issue #77: resumen por minuto y señal de la sesión (E2-08)
# ------------------------------------------------------------------

def _minuto(numero, pct_rostro=100.0, confiable=1):
    # Minuto de ejemplo con los campos que entrega metricas.AcumuladorMinuto
    return {
        "numero": numero,
        "inicio": f"2026-11-21 15:0{numero}:00",
        "cuadros": 60,
        "pct_rostro": pct_rostro,
        "brillo_promedio": 100.0,
        "parpadeo_promedio": 0.1,
        "ear_promedio": 0.3,
        "confiable": confiable,
    }


def _columnas(ruta, tabla):
    # Devuelve los nombres de las columnas de una tabla
    conexion = sqlite3.connect(ruta)
    columnas = [fila[1] for fila in conexion.execute(f"PRAGMA table_info({tabla})")]
    conexion.close()
    return columnas


def test_tablas_nuevas_del_sprint_4(ruta_bd):
    # La tabla resumen_minuto existe y la sesión tiene la señal y el umbral
    assert "confiable" in _columnas(ruta_bd, "resumen_minuto")
    assert "senal_cierre" in _columnas(ruta_bd, "sesion")
    assert "umbral_parpadeo" in _columnas(ruta_bd, "sesion")


def test_crear_tablas_dos_veces_no_falla(ruta_bd):
    # El monitor llama a crear_tablas cada vez que arranca: la segunda vez no debe dar error
    database.crear_tablas(ruta_bd)
    assert _columnas(ruta_bd, "sesion").count("senal_cierre") == 1


def test_base_vieja_recibe_las_columnas_nuevas(tmp_path):
    # Base creada antes del Sprint 4: tabla sesion sin las columnas nuevas y con una sesión guardada
    ruta = tmp_path / "vieja.db"
    conexion = sqlite3.connect(ruta)
    conexion.execute(
        "CREATE TABLE sesion (id INTEGER PRIMARY KEY, inicio TEXT NOT NULL, fin TEXT, "
        "alias_conductor TEXT NOT NULL, alias_vehiculo TEXT NOT NULL, umbral_ear REAL NOT NULL, "
        "umbral_segundos REAL NOT NULL, fuente TEXT NOT NULL)"
    )
    conexion.execute(
        "INSERT INTO sesion (inicio, alias_conductor, alias_vehiculo, umbral_ear, umbral_segundos, fuente) "
        "VALUES ('2026-10-27 10:00:00', 'Conductor de prueba', 'DEMO-001', 0.21, 2.0, 'camara')"
    )
    conexion.commit()
    conexion.close()
    # Al arrancar el monitor con esa base, crear_tablas agrega lo que falta
    database.crear_tablas(ruta)
    # La sesión vieja sigue ahí, con la señal vacía, y el resumen funciona
    resumen = database.obtener_resumen(ruta, 1)
    assert resumen["senal_cierre"] is None
    assert resumen["por_minuto"] == []


def test_sesion_guarda_senal_y_umbral(ruta_bd):
    # El monitor envía la señal y el umbral vigentes (D-17, D-19)
    sesion_id = database.crear_sesion(
        ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara",
        senal_cierre="parpadeo", umbral_parpadeo=0.64,
    )
    resumen = database.obtener_resumen(ruta_bd, sesion_id)
    assert resumen["senal_cierre"] == "parpadeo"
    assert resumen["umbral_parpadeo"] == 0.64


def test_resumen_por_minuto_ordenado(ruta_bd):
    sesion_id = database.crear_sesion(ruta_bd, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara")
    # Guarda los minutos 1 y 0, en desorden
    database.registrar_resumen_minuto(ruta_bd, sesion_id, _minuto(1, pct_rostro=40.0, confiable=0))
    minuto_id = database.registrar_resumen_minuto(ruta_bd, sesion_id, _minuto(0))
    # Devuelve el id del minuto como número entero
    assert isinstance(minuto_id, int)
    # El resumen los entrega ordenados por número de minuto, con los mismos campos
    por_minuto = database.obtener_resumen(ruta_bd, sesion_id)["por_minuto"]
    assert [m["numero"] for m in por_minuto] == [0, 1]
    # Sin perclos en el minuto, la columna queda vacía (E2-10, #85)
    assert por_minuto[0] == {**_minuto(0), "perclos": None}
    assert por_minuto[1]["confiable"] == 0


def test_minuto_de_una_sesion_inexistente_es_rechazado(ruta_bd):
    # Las llaves foráneas impiden guardar minutos de una sesión que no existe
    with pytest.raises(sqlite3.IntegrityError):
        database.registrar_resumen_minuto(ruta_bd, 999, _minuto(0))

# ------------------------------------------------------------------
# Sprint 5, issue #85: PERCLOS por minuto y analítica de la sesión (E2-10, docs/05 sección 1d)
# ------------------------------------------------------------------

from datetime import datetime


def _sesion_fija(ruta, inicio="2026-11-21 15:00:00", fin=None):
    # Sesión con inicio (y fin) conocidos, para que los cálculos de tiempo den números exactos
    sesion_id = database.crear_sesion(ruta, "Conductor de prueba", "DEMO-001", 0.21, 2.0, "camara",
                                      inicio=inicio)
    if fin:
        database.cerrar_sesion(ruta, sesion_id, fin=fin)
    return sesion_id


def _evento(ruta, sesion_id, inicio):
    # Evento cerrado de 2.5 s
    evento_id = database.registrar_evento(ruta, sesion_id, inicio)
    database.cerrar_evento(ruta, evento_id, 2.5, 0.15)


def test_minuto_guarda_perclos(ruta_bd):
    # El monitor envía el perclos del minuto (E2-10) y obtener_resumen lo devuelve
    sesion_id = _sesion_fija(ruta_bd)
    database.registrar_resumen_minuto(ruta_bd, sesion_id, {**_minuto(0), "perclos": 13.9})
    assert database.obtener_resumen(ruta_bd, sesion_id)["por_minuto"][0]["perclos"] == 13.9


def test_base_vieja_recibe_la_columna_perclos(ruta_bd):
    # crear_tablas agrega la columna sin duplicarla
    database.crear_tablas(ruta_bd)
    assert _columnas(ruta_bd, "resumen_minuto").count("perclos") == 1


def test_analitica_con_ejemplo(ruta_bd):
    # Sesión de 30 minutos, 3 eventos y el primero a los 4.5 minutos
    sesion_id = _sesion_fija(ruta_bd, fin="2026-11-21 15:30:00")
    for hora in ("15:04:30", "15:12:00", "15:20:00"):
        _evento(ruta_bd, sesion_id, f"2026-11-21 {hora}")
    # PERCLOS ponderado: minuto 0 con 100 cuadros con rostro y 2 %, minuto 1 con 50 y 8 %
    database.registrar_resumen_minuto(ruta_bd, sesion_id,
                                      {**_minuto(0), "cuadros": 100, "pct_rostro": 100.0, "perclos": 2.0})
    database.registrar_resumen_minuto(ruta_bd, sesion_id,
                                      {**_minuto(1), "cuadros": 100, "pct_rostro": 50.0, "perclos": 8.0})
    analitica = database.obtener_resumen(ruta_bd, sesion_id)["analitica"]
    # (2 x 100 + 8 x 50) / 150 = 4.0
    assert analitica["perclos"] == 4.0
    # 3 eventos en media hora = 6 por hora
    assert analitica["eventos_por_hora"] == 6.0
    assert analitica["minutos_hasta_primer_evento"] == 4.5


def test_analitica_sesion_sin_eventos(ruta_bd):
    # Sin eventos: 0 por hora y sin primer evento; sin minutos: PERCLOS vacío
    sesion_id = _sesion_fija(ruta_bd, fin="2026-11-21 15:10:00")
    analitica = database.obtener_resumen(ruta_bd, sesion_id)["analitica"]
    assert analitica == {"perclos": None, "eventos_por_hora": 0.0, "minutos_hasta_primer_evento": None}


def test_analitica_sesion_de_menos_de_un_minuto(ruta_bd):
    # 40 segundos: los eventos por hora quedan vacíos para no dar un número engañoso
    sesion_id = _sesion_fija(ruta_bd, fin="2026-11-21 15:00:40")
    _evento(ruta_bd, sesion_id, "2026-11-21 15:00:10")
    analitica = database.obtener_resumen(ruta_bd, sesion_id)["analitica"]
    assert analitica["eventos_por_hora"] is None
    assert analitica["minutos_hasta_primer_evento"] == 0.2


def test_analitica_minuto_sin_rostro_no_cuenta(ruta_bd):
    # Un minuto con perclos None (sin rostro) no entra en el promedio
    sesion_id = _sesion_fija(ruta_bd, fin="2026-11-21 15:02:00")
    database.registrar_resumen_minuto(ruta_bd, sesion_id, {**_minuto(0), "perclos": 5.0})
    database.registrar_resumen_minuto(ruta_bd, sesion_id, {**_minuto(1), "pct_rostro": 0.0, "perclos": None})
    assert database.obtener_resumen(ruta_bd, sesion_id)["analitica"]["perclos"] == 5.0


def test_analitica_sesion_en_curso_usa_la_hora_actual():
    # Sesión sin fin: se mide hasta "ahora" (2 horas después), 4 eventos = 2 por hora
    analitica = database.calcular_analitica(
        "2026-11-21 15:00:00", None,
        ["2026-11-21 15:30:00", "2026-11-21 16:00:00", "2026-11-21 16:10:00", "2026-11-21 16:50:00"],
        [], ahora=datetime(2026, 11, 21, 17, 0, 0),
    )
    assert analitica["eventos_por_hora"] == 2.0
    assert analitica["minutos_hasta_primer_evento"] == 30.0


# ------------------------------------------------------------------
# Sprint 5, issue #86: verificación de cada N3 (E2-11)
# ------------------------------------------------------------------

def _notificaciones_n2_y_n3(ruta):
    # Sesión con un evento que generó una N2 y una N3; devuelve sus ids
    sesion_id = _sesion_fija(ruta)
    evento_id = database.registrar_evento(ruta, sesion_id, "2026-11-21 15:05:00")
    database.cerrar_evento(ruta, evento_id, 2.5, 0.15)
    id_n2 = database.registrar_notificacion(ruta, evento_id, "N2", "llamada_simulada", "Llamada", "emitida")
    id_n3 = database.registrar_notificacion(ruta, evento_id, "N3", "correo_simulado", "Correo",
                                            "pendiente_verificacion")
    return sesion_id, id_n2, id_n3


def _n3_del_resumen(ruta, sesion_id):
    # Busca la N3 dentro de resumen["notificaciones"]
    return [n for n in database.obtener_resumen(ruta, sesion_id)["notificaciones"] if n["nivel"] == "N3"][0]


def test_n3_empieza_pendiente_y_trae_su_id(ruta_bd):
    # Sin verificar, la columna está vacía (pendiente) y el panel recibe el id para los botones
    sesion_id, _, id_n3 = _notificaciones_n2_y_n3(ruta_bd)
    n3 = _n3_del_resumen(ruta_bd, sesion_id)
    assert n3["id"] == id_n3
    assert n3["verificacion"] is None


def test_registrar_verificacion_confirmada_y_corregir(ruta_bd):
    sesion_id, _, id_n3 = _notificaciones_n2_y_n3(ruta_bd)
    database.registrar_verificacion(ruta_bd, id_n3, "confirmada")
    assert _n3_del_resumen(ruta_bd, sesion_id)["verificacion"] == "confirmada"
    # El supervisor puede corregir su respuesta
    database.registrar_verificacion(ruta_bd, id_n3, "falsa_alarma")
    assert _n3_del_resumen(ruta_bd, sesion_id)["verificacion"] == "falsa_alarma"


def test_verificacion_rechaza_valores_no_permitidos(ruta_bd):
    sesion_id, _, id_n3 = _notificaciones_n2_y_n3(ruta_bd)
    for valor in ("Confirmada", "pendiente", "", None):
        with pytest.raises(ValueError):
            database.registrar_verificacion(ruta_bd, id_n3, valor)
    # Nada quedó guardado
    assert _n3_del_resumen(ruta_bd, sesion_id)["verificacion"] is None


def test_verificacion_solo_para_n3(ruta_bd):
    # Una N2 no se verifica, y una notificación que no existe tampoco
    _, id_n2, _ = _notificaciones_n2_y_n3(ruta_bd)
    with pytest.raises(ValueError):
        database.registrar_verificacion(ruta_bd, id_n2, "confirmada")
    with pytest.raises(ValueError):
        database.registrar_verificacion(ruta_bd, 999, "confirmada")


def test_base_vieja_recibe_la_columna_verificacion(ruta_bd):
    database.crear_tablas(ruta_bd)
    assert _columnas(ruta_bd, "notificacion").count("verificacion") == 1

    # Prueba: la notificación guarda la fecha que se le pasa (D-22, para datos_demo.py)
def test_notificacion_guarda_la_fecha_que_recibe(ruta_bd):
    # Sesión y evento con fecha fija
    sesion_id = _sesion_fija(ruta_bd)
    evento_id = database.registrar_evento(ruta_bd, sesion_id, "2026-11-21 15:00:05")
    # Notificación con la misma fecha del evento
    database.registrar_notificacion(ruta_bd, evento_id, "N1", "alarma", "Prueba", "emitida",
                                    fecha="2026-11-21 15:00:05")
    # El resumen la entrega con esa fecha y no con la hora actual
    notificacion = database.obtener_resumen(ruta_bd, sesion_id)["notificaciones"][0]
    assert notificacion["fecha"] == "2026-11-21 15:00:05"
