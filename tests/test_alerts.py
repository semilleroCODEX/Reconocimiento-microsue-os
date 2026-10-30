"""Pruebas de alerts.py (frente B): PT-06 a PT-11 de docs/06_plan_de_pruebas.md."""

# datetime crea fechas exactas para las pruebas
from datetime import datetime

# Módulo que se está probando
import alerts


def hora(texto):
    # Convierte "10:00:05" en una fecha completa del día de la prueba
    return datetime.strptime(f"2026-10-26 {texto}", "%Y-%m-%d %H:%M:%S")


def test_pt06_dos_eventos_no_escalan():
    # PT-06: solo 2 eventos en 5 minutos
    eventos = [hora("10:00:00"), hora("10:02:00")]
    # Resultado esperado: no hay escalamiento
    assert alerts.evaluar_nivel(eventos, [], hora("10:02:00")) is None


def test_pt07_tres_eventos_en_cinco_minutos_dan_n2():
    # PT-07: 3 eventos dentro de 5 minutos
    eventos = [hora("10:00:00"), hora("10:02:00"), hora("10:04:00")]
    # Resultado esperado: llamada simulada (N2)
    assert alerts.evaluar_nivel(eventos, [], hora("10:04:00")) == "N2"


def test_pt08_primer_evento_fuera_de_la_ventana():
    # PT-08: 3 eventos en 7 minutos; el primero queda fuera de la ventana de 5
    eventos = [hora("10:00:00"), hora("10:04:00"), hora("10:07:00")]
    # Resultado esperado: solo 2 cuentan, no hay N2
    assert alerts.evaluar_nivel(eventos, [], hora("10:07:00")) is None


def test_pt09_evento_despues_de_n2_da_n3():
    # PT-09: un evento nuevo 2 minutos después de una N2
    eventos = [hora("10:00:00"), hora("10:01:00"), hora("10:02:00"), hora("10:04:00")]
    notificaciones = [("N2", hora("10:02:00"))]
    # Resultado esperado: correo simulado (N3)
    assert alerts.evaluar_nivel(eventos, notificaciones, hora("10:04:00")) == "N3"


def test_pt10_secuencia_del_ejemplo():
    # PT-10: los 4 eventos del ejemplo de docs/05, sección 4, uno por uno
    horas = [hora("10:00:05"), hora("10:01:40"), hora("10:03:10"), hora("10:05:30")]
    eventos = []
    notificaciones = []
    resultados = []
    for momento in horas:
        # Llega un evento nuevo
        eventos.append(momento)
        # Se evalúa el nivel y, si hay alerta, se guarda como notificación
        nivel = alerts.evaluar_nivel(eventos, notificaciones, momento)
        if nivel is not None:
            notificaciones.append((nivel, momento))
        resultados.append(nivel)
    # Resultado esperado: N2 en el evento 3 y N3 en el evento 4
    assert resultados == [None, None, "N2", "N3"]


def test_pt11_enfriamiento_despues_de_n3():
    # PT-11: N2 a las 10:03:10, N3 a las 10:05:00 y un evento nuevo 3 minutos después de la N3
    eventos = [hora("10:00:05"), hora("10:01:40"), hora("10:03:10"), hora("10:05:00"), hora("10:08:00")]
    notificaciones = [("N2", hora("10:03:10")), ("N3", hora("10:05:00"))]
    # Resultado esperado: None; N3 y N2 siguen en enfriamiento, no se repiten (RN-07)
    assert alerts.evaluar_nivel(eventos, notificaciones, hora("10:08:00")) is None

def test_contenido_llamada_usa_el_mensaje_de_pausa():
    # La llamada simulada (N2) recomienda detenerse y hacer una pausa activa (RN-08)
    assert "pausa activa" in alerts.contenido_llamada()


def test_contenido_correo_sigue_la_plantilla():
    # Correo simulado (N3) del evento 4 del ejemplo de docs/05
    correo = alerts.contenido_correo(hora("10:05:30"), 0.128, 2.4)
    # Debe tener el asunto, los alias ficticios, los datos del evento y el estado
    assert correo.startswith("Asunto: ALERTA DE POSIBLE MICROSUEÑO – Vehículo DEMO-001")
    assert "Conductor: Conductor de prueba" in correo
    assert "Fecha y hora: 2026-10-26 10:05:30" in correo
    assert "EAR mínimo: 0.128" in correo
    assert "Duración de ojos cerrados: 2.40 s" in correo
    assert "Estado: PENDIENTE DE VERIFICACIÓN" in correo
    # Debe aclarar que es un prototipo y que no se envió
    assert "No se ha enviado a ningún destinatario." in correo

def test_borde_n2_con_el_tercer_evento_justo_a_los_5_minutos():
    # La ventana de N2 incluye el borde: 3 eventos en exactamente 5:00 todavía cuentan (RN-05)
    eventos = [hora("10:00:00"), hora("10:02:00"), hora("10:05:00")]
    assert alerts.evaluar_nivel(eventos, [], hora("10:05:00")) == "N2"


def test_borde_n2_un_segundo_despues_de_la_ventana():
    # A las 5:01 el primer evento ya salió de la ventana: solo cuentan 2
    eventos = [hora("10:00:00"), hora("10:02:00"), hora("10:05:01")]
    assert alerts.evaluar_nivel(eventos, [], hora("10:05:01")) is None


def test_borde_n3_justo_a_los_5_minutos_de_la_n2():
    # Un evento exactamente 5:00 después de la N2 todavía escala a N3 (RN-06)
    assert alerts.evaluar_nivel([hora("10:10:00")], [("N2", hora("10:05:00"))], hora("10:10:00")) == "N3"


def test_borde_n3_un_segundo_despues_de_la_ventana():
    # A las 5:01 de la N2 ya no hay escalamiento a N3
    assert alerts.evaluar_nivel([hora("10:10:01")], [("N2", hora("10:05:00"))], hora("10:10:01")) is None