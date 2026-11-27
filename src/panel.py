"""Programa 2: panel de seguimiento (Streamlit), con el diseño de centro de control (E2-12, D-22).

Responsables: Sebastián Gil (frente C); rediseño oscuro de Liseth Roa (D-22, 26/11).
Ejecución: streamlit run src/panel.py
Regla: ningún indicador se escribe a mano (RNF-07); todo sale de database.obtener_resumen.
Funciona sin internet: no descarga fuentes ni librerías externas.
"""

# html.escape protege el texto que se muestra dentro del HTML del panel
import html

# sqlite3 permite atrapar los errores de la base de datos
import sqlite3

# time.sleep espera unos segundos antes de recargar el panel en vivo
import time

# Altair dibuja los gráficos con la paleta oscura
import altair as alt

# Pandas ordena los datos de los gráficos
import pandas as pd

# Streamlit construye la página web del panel
import streamlit as st

# quote codifica los íconos SVG para usarlos como imagen (st.html no deja pasar <svg>)
from urllib.parse import quote

# Textos y rutas compartidos del proyecto
import config

# Nombres legibles de los tipos de punto seguro (estación de servicio, peaje, área de descanso)
from alerts import NOMBRES_TIPO

# Acceso a la base de datos compartida con el monitor
import database

# Configura la pestaña del navegador y el diseño ancho
st.set_page_config(page_title="SOMNUS AI · Centro de control", page_icon="👁️", layout="wide",
                   initial_sidebar_state="collapsed")

# ------------------------------------------------------------------
# Paleta del centro de control (maqueta "Opción oscura", 26/11)
# ------------------------------------------------------------------

# Colores de fondo, tarjetas, bordes y textos
FONDO, TARJETA, BORDE, TEXTO, TENUE, SUAVE = "#0A101C", "#111B2C", "#1C2A40", "#E6EDF7", "#9AABC2", "#7D8FA9"
# Color de acento (números de la analítica)
ACENTO = "#7CD3FF"
# Colores por nivel de alerta: (fondo del chip, color del texto)
NIVELES = {"N1": ("#3A2C0E", "#F5C451"), "N2": ("#3D1F10", "#FF9A5C"), "N3": ("#3A1420", "#FF7A93")}
# Semáforo: (fondo, color) para normal, atención y fatiga
VERDE, AMBAR, ROJO = ("#0F2A22", "#3DDC97"), ("#2E2410", "#F5C451"), ("#3A1420", "#FF7A93")
# Gris para estados sin datos o finalizados
GRIS = ("#151F31", "#B7C4D8")
# Umbrales del semáforo de fatiga, en % de PERCLOS (propuesta, docs/09 E2-10)
FATIGA_ATENCION, FATIGA_ALTA = 8.0, 15.0
# Segundos entre recargas del panel cuando la sesión está en curso
SEGUNDOS_RECARGA = 3
# Versión que se muestra en el pie de página
VERSION = "v1.3.0"

# Estilos globales: tipografía del sistema (sin internet), tarjetas, chips, tabla y el punto que pulsa
st.html(
    f"""<style>
html, body, .stApp, .stMarkdown, button, input {{ font-family: "Segoe UI", Inter, system-ui, sans-serif; }}
.block-container {{ padding-top: 1.4rem; max-width: 1320px; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.sm-tarjeta {{ background: {TARJETA}; border: 1px solid {BORDE}; border-radius: 16px; padding: 20px 22px; }}
.sm-titulo {{ font-size: 13px; font-weight: 700; letter-spacing: .08em; color: {TENUE}; text-transform: uppercase; }}
.sm-h2 {{ font-size: 20px; font-weight: 600; color: #FFFFFF; margin: 0; }}
.sm-num {{ font-size: 32px; font-weight: 600; color: #FFFFFF; line-height: 1.1; }}
.sm-chip {{ display: inline-block; padding: 3px 10px; border-radius: 999px; font-weight: 700; font-size: 13px; white-space: nowrap; }}
.sm-grid {{ display: grid; gap: 16px; }}
@keyframes sm-pulso {{ 0% {{ box-shadow: 0 0 0 0 rgba(61,220,151,.55); }} 70% {{ box-shadow: 0 0 0 10px rgba(61,220,151,0); }} 100% {{ box-shadow: 0 0 0 0 rgba(61,220,151,0); }} }}
.sm-vivo {{ animation: sm-pulso 1.8s infinite; }}
.sm-tabla {{ width: 100%; border-collapse: collapse; font-size: 14px; color: {TEXTO}; }}
.sm-tabla th {{ text-align: left; color: {TENUE}; font-weight: 600; padding: 10px 12px; border-bottom: 1px solid #22324A; }}
.sm-tabla td {{ padding: 11px 12px; border-bottom: 1px solid #18253A; }}
.sm-der {{ text-align: right !important; }}
button[kind="primary"], button[kind="primary"] p {{ color: #06131F !important; font-weight: 700; }}
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-secondary"] {{ border-radius: 10px; min-height: 44px; }}
[class*="st-key-tarjeta"] {{ background: {TARJETA}; border: 1px solid {BORDE} !important; border-radius: 16px !important; padding: 20px 22px !important; }}
.sm-seccion {{ display: flex; align-items: center; gap: 12px; margin: 18px 0 2px; font-size: 13px; font-weight: 700; letter-spacing: .12em; color: {SUAVE}; text-transform: uppercase; }}
.sm-seccion::after {{ content: ""; flex: 1; height: 1px; background: {BORDE}; }}
</style>"""
)


