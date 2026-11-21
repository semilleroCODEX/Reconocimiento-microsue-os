"""Pruebas de la configuración: los valores por defecto respetan los rangos de docs/05."""

# Módulo con los umbrales del proyecto
import config


def test_umbral_ear_en_rango():
    # El umbral EAR debe estar dentro del rango sugerido (0.15 a 0.30)
    assert 0.15 <= config.UMBRAL_EAR <= 0.30


def test_umbral_segundos_en_rango():
    # La duración mínima de un evento debe estar entre 1 y 3 segundos
    assert 1.0 <= config.UMBRAL_SEGUNDOS <= 3.0


def test_reglas_de_escalamiento_en_rango():
    # Los parámetros de N2 y N3 deben estar dentro de los rangos sugeridos
    assert 2 <= config.EVENTOS_PARA_N2 <= 5
    assert 3 <= config.VENTANA_N2_MIN <= 15
    assert 3 <= config.VENTANA_N3_MIN <= 15
    assert 3 <= config.ENFRIAMIENTO_MIN <= 15


def test_alias_ficticios():
    # Los alias no deben estar vacíos (RNF-04)
    assert config.ALIAS_CONDUCTOR.strip() != ""
    assert config.ALIAS_VEHICULO.strip() != ""


def test_senal_de_cierre_valida():
    # Solo hay dos señales posibles para decidir el cierre (issue #15)
    assert config.SENAL_CIERRE in ("ear", "parpadeo")


def test_umbral_parpadeo_en_rango():
    # El puntaje de parpadeo va de 0 a 1; el rango sugerido es 0.50 a 0.80 (docs/05)
    assert 0.50 <= config.UMBRAL_PARPADEO <= 0.80

def test_calidad_de_la_senal_en_rango():
    # Los parámetros de calidad deben estar dentro de los rangos sugeridos en docs/05 (sección 2)
    assert 5 <= config.VENTANA_CALIDAD_S <= 30
    # Porcentaje mínimo de cuadros con rostro
    assert 50 <= config.UMBRAL_CALIDAD_ROSTRO <= 95
    # Brillo mínimo en la escala de gris de 0 a 255
    assert 20 <= config.UMBRAL_CALIDAD_BRILLO <= 100
