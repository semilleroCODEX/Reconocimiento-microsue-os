"""Pruebas de scripts/datos_demo.py: la sesión de ejemplo trae señal, umbral y minutos (#77)."""

# sys y Path permiten importar el script desde la carpeta scripts/
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import config
import database
import datos_demo


def test_sesion_demo_trae_senal_umbral_y_minutos(tmp_path, monkeypatch):
    # Usa una base de datos temporal para no tocar data/somnus.db
    ruta = tmp_path / "demo.db"
    monkeypatch.setattr(config, "RUTA_BD", ruta)
    datos_demo.main()
    resumen = database.obtener_resumen(ruta, database.obtener_ultima_sesion(ruta))
    # Señal y umbral guardados en la sesión
    assert resumen["senal_cierre"] == "parpadeo"
    assert resumen["umbral_parpadeo"] == config.UMBRAL_PARPADEO
    # Entre 6 y 8 minutos, con al menos uno no confiable
    assert 6 <= len(resumen["por_minuto"]) <= 8
    assert any(not minuto["confiable"] for minuto in resumen["por_minuto"])
    # Los 4 eventos de docs/05 siguen igual
    assert resumen["total_eventos"] == 4


def test_sesion_demo_trae_analitica(tmp_path, monkeypatch):
    # La sesión de ejemplo tiene inicio y fin fijos, así la analítica (#85) da valores coherentes
    ruta = tmp_path / "demo.db"
    monkeypatch.setattr(config, "RUTA_BD", ruta)
    datos_demo.main()
    resumen = database.obtener_resumen(ruta, database.obtener_ultima_sesion(ruta))
    assert resumen["estado"] == "finalizada"
    # 4 eventos en 6.5 minutos y el primero a los 5 segundos
    assert resumen["analitica"]["eventos_por_hora"] == 36.9
    assert resumen["analitica"]["minutos_hasta_primer_evento"] == 0.1
    assert resumen["analitica"]["perclos"] is not None