# ------------------------------------------------------------------
# Funciones de apoyo
# ------------------------------------------------------------------

def cargar_resumen():
    """Devuelve el resumen de la última sesión, o None si todavía no hay datos (monitor o datos_demo.py)."""
    # Sin archivo de base de datos no hay sesiones
    if not config.RUTA_BD.exists():
        return None
    try:
        # Busca la sesión más reciente
        sesion_id = database.obtener_ultima_sesion(config.RUTA_BD)
        # Tabla vacía: todavía no se ha iniciado ninguna sesión
        if sesion_id is None:
            return None
        # Pide a la base de datos los indicadores ya calculados
        return database.obtener_resumen(config.RUTA_BD, sesion_id)
    except sqlite3.Error:
        # Base creada pero sin tablas, por ejemplo
        return None


def chip(texto, nivel=None, colores=None):
    """HTML de un chip de color: por nivel (N1, N2, N3) o con colores (fondo, texto)."""
    # Toma los colores del nivel o los que llegan
    fondo, color = colores or NIVELES.get(nivel, ("#152A3D", ACENTO))
    return f'<span class="sm-chip" style="background:{fondo};color:{color}">{html.escape(str(texto))}</span>'


def numero(valor, formato, unidad=""):
    """Da formato a un número del resumen; si viene vacío (None) muestra 'Sin datos'."""
    # Sin valor no se inventa nada (RNF-07)
    if valor is None:
        return "Sin datos"
    return f"{valor:{formato}}{unidad}"


def minutos_de_sesion(resumen):
    """Minutos transcurridos de la sesión, hasta el fin o hasta ahora si sigue en curso."""
    # Inicio y fin (o ahora) de la sesión
    inicio = pd.Timestamp(resumen["inicio"])
    fin = pd.Timestamp(resumen["fin"]) if resumen.get("fin") else pd.Timestamp.now()
    return max((fin - inicio).total_seconds() / 60, 0)


def duracion_texto(resumen):
    """Duración de la sesión como mm:ss (por ejemplo 06:30), para el encabezado."""
    segundos = int(minutos_de_sesion(resumen) * 60)
    return f"{segundos // 60:02d}:{segundos % 60:02d}"


def niveles_por_evento(resumen):
    """Niveles de las notificaciones de cada evento (para la línea de tiempo y el historial).

    El monitor registra la N1 a los 2 s del cierre y la N2 o N3 al terminar el evento, así que se toman
    las notificaciones entre el inicio del evento y 5 s después de su fin.
    """
    # Fecha de la sesión, para completar la hora de cada evento
    fecha = resumen["inicio"][:10]
    # Notificaciones con su momento convertido a fecha y hora
    notificaciones = [(pd.Timestamp(n["fecha"]), n["nivel"]) for n in resumen["notificaciones"]]
    resultado = []
    for evento in resumen["eventos"]:
        # Ventana del evento
        inicio = pd.Timestamp(f"{fecha} {evento['hora']}")
        fin = inicio + pd.Timedelta(seconds=evento["duracion_s"] + 5)
        # Niveles dentro de la ventana, en orden (N1, N2, N3)
        resultado.append(sorted({nivel for momento, nivel in notificaciones if inicio <= momento <= fin}))
    return resultado


