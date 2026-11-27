"""Configuración central de SOMNUS AI.

Archivo compartido: cualquier cambio entra por Pull Request revisado por el integrador.
Los valores por defecto están justificados en docs/05_reglas_de_alertas.md (decisión D-5).
"""

# Path permite construir rutas que funcionan en cualquier computador
from pathlib import Path

# ------------------------------------------------------------------
# Rutas
# ------------------------------------------------------------------

# Carpeta raíz del proyecto: un nivel arriba de src/
RAIZ = Path(__file__).resolve().parent.parent

# Base de datos compartida entre el monitor y el panel
RUTA_BD = RAIZ / "data" / "somnus.db"

# Sonido de la alarma de nivel 1
RUTA_ALARMA = RAIZ / "assets" / "alarma.wav"

# Modelo de MediaPipe para detectar los puntos del rostro (D-2)
RUTA_MODELO_FACIAL = RAIZ / "assets" / "face_landmarker.task"

# Puntos seguros para descansar (estaciones, peajes y áreas de descanso) de OpenStreetMap (E3-09, #79)
RUTA_PUNTOS_SEGUROS = RAIZ / "assets" / "puntos_seguros.csv"

# Ubicación simulada por defecto: vía Bogotá–Tunja a la altura de Chocontá (latitud, longitud; D-20)
UBICACION_SIMULADA = (5.146, -73.683)

# ------------------------------------------------------------------
# Detección (RN-01, RN-02)
# ------------------------------------------------------------------

# Señal que decide si los ojos están cerrados (issue #15, decisión D-17):
#   "parpadeo" -> cerrado si el puntaje de parpadeo de MediaPipe supera UMBRAL_PARPADEO
#   "ear"      -> cerrado si el EAR está por debajo de UMBRAL_EAR (comportamiento original)
# Con el EAR, mirar hacia abajo genera falsas alarmas.
SENAL_CIERRE = "parpadeo"

# Por debajo de este EAR el ojo se considera cerrado (solo con SENAL_CIERRE = "ear")
UMBRAL_EAR = 0.21

# Por encima de este puntaje (0 a 1) el ojo se considera cerrado (con SENAL_CIERRE = "parpadeo").
# Calibrado con 3 personas (10 mediciones: con y sin gafas, buena y poca luz), decisiones D-17 y D-19.
# Funciona de 0.62 a 0.65; 0.64 evita la falsa alarma al mirar muy abajo (#64) sin partir los cierres con gafas
UMBRAL_PARPADEO = 0.64

# Segundos continuos con los ojos cerrados para registrar un evento
UMBRAL_SEGUNDOS = 2.0

# Número de la cámara del computador (0 es la principal)
INDICE_CAMARA = 0

# ------------------------------------------------------------------
# Escalamiento de alertas (RN-05 a RN-07)
# ------------------------------------------------------------------

# Eventos necesarios dentro de la ventana para activar N2
EVENTOS_PARA_N2 = 3

# Ventana en minutos para contar eventos hacia N2
VENTANA_N2_MIN = 5

# Minutos después de una N2 en los que un nuevo evento escala a N3
VENTANA_N3_MIN = 5

# Minutos sin repetir el mismo nivel de alerta
ENFRIAMIENTO_MIN = 5

# ------------------------------------------------------------------
# Calidad de la señal (E2-08, E2-09, docs/05 sección 1c)
# ------------------------------------------------------------------

# Segundos recientes que se revisan para decidir si la señal es confiable
VENTANA_CALIDAD_S = 10

# Porcentaje mínimo de cuadros con rostro detectado para que la señal sea confiable (propuesta, issue #78)
UMBRAL_CALIDAD_ROSTRO = 80

# Brillo promedio mínimo de la imagen en gris, de 0 a 255, para que la señal sea confiable (propuesta, issue #78)
UMBRAL_CALIDAD_BRILLO = 50

# Índice de fatiga en vivo (D-22): PERCLOS de los últimos segundos en la ventana del monitor
# Duración de la ventana, en segundos
VENTANA_FATIGA_S = 60
# Segundos mínimos con datos antes de mostrar un valor (antes dice "midiendo")
MINIMO_FATIGA_S = 20
# Umbrales del semáforo, en % de PERCLOS (los mismos del panel): atención y signos de fatiga
FATIGA_ATENCION = 8.0
FATIGA_ALTA = 15.0

# ------------------------------------------------------------------
# Identificación ficticia (RNF-04): nunca usar nombres ni placas reales
# ------------------------------------------------------------------

ALIAS_CONDUCTOR = "Conductor de prueba"
ALIAS_VEHICULO = "DEMO-001"

# ------------------------------------------------------------------
# Mensajes
# ------------------------------------------------------------------

# Mensaje de la llamada simulada (N2)
MENSAJE_PAUSA = (
    "Por favor, detenga el vehículo cuando sea seguro "
    "y realice una pausa activa."
)

# Aviso obligatorio del panel (RF-21)
AVISO_PROTOTIPO = (
    "SOMNUS AI es un prototipo académico. Detecta cierres oculares "
    "prolongados, no diagnostica somnolencia ni reemplaza el descanso. "
    "Ante cualquier señal de fatiga, detente en un lugar seguro y descansa."
)
