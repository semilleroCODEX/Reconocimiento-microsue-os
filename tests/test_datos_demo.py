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
