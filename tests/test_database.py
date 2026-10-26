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