def estilo_grafico(grafico, alto):
    """Aplica la paleta oscura a un gráfico de Altair (fondo transparente, ejes tenues)."""
    return (
        grafico.properties(height=alto, background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(labelColor=TENUE, titleColor=TENUE, gridColor="#18253A", domainColor="#2A3A55",
                        tickColor="#2A3A55", labelFontSize=13, titleFontSize=13)
        .configure_legend(labelColor=TENUE, titleColor=TENUE, orient="top")
    )


def seccion(titulo):
    """Rótulo de sección en mayúsculas con una línea a la derecha (ordena la página en bloques)."""
    st.html(f'<div class="sm-seccion">{html.escape(titulo)}</div>')


def dato(etiqueta, valor):
    """HTML de un indicador: etiqueta pequeña arriba y número grande abajo."""
    return (f'<div style="display:flex;flex-direction:column;gap:4px"><span style="font-size:13px;color:{TENUE}">{etiqueta}</span>'
            f'<span class="sm-num">{valor}</span></div>')


def fila_analitica(etiqueta, valor, ultima=False):
    """HTML de una fila de la analítica: etiqueta a la izquierda y valor a la derecha."""
    linea = "" if ultima else f"border-bottom:1px solid {BORDE};padding-bottom:12px;"
    return (f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px;{linea}">'
            f'<span style="font-size:14px;color:#C9D6E8">{etiqueta}</span>'
            f'<span style="font-size:{24 if valor != "Sin datos" else 15}px;font-weight:600;'
            f'color:{ACENTO if valor != "Sin datos" else SUAVE}">{valor}</span></div>')


def icono(svg, tamano):
    """Convierte un SVG en una etiqueta <img> (st.html no muestra <svg> directo)."""
    return f'<img src="data:image/svg+xml;utf8,{quote(svg)}" width="{tamano}" height="{tamano}" alt="" style="flex:none;display:block">'


# Íconos de línea (SVG), sin emojis
OJO = ('<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#7CD3FF" stroke-width="1.8" stroke-linecap="round" '
       'stroke-linejoin="round"><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>')
TELEFONO = ('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FF9A5C" stroke-width="1.9" stroke-linecap="round" '
            'stroke-linejoin="round"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>')
CORREO = ('<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#FF7A93" stroke-width="1.9" stroke-linecap="round" '
          'stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>')
PIN = ('<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#7CD3FF" stroke-width="1.9" stroke-linecap="round" '
       'stroke-linejoin="round"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/>'
       '<circle cx="12" cy="9.5" r="2.5"/></svg>')

# ------------------------------------------------------------------
# Datos de la última sesión
# ------------------------------------------------------------------

resumen = cargar_resumen()

# ------------------------------------------------------------------
# Barra lateral: datos de la sesión y actualización en vivo
# ------------------------------------------------------------------

with st.sidebar:
    # Nombre del sistema
    st.markdown("## SOMNUS AI")
    st.caption("Prototipo académico de apoyo a la seguridad vial")
    st.divider()
    # Datos ficticios de la sesión, tomados de config.py (RNF-04)
    st.markdown("### Sesión")
    st.write(f"Conductor: {config.ALIAS_CONDUCTOR}")
    st.write(f"Vehículo: {config.ALIAS_VEHICULO}")
    # Señal y umbral que usó la sesión, leídos de la base de datos (D-17, E2-08)
    st.markdown("### Detección de la sesión")
    if resumen is None:
        st.write("Todavía no hay sesiones.")
    elif resumen["senal_cierre"] == "parpadeo":
        st.write("Señal de cierre: parpadeo (MediaPipe)")
        st.write(f"Umbral de parpadeo: {resumen['umbral_parpadeo']}")
    elif resumen["senal_cierre"] == "ear":
        st.write("Señal de cierre: EAR")
        st.write(f"Umbral de EAR: {config.UMBRAL_EAR}")
    else:
        st.write("Señal no registrada en esta sesión")
    st.write(f"Duración mínima: {config.UMBRAL_SEGUNDOS} s")
    st.divider()
    # Panel en vivo: recarga solo mientras la sesión está en curso
    en_vivo = st.toggle("Actualización automática", value=True,
                        help=f"Mientras la sesión está en curso, el panel se recarga cada {SEGUNDOS_RECARGA} s.")
    # Botón para volver a leer la base de datos a mano (RF-20)
    st.button("Actualizar ahora", width="stretch")
    st.caption(f"Última lectura: {pd.Timestamp.now():%H:%M:%S}")

# ------------------------------------------------------------------
# Encabezado: nombre, estado de la sesión, conductor y detección
# ------------------------------------------------------------------

# Estado: EN VIVO con el punto que pulsa, o FINALIZADA, con la duración
if resumen is None:
    estado_html = chip("SIN SESIONES", colores=GRIS)
elif resumen["estado"] == "en curso":
    estado_html = (f'<span class="sm-chip" style="background:{VERDE[0]};color:{VERDE[1]};border:1px solid #1F5C45;'
                   f'padding:7px 14px;letter-spacing:.06em"><span class="sm-vivo" style="display:inline-block;width:9px;'
                   f'height:9px;border-radius:50%;background:{VERDE[1]};margin-right:8px"></span>'
                   f'EN VIVO · {duracion_texto(resumen)}</span>')
else:
    estado_html = chip(f"FINALIZADA · {duracion_texto(resumen)}", colores=GRIS)

# Detección vigente de la sesión
if resumen is not None and resumen["senal_cierre"] == "parpadeo":
    deteccion = f"Parpadeo &gt; {resumen['umbral_parpadeo']} · {config.UMBRAL_SEGUNDOS} s"
else:
    deteccion = f"Cierre de {config.UMBRAL_SEGUNDOS} s o más"

# Estilo de las etiquetas del encabezado
ETIQUETA = f"padding:7px 14px;border-radius:10px;background:{TARJETA};border:1px solid {BORDE};font-size:14px;color:#C9D6E8"
st.html(
    f'<div style="display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between;'
    f'padding:18px 22px;border-radius:16px;background:#070C16;border:1px solid {BORDE}">'
    f'<div style="display:flex;gap:14px;align-items:center"><div style="width:44px;height:44px;border-radius:12px;'
    f'background:#10223A;border:1px solid #23406A;display:flex;align-items:center;justify-content:center">{icono(OJO, 26)}</div>'
    f'<div><div style="font-size:26px;font-weight:700;color:#FFFFFF;letter-spacing:.02em">SOMNUS AI '
    f'<span style="font-weight:500;color:{SUAVE}">· Centro de control</span></div>'
    f'<div style="font-size:14px;color:{TENUE}">Seguimiento de eventos de posible microsueño</div></div></div>'
    f'<div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center">{estado_html}'
    f'<span style="{ETIQUETA}">{html.escape(config.ALIAS_CONDUCTOR)} · <b style="color:#FFFFFF">'
    f'{html.escape(config.ALIAS_VEHICULO)}</b></span><span style="{ETIQUETA}">{deteccion}</span></div></div>'
)

# Aviso obligatorio de prototipo (RF-21), discreto pero siempre visible
st.html(
    f'<div style="padding:10px 16px;border-radius:12px;background:#1A1608;border:1px solid #4A3A10;'
    f'color:#E8D49A;font-size:14px;line-height:1.45">{html.escape(config.AVISO_PROTOTIPO)}</div>'
)

# Sin sesiones: avisa y no dibuja nada más (CU-05, flujo alternativo)
if resumen is None:
    st.info("Aún no hay sesiones; inicia el monitor o corre scripts/datos_demo.py.")
    st.stop()

# ------------------------------------------------------------------
# Fila principal: índice de fatiga, indicadores y analítica
# ------------------------------------------------------------------

# Minutos que guardó la sesión (puede venir vacía) y analítica (E2-10)
minutos = resumen.get("por_minuto") or []
analitica = resumen.get("analitica") or {}
hay_eventos = resumen["total_eventos"] > 0

# Índice de fatiga: PERCLOS del último minuto que lo tenga
con_perclos = [m for m in minutos if m.get("perclos") is not None]
ultimo_perclos = con_perclos[-1]["perclos"] if con_perclos else None
# Semáforo según el PERCLOS: normal, atención o signos de fatiga
if ultimo_perclos is None:
    colores_f, estado_f, mensaje_f = GRIS, "SIN DATOS", "Todavía no hay un minuto completo con rostro."
elif ultimo_perclos >= FATIGA_ALTA:
    colores_f, estado_f, mensaje_f = ROJO, "SIGNOS DE FATIGA", "El ojo pasa mucho tiempo cerrado: deténgase en un lugar seguro y descanse."
elif ultimo_perclos >= FATIGA_ATENCION:
    colores_f, estado_f, mensaje_f = AMBAR, "ATENCIÓN", "El ojo pasa más tiempo cerrado de lo habitual: planee una pausa pronto."
else:
    colores_f, estado_f, mensaje_f = VERDE, "NORMAL", "Parpadeo normal en el último minuto. Sin señales de fatiga."
# Posición de la marca en la barra (escala de 0 a 25 %)
marca = min(ultimo_perclos or 0, 25) / 25 * 100

# Tarjeta del índice de fatiga con su semáforo
tarjeta_fatiga = (
    f'<div class="sm-tarjeta" style="border-color:{colores_f[1]}66;box-shadow:inset 0 4px 0 {colores_f[1]};'
    f'display:flex;flex-direction:column;gap:12px">'
    f'<div style="display:flex;justify-content:space-between;gap:10px;align-items:center">'
    f'<span class="sm-titulo">Fatiga · último minuto</span>{chip(estado_f, colores=colores_f)}</div>'
    f'<div style="display:flex;align-items:baseline;gap:10px"><span style="font-size:60px;font-weight:600;color:#FFFFFF;line-height:1">'
    f'{numero(ultimo_perclos, ".1f")}</span><span style="font-size:17px;color:{TENUE}">% PERCLOS</span></div>'
    f'<div style="position:relative;height:12px;border-radius:6px;background:linear-gradient(90deg,#1E6E50 0 32%,#8A6A1C 32% 60%,#8E2A3E 60% 100%)">'
    f'<div style="position:absolute;top:-5px;left:calc({marca:.1f}% - 3px);width:6px;height:22px;border-radius:3px;'
    f'background:#FFFFFF;box-shadow:0 0 0 3px {FONDO}"></div></div>'
    f'<div style="display:flex;justify-content:space-between;font-size:13px;color:{SUAVE}"><span>0 %</span>'
    f'<span>{FATIGA_ATENCION:.0f} % atención</span><span>{FATIGA_ALTA:.0f} % fatiga</span><span>25 %</span></div>'
    f'<div style="font-size:14px;line-height:1.45;color:#C9D6E8">{mensaje_f}</div></div>'
)

# Nivel más alto, con el color de su nivel
nivel_max = resumen["nivel_maximo"]
nivel_html = (f'<span class="sm-chip" style="background:{NIVELES[nivel_max][0]};color:{NIVELES[nivel_max][1]};font-size:22px;'
              f'padding:4px 16px">{nivel_max}</span>' if nivel_max else f'<span style="color:{TENUE};font-size:20px">Ninguno</span>')

# Tarjeta de indicadores (RF-16): todo viene de obtener_resumen
tarjeta_indicadores = (
    f'<div class="sm-tarjeta sm-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:18px">'
    + dato("Eventos", resumen["total_eventos"])
    + f'<div style="display:flex;flex-direction:column;gap:8px"><span style="font-size:13px;color:{TENUE}">Nivel más alto</span>'
      f'<span style="font-size:22px">{nivel_html}</span></div>'
    + dato("Duración promedio", f'{resumen["duracion_promedio"]:.2f} s' if hay_eventos else "—")
    + dato("Duración máxima", f'{resumen["duracion_maxima"]:.2f} s' if hay_eventos else "—")
    + dato("EAR mínimo", f'{resumen["ear_minimo"]:.3f}' if hay_eventos else "—")
    + dato("Inicio", resumen["inicio"][11:16])
    + "</div>"
)

# Calidad de la señal (E2-09): último minuto evaluado y cuántos no fueron confiables
evaluados = [m for m in minutos if m.get("confiable") is not None]
no_confiables = sum(1 for m in evaluados if not m["confiable"])
if not evaluados:
    calidad = (*GRIS, "Sin resumen por minuto todavía")
elif evaluados[-1]["confiable"]:
    calidad = (*VERDE, f"Señal confiable · {no_confiables} de {len(minutos)} minutos no confiables")
else:
    calidad = (*AMBAR, "Señal no confiable: el sistema puede no detectar los cierres")

# Tarjeta de analítica de la sesión (E2-10) con la calidad de la señal
tarjeta_analitica = (
    f'<div class="sm-tarjeta" style="display:flex;flex-direction:column;gap:12px">'
    f'<span class="sm-titulo">Analítica de la sesión</span>'
    + fila_analitica("PERCLOS de la sesión", numero(analitica.get("perclos"), ".1f", " %"))
    + fila_analitica("Eventos por hora", numero(analitica.get("eventos_por_hora"), ".1f"))
    + fila_analitica("Hasta el primer evento", numero(analitica.get("minutos_hasta_primer_evento"), ".1f", " min"), ultima=True)
    + f'<div style="display:flex;gap:10px;align-items:center;padding:10px 12px;border-radius:10px;background:{calidad[0]};'
      f'color:{calidad[1]};font-size:14px;font-weight:600"><span style="flex:none;width:8px;height:8px;border-radius:50%;'
      f'background:{calidad[1]}"></span>{calidad[2]}</div></div>'
)

# Las tres tarjetas en una fila que se acomoda al ancho de la pantalla
seccion("Estado de la sesión")
st.html(f'<div class="sm-grid" style="grid-template-columns:repeat(auto-fit,minmax(300px,1fr))">'
        f'{tarjeta_fatiga}{tarjeta_indicadores}{tarjeta_analitica}</div>')

# ------------------------------------------------------------------
# Gráficos por minuto (E2-08, E2-09 y E2-10)
# ------------------------------------------------------------------

seccion("Tendencia por minuto")
if not minutos:
    # Sin resumen por minuto no hay nada que graficar
    st.info("Esta sesión no tiene resumen por minuto todavía.")
else:
    # Tabla de minutos con la calidad en palabras, para el color de las barras
    tabla = pd.DataFrame(minutos)
    tabla["Calidad"] = tabla["confiable"].map({1: "Confiable", 0: "No confiable"}).fillna("Sin datos")

    with st.container(border=True, key="tarjeta_perclos"):
        # Título del gráfico de PERCLOS
        st.html(f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:8px">'
                f'<p class="sm-h2">PERCLOS por minuto</p><span style="font-size:13px;color:{TENUE}">'
                f'% de cuadros con rostro y ojo cerrado · línea roja: {FATIGA_ALTA:.0f} % fatiga</span></div>')
        if tabla["perclos"].notna().any():
            # Barras: azul si el minuto es confiable, ámbar si no
            datos_perclos = tabla.dropna(subset=["perclos"])
            barras = alt.Chart(datos_perclos).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=46).encode(
                x=alt.X("numero:O", title="Minuto", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("perclos:Q", title="PERCLOS (%)",
                        scale=alt.Scale(domain=[0, max(20.0, float(datos_perclos["perclos"].max()) + 3)])),
                color=alt.Color("Calidad:N", scale=alt.Scale(domain=["Confiable", "No confiable"], range=["#4CB6F0", "#C79A2E"]),
                                legend=alt.Legend(title=None)),
                tooltip=[alt.Tooltip("numero:O", title="Minuto"), alt.Tooltip("perclos:Q", title="PERCLOS %"),
                         alt.Tooltip("pct_rostro:Q", title="% rostro"), alt.Tooltip("Calidad:N")],
            )
            # Valor encima de cada barra
            valores = alt.Chart(datos_perclos).mark_text(dy=-9, color=TEXTO, fontSize=12, fontWeight="bold").encode(
                x="numero:O", y="perclos:Q", text=alt.Text("perclos:Q", format=".1f"))
            # Línea discontinua del umbral de fatiga
            linea = alt.Chart(pd.DataFrame({"y": [FATIGA_ALTA]})).mark_rule(
                color="#FF7A93", strokeDash=[6, 4], strokeWidth=2).encode(y="y:Q")
            st.altair_chart(estilo_grafico(barras + valores + linea, 250), width="stretch")
        else:
            st.info("Esta sesión no tiene PERCLOS por minuto todavía.")

    # Parpadeo promedio y % de rostro, lado a lado
    col_p, col_r = st.columns(2)
    with col_p.container(border=True, key="tarjeta_parpadeo"):
        st.html('<p class="sm-h2" style="font-size:16px">Parpadeo promedio por minuto</p>')
        # Línea del parpadeo promedio
        capas = alt.Chart(tabla).mark_line(point=True, color="#4CB6F0", strokeWidth=2.5).encode(
            x=alt.X("numero:O", title="Minuto", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("parpadeo_promedio:Q", title="Parpadeo (0 a 1)", scale=alt.Scale(domain=[0, 1])),
        )
        # Umbral de la sesión como línea discontinua, si la sesión lo guardó
        if resumen.get("umbral_parpadeo") is not None:
            capas = capas + alt.Chart(pd.DataFrame({"y": [resumen["umbral_parpadeo"]]})).mark_rule(
                color="#FF9A5C", strokeDash=[6, 4], strokeWidth=2).encode(y="y:Q")
        st.altair_chart(estilo_grafico(capas, 200), width="stretch")
        st.caption("Línea naranja: umbral de la sesión (por encima, el ojo se considera cerrado).")
    with col_r.container(border=True, key="tarjeta_rostro"):
        st.html('<p class="sm-h2" style="font-size:16px">% de cuadros con rostro por minuto</p>')
        # Área del % de rostro con el mínimo de calidad como referencia
        rostro = alt.Chart(tabla).mark_area(line={"color": "#3DDC97"}, color="#3DDC9733").encode(
            x=alt.X("numero:O", title="Minuto", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("pct_rostro:Q", title="% con rostro", scale=alt.Scale(domain=[0, 100])),
        )
        minimo = alt.Chart(pd.DataFrame({"y": [config.UMBRAL_CALIDAD_ROSTRO]})).mark_rule(
            color="#F5C451", strokeDash=[6, 4], strokeWidth=2).encode(y="y:Q")
        st.altair_chart(estilo_grafico(rostro + minimo, 200), width="stretch")
        st.caption(f"Confiable si al menos {config.UMBRAL_CALIDAD_ROSTRO} % de los cuadros tiene rostro "
                   f"y el brillo promedio es de {config.UMBRAL_CALIDAD_BRILLO} o más (de 0 a 255).")

# ------------------------------------------------------------------
# Línea de tiempo de la sesión
# ------------------------------------------------------------------

# Niveles de cada evento según sus notificaciones
niveles = niveles_por_evento(resumen) if hay_eventos else []

# Bloque de eventos: línea de tiempo y notificaciones
seccion("Eventos y alertas")

if hay_eventos:
    # Duración total en segundos para ubicar cada evento en la línea
    total_s = max(minutos_de_sesion(resumen) * 60, 60)
    inicio_sesion = pd.Timestamp(resumen["inicio"])
    marcas = ""
    for evento, niveles_evento in zip(resumen["eventos"], niveles):
        # Posición del evento en la línea, en %
        momento = pd.Timestamp(f"{resumen['inicio'][:10]} {evento['hora']}")
        izquierda = min(max((momento - inicio_sesion).total_seconds() / total_s * 100, 2), 98)
        # El chip muestra el nivel más alto del evento
        nivel = niveles_evento[-1] if niveles_evento else "N1"
        marcas += (f'<div style="position:absolute;top:22px;left:{izquierda:.2f}%;transform:translateX(-50%);display:flex;'
                   f'flex-direction:column;align-items:center;gap:4px">{chip(nivel, nivel)}'
                   f'<span style="width:2px;height:12px;background:#4A5D7A"></span>'
                   f'<span style="font-size:13px;font-weight:600;color:{TEXTO}">{evento["hora"]}</span>'
                   f'<span style="font-size:13px;color:{TENUE}">{evento["duracion_s"]:.2f} s</span></div>')
    # Marcas de cada minuto bajo la línea (hora HH:MM)
    total_min = int(total_s // 60)
    paso = max(1, total_min // 8)
    etiquetas = "".join(
        f'<span style="position:absolute;left:{m * 60 / total_s * 100:.2f}%;transform:translateX(-50%)">'
        f'{(inicio_sesion + pd.Timedelta(minutes=m)):%H:%M}</span>'
        for m in range(0, total_min + 1, paso)
    )
    st.html(
        f'<div class="sm-tarjeta"><div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px">'
        f'<p class="sm-h2">Línea de tiempo</p><div style="display:flex;flex-wrap:wrap;gap:8px">{chip("N1 alarma", "N1")}'
        f'{chip("N2 llamada", "N2")}{chip("N3 correo", "N3")}</div></div>'
        f'<div style="position:relative;height:116px;margin:12px 18px 0">'
        f'<div style="position:absolute;left:0;right:0;top:38px;height:4px;border-radius:2px;background:linear-gradient(90deg,#1F4E7A,#4CB6F0)"></div>'
        f'{marcas}</div><div style="position:relative;height:18px;margin:0 18px;font-size:13px;color:{SUAVE}">'
        f'{etiquetas}</div></div>'
    )

# ------------------------------------------------------------------
# Notificaciones simuladas (RF-18 y RF-19)
# ------------------------------------------------------------------

# Separa las notificaciones de la sesión por tipo
llamadas = [n for n in resumen["notificaciones"] if n["tipo"] == "llamada_simulada"]
correos = [n for n in resumen["notificaciones"] if n["tipo"] == "correo_simulado"]

# Subtítulo de las notificaciones
st.html(f'<p style="margin:6px 0 0;font-size:15px;font-weight:600;color:#C9D6E8">Notificaciones simuladas</p>')

# Si no hubo N2 ni N3, avisa en vez de dejar la sección vacía
if not llamadas and not correos:
    st.info("Todavía no hay llamadas ni correos simulados en esta sesión.")

# Tarjetas de llamada simulada (N2)
for llamada in llamadas:
    # Bloque del punto seguro (E3-09), si la N2 lo guardó
    bloque_punto = ""
    if llamada.get("punto_seguro"):
        fuente = "simulada" if llamada.get("fuente_ubicacion") == "simulada" else "real"
        # El texto guardado es "Nombre (tipo, X.X km)": se cambia el tipo por su nombre legible
        punto = llamada["punto_seguro"]
        for tipo, nombre_tipo in NOMBRES_TIPO.items():
            punto = punto.replace(f"({tipo},", f"· {nombre_tipo} ·").replace(" km)", " km")
        bloque_punto = (f'<div style="padding:12px 14px;border-radius:12px;background:#0B1424;border:1px solid {BORDE};'
                        f'display:flex;gap:12px">{icono(PIN, 20)}<div><div style="font-size:15px;font-weight:600;color:#FFFFFF">'
                        f'{html.escape(punto)}</div><div style="font-size:13px;color:{TENUE}">'
                        f'Ubicación {fuente} · puntos de OpenStreetMap, sin internet</div></div></div>')
    st.html(
        f'<div class="sm-tarjeta" style="border-color:#5A2E14;box-shadow:inset 4px 0 0 #FF9A5C;display:flex;flex-direction:column;gap:12px">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;gap:10px"><div style="display:flex;gap:10px;align-items:center">'
        f'{icono(TELEFONO, 22)}<span style="font-size:17px;font-weight:700;color:#FFFFFF">Llamada simulada</span></div>'
        f'{chip("N2 · " + llamada["fecha"][11:19], "N2")}</div>'
        f'<div style="font-size:15px;line-height:1.5;color:{TEXTO}">{html.escape(llamada["contenido"])}</div>{bloque_punto}'
        f'<div style="font-size:13px;color:{SUAVE}">Simulación en pantalla: no se realizó ninguna llamada real.</div></div>'
    )

# Estados de la verificación de la N3 (E2-11): texto y colores del chip
VERIFICACION = {
    None: ("PENDIENTE DE VERIFICACIÓN", AMBAR),
    "confirmada": ("CONFIRMADA POR EL SUPERVISOR", ROJO),
    "falsa_alarma": ("FALSA ALARMA", ("#152A3D", ACENTO)),
}

# Tarjetas del correo al supervisor (N3), con los botones de verificación
for correo in correos:
    texto_v, colores_v = VERIFICACION.get(correo.get("verificacion"), VERIFICACION[None])
    st.html(
        f'<div class="sm-tarjeta" style="border-color:#5A1E2E;box-shadow:inset 4px 0 0 #FF7A93;display:flex;flex-direction:column;gap:12px">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap"><div style="display:flex;gap:10px;align-items:center">'
        f'{icono(CORREO, 22)}<span style="font-size:17px;font-weight:700;color:#FFFFFF">Correo al supervisor</span></div>'
        f'<div style="display:flex;gap:8px;flex-wrap:wrap">{chip(texto_v, colores=colores_v)}{chip("N3 · " + correo["fecha"][11:19], "N3")}</div></div>'
        f'<div style="padding:12px 14px;border-radius:12px;background:#0B1424;border:1px solid {BORDE};font-size:13px;line-height:1.6;'
        f'color:#C9D6E8;white-space:pre-line">{html.escape(correo["contenido"])}</div></div>'
    )
    # Botones de verificación; la clave lleva el id para que no se confundan entre correos
    col_ok, col_falsa, _ = st.columns([1, 1, 3])
    if col_ok.button("Confirmar", key=f"confirmar_{correo['id']}", type="primary", width="stretch"):
        database.registrar_verificacion(config.RUTA_BD, correo["id"], "confirmada")
        st.rerun()
    if col_falsa.button("Falsa alarma", key=f"falsa_{correo['id']}", width="stretch"):
        database.registrar_verificacion(config.RUTA_BD, correo["id"], "falsa_alarma")
        st.rerun()

# ------------------------------------------------------------------
# Historial de eventos (RF-17)
# ------------------------------------------------------------------

seccion("Historial")
if hay_eventos:
    # Una fila por evento, con los chips de sus alertas
    filas = ""
    for evento, niveles_evento in zip(resumen["eventos"], niveles):
        alertas = " ".join(chip(n, n) for n in niveles_evento) or f'<span style="color:{TENUE}">—</span>'
        filas += (f'<tr><td style="font-weight:600">{evento["hora"]}</td><td class="sm-der">{evento["duracion_s"]:.2f}</td>'
                  f'<td class="sm-der">{evento["ear_minimo"]:.3f}</td><td>{alertas}</td></tr>')
    st.html(
        f'<div class="sm-tarjeta"><p class="sm-h2" style="margin-bottom:10px">Historial de eventos</p>'
        f'<div style="overflow-x:auto"><table class="sm-tabla"><thead><tr><th>Hora</th><th class="sm-der">Duración (s)</th>'
        f'<th class="sm-der">EAR mínimo</th><th>Alertas</th></tr></thead><tbody>{filas}</tbody></table></div></div>'
    )
else:
    st.info("Aún no hay eventos registrados en esta sesión.")

# Pie de página con los recordatorios del prototipo
st.html(
    f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;margin-top:18px;padding-top:14px;'
    f'border-top:1px solid {BORDE};font-size:13px;color:{SUAVE}"><span><b style="color:#C9D6E8">SOMNUS AI {VERSION}</b> · '
    f'sesión {resumen["sesion_id"]} · actualizado {pd.Timestamp.now():%H:%M:%S}</span>'
    f'<span>Prototipo académico · datos ficticios (RNF-04) · solo números, nunca imágenes (D-6)</span></div>'
)

# ------------------------------------------------------------------
# Panel en vivo: recarga sola mientras la sesión está en curso
# ------------------------------------------------------------------

if en_vivo and resumen["estado"] == "en curso":
    # Espera unos segundos y vuelve a leer la base de datos
    time.sleep(SEGUNDOS_RECARGA)
    st.rerun()
