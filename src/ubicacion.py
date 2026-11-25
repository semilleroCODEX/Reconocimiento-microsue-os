"""Ubicación simulada y punto seguro más cercano para la alerta N2 (E3-09, issue #79).

Responsable: Lorena Castro (frente B).
Funciona sin internet: la ubicación sale de config.UBICACION_SIMULADA y los puntos seguros
de config.RUTA_PUNTOS_SEGUROS, un CSV con puntos reales de OpenStreetMap (D-20).
"""

# csv lee el archivo de puntos seguros
import csv
# math da seno, coseno y raíz para la distancia entre dos coordenadas
import math

# Configuración del proyecto: ubicación simulada y ruta del CSV
import config

# Radio medio de la Tierra en kilómetros
RADIO_TIERRA_KM = 6371.0

# Tipos de punto seguro permitidos en el CSV (docs/04, sección 2)
TIPOS_PERMITIDOS = ("estacion", "peaje", "area_descanso")


def obtener_ubicacion(fuente="simulada"):
    """Devuelve la ubicación del vehículo: dict con latitud, longitud (3 decimales) y fuente.

    Por ahora solo existe la fuente "simulada". La ubicación real de Windows es el issue #81
    (opcional): mientras no exista, cualquier otra fuente devuelve la simulada, como pide el contrato.
    """
    latitud, longitud = config.UBICACION_SIMULADA
    # 3 decimales ≈ 110 m: no se guarda una ubicación más precisa (D-20)
    return {"latitud": round(latitud, 3), "longitud": round(longitud, 3), "fuente": "simulada"}


def distancia_km(lat1, lon1, lat2, lon2):
    """Distancia en línea recta (sobre la superficie de la Tierra) entre dos coordenadas, en km.

    Usa la fórmula de haversine; no necesita internet ni mapas.
    """
    # Las funciones de math trabajan en radianes
    fi1, fi2 = math.radians(lat1), math.radians(lat2)
    dfi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dfi / 2) ** 2 + math.cos(fi1) * math.cos(fi2) * math.sin(dlambda / 2) ** 2
    return 2 * RADIO_TIERRA_KM * math.asin(math.sqrt(a))


def cargar_puntos(ruta=None):
    """Lee el CSV de puntos seguros y devuelve una lista de dict (nombre, tipo, latitud, longitud).

    Si el archivo no existe, devuelve una lista vacía. Las filas con un tipo no permitido
    o sin coordenadas válidas se ignoran.
    """
    ruta = ruta or config.RUTA_PUNTOS_SEGUROS
    try:
        # utf-8-sig acepta el archivo aunque Excel le agregue la marca BOM al guardarlo
        with open(ruta, encoding="utf-8-sig", newline="") as archivo:
            filas = list(csv.DictReader(archivo))
    except FileNotFoundError:
        return []
    puntos = []
    for fila in filas:
        try:
            punto = {
                "nombre": fila["nombre"].strip(),
                "tipo": fila["tipo"].strip(),
                "latitud": float(fila["latitud"]),
                "longitud": float(fila["longitud"]),
            }
        except (KeyError, TypeError, ValueError, AttributeError):
            # Fila incompleta o con coordenadas que no son números
            continue
        if punto["nombre"] and punto["tipo"] in TIPOS_PERMITIDOS:
            puntos.append(punto)
    return puntos


def punto_seguro_cercano(latitud, longitud, ruta=None):
    """Devuelve el punto seguro más cercano: dict con nombre, tipo y distancia_km (1 decimal).

    Devuelve None si el CSV no tiene puntos: entonces la llamada N2 queda igual que antes.
    """
    puntos = cargar_puntos(ruta)
    if not puntos:
        return None
    # min elige el punto con la menor distancia
    cercano = min(puntos, key=lambda p: distancia_km(latitud, longitud, p["latitud"], p["longitud"]))
    distancia = distancia_km(latitud, longitud, cercano["latitud"], cercano["longitud"])
    return {"nombre": cercano["nombre"], "tipo": cercano["tipo"], "distancia_km": round(distancia, 1)}
