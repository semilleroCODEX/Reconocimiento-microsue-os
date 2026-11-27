"""Programa 2: panel de seguimiento (Streamlit).

Responsable: Sebastián Gil (frente C).
Ejecución: streamlit run src/panel.py
Reutiliza: estilos y estructura visual de referencia/app_v0_prototipo.py.
Regla: ningún indicador se escribe a mano (RNF-07).
"""

# sqlite3 permite atrapar los errores de la base de datos
import sqlite3

# Streamlit construye la página web del panel
import streamlit as st

# Pandas ordena los eventos en tabla
import pandas as pd

# Altair dibuja el gráfico con el eje fijo de 0 a 100
import altair as alt

# Textos y rutas compartidos del proyecto
import config

# Acceso a la base de datos compartida con el monitor
import database

# Configura la pestaña del navegador y el diseño ancho
st.set_page_config(page_title="SOMNUS AI", page_icon="🧠", layout="wide")

def cargar_resumen():
    """Devuelve el resumen de la última sesión, o None si todavía no hay datos.

    Lee la base de datos que llena el monitor (o scripts/datos_demo.py).
    """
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


# Lee los datos de la última sesión; la barra lateral también los usa
resumen = cargar_resumen()

# Barra lateral informativa (sin controles falsos: RNF-07)
with st.sidebar:
    # Nombre del sistema
    st.markdown("## 🧠 SOMNUS AI")
    st.caption("Prototipo académico de apoyo a la seguridad vial")
    st.divider()

    # Datos ficticios de la sesión, tomados de config.py
    st.markdown("### Sesión")
    st.write(f"Conductor: {config.ALIAS_CONDUCTOR}")
    st.write(f"Vehículo: {config.ALIAS_VEHICULO}")

    # Señal y umbral que usó la sesión, leídos de la base de datos (D-17, E2-08)
    st.markdown("### Detección de la sesión")
    if resumen is None:
        # Sin sesiones no hay nada que mostrar
        st.write("Todavía no hay sesiones.")
    elif resumen["senal_cierre"] == "parpadeo":
        # El ojo se considera cerrado si el puntaje de parpadeo supera el umbral
        st.write("Señal de cierre: parpadeo (MediaPipe)")
        st.write(f"Umbral de parpadeo: {resumen['umbral_parpadeo']}")
    elif resumen["senal_cierre"] == "ear":
        # El ojo se considera cerrado si el EAR baja del umbral (valor de config.py)
        st.write("Señal de cierre: EAR")
        st.write(f"Umbral de EAR: {config.UMBRAL_EAR}")
    else:
        # La sesión no guardó la señal (sesiones antiguas o datos de demostración sin ella)
        st.write("Señal no registrada en esta sesión")
    # Duración mínima del cierre para registrar un evento
    st.write(f"Duración mínima: {config.UMBRAL_SEGUNDOS} s")

# Estilos reutilizados del prototipo (referencia/app_v0_prototipo.py)
st.markdown(
    """
    <style>
    /* Encabezado con degradado */
    .hero {
        background: linear-gradient(135deg, #071426, #102a46);
        padding: 32px 38px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
        box-shadow: 0 8px 25px rgba(0,0,0,.12);
    }
    .hero h1 { margin: 0; font-size: 42px; font-weight: 700; color: white; }
    .hero p { margin: 8px 0 0 0; color: #d8e4f2; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Encabezado del panel con el estilo del prototipo
st.markdown(
    """
    <div class="hero">
        <h1>🧠 SOMNUS AI</h1>
        <p>Panel de seguimiento de eventos de posible microsueño</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Aviso obligatorio de prototipo (RF-21)
st.warning(config.AVISO_PROTOTIPO)

# Botón para volver a leer la base de datos (RF-20)
st.button("🔄 Actualizar")

# Hora de la última lectura de la base de datos
st.caption(f"Última lectura: {pd.Timestamp.now().strftime('%H:%M:%S')}")

# Lee los datos reales de la base de datos
resumen = cargar_resumen()

# Si no hay sesiones, avisa y no dibuja nada más (CU-05, flujo alternativo)
if resumen is None:
    st.info("Aún no hay sesiones; inicia el monitor.")
    st.stop()

# Estado de la sesión (RF-15): todo viene de la base de datos
st.markdown("### Estado de la sesión")
col_a, col_b, col_c = st.columns(3)

# En curso o finalizada, según tenga hora de fin
col_a.metric("Estado", resumen["estado"].capitalize())

# Hora de inicio de la sesión
col_b.metric("Inicio", resumen["inicio"])

# Nivel más alto alcanzado; sin notificaciones se muestra "Ninguno"
col_c.metric("Nivel más alto", resumen["nivel_maximo"] or "Ninguno")

# Si no hay eventos cerrados, avisa en vez de mostrar indicadores vacíos
if resumen["total_eventos"] == 0:
    st.info("Aún no hay eventos registrados en esta sesión.")
else:
    # Indicadores (RF-16): los calcula database.obtener_resumen
    st.markdown("### Indicadores")
    col1, col2, col3, col4 = st.columns(4)

    # Número de eventos de la sesión
    col1.metric("Eventos", resumen["total_eventos"])

    # Duración promedio de los eventos
    col2.metric("Duración promedio", f"{resumen['duracion_promedio']:.2f} s")

    # Duración máxima de los eventos
    col3.metric("Duración máxima", f"{resumen['duracion_maxima']:.2f} s")

    # EAR más bajo de toda la sesión
    col4.metric("EAR mínimo", f"{resumen['ear_minimo']:.3f}")

        # Analítica de la sesión (Sprint 5: E2-10); la calcula database.obtener_resumen
    analitica = resumen.get("analitica") or {}
    col5, col6, col7 = st.columns(3)

    # PERCLOS: % de los cuadros con rostro en que el ojo estaba cerrado
    perclos = analitica.get("perclos")
    col5.metric("PERCLOS", f"{perclos:.1f} %" if perclos is not None else "Sin datos")

    # Eventos por hora de sesión (vacío si la sesión dura menos de 1 minuto)
    eventos_hora = analitica.get("eventos_por_hora")
    col6.metric("Eventos por hora", f"{eventos_hora:.1f}" if eventos_hora is not None else "Sin datos")

    # Minutos desde el inicio hasta el primer evento
    primer_evento = analitica.get("minutos_hasta_primer_evento")
    col7.metric("Minutos hasta el primer evento", f"{primer_evento:.1f}" if primer_evento is not None else "Sin datos")
    
    # Historial de eventos (RF-17), ya ordenado por hora desde la base de datos
    st.markdown("### Historial de eventos")

    # Convierte la lista de eventos en tabla con nombres de columna en español (RNF-06)
    tabla_vista = pd.DataFrame(resumen["eventos"]).rename(
        columns={
            "hora": "Hora",
            "duracion_s": "Duración (s)",
            "ear_minimo": "EAR mínimo",
        }
    )

    # Formato de decimales fijo: 2.10 y no 2.1
    st.dataframe(
        tabla_vista,
        width="stretch",
        hide_index=True,
        column_config={
            "Duración (s)": st.column_config.NumberColumn(format="%.2f"),
            "EAR mínimo": st.column_config.NumberColumn(format="%.3f"),
        },
    )

# Gráfico por minuto y calidad de la señal (Sprint 4: E2-08 y E2-09)
st.markdown("### Calidad de la señal por minuto")

# Lista de minutos que guardó la sesión (puede venir vacía)
minutos = resumen.get("por_minuto") or []

if not minutos:
    # Sin resumen por minuto no hay nada que graficar
    st.info("Esta sesión no tiene resumen por minuto todavía.")
else:
    # Convierte la lista en tabla con nombres en español (RNF-06)
    tabla_minutos = pd.DataFrame(minutos).rename(
        columns={
            "numero": "Minuto",
            "parpadeo_promedio": "Parpadeo promedio",
            "pct_rostro": "% de cuadros con rostro",
        }
    ).set_index("Minuto")

    # Calidad del último minuto: la base de datos ya la calcula (columna "confiable")
    ultimo = minutos[-1]["confiable"]
    if ultimo is None:
        texto_calidad = "Sin datos"
    elif ultimo:
        texto_calidad = "Confiable"
    else:
        texto_calidad = "No confiable"

    # Cuenta los minutos con señal no confiable
    no_confiables = sum(1 for m in minutos if m["confiable"] is not None and not m["confiable"])

    col_c1, col_c2 = st.columns(2)
    col_c1.metric("Calidad de la señal (último minuto)", texto_calidad)
    col_c2.metric("Minutos con señal no confiable", f"{no_confiables} de {len(minutos)}")

    # Criterio de calidad, leído de config.py
    st.caption(
        f"La señal es confiable si al menos {config.UMBRAL_CALIDAD_ROSTRO} % de los cuadros "
        f"tiene rostro y el brillo promedio es de {config.UMBRAL_CALIDAD_BRILLO} o más (de 0 a 255)."
    )

    # Si el último minuto no es confiable, avisa que las alertas pueden fallar
    if ultimo is not None and not ultimo:
        st.warning("La señal no es confiable: el sistema puede no detectar los cierres de ojos.")

    col_g1, col_g2 = st.columns(2)

    # Parpadeo promedio por minuto, con el umbral de la sesión si existe
    datos_parpadeo = tabla_minutos[["Parpadeo promedio"]]
    if resumen.get("umbral_parpadeo") is not None:
        datos_parpadeo = datos_parpadeo.assign(**{"Umbral de parpadeo": resumen["umbral_parpadeo"]})
    col_g1.markdown("**Parpadeo promedio por minuto**")
    col_g1.line_chart(datos_parpadeo)

    # Porcentaje de cuadros con rostro por minuto
    col_g2.markdown("**% de cuadros con rostro por minuto**")
    col_g2.altair_chart(
    alt.Chart(tabla_minutos.reset_index())
    .mark_line(point=True)
    .encode(
        x=alt.X("Minuto:O", title="Minuto"),
        y=alt.Y("% de cuadros con rostro:Q", scale=alt.Scale(domain=[0, 100]), title="% de cuadros con rostro"),
    ),
    width="stretch",
)
    
    # PERCLOS por minuto (Sprint 5: E2-10); los minutos sin rostro vienen como None y no se dibujan
    st.markdown("**PERCLOS por minuto (% de cuadros con rostro y ojo cerrado)**")
    if "perclos" in tabla_minutos.columns and tabla_minutos["perclos"].notna().any():
        st.altair_chart(
            alt.Chart(tabla_minutos.reset_index().dropna(subset=["perclos"]))
            .mark_line(point=True)
            .encode(
                x=alt.X("Minuto:O", title="Minuto"),
                y=alt.Y("perclos:Q", title="PERCLOS (%)"),
            ),
            width="stretch",
        )
    else:
        st.info("Esta sesión no tiene PERCLOS por minuto todavía.")    
        
    # Notificaciones simuladas (RF-18 y RF-19)
st.markdown("### Notificaciones simuladas")

# Nombres legibles de los estados que guarda la base de datos
ESTADOS = {
    "emitida": "Emitida",
    "pendiente_verificacion": "Pendiente de verificación",
    # Estados de la N3 después de verificarla (E2-11): reemplazan al pendiente en la tarjeta
    "confirmada": "Confirmada por el supervisor",
    "falsa_alarma": "Falsa alarma",
}

# Separa las notificaciones de la sesión por tipo
llamadas = [n for n in resumen["notificaciones"] if n["tipo"] == "llamada_simulada"]
correos = [n for n in resumen["notificaciones"] if n["tipo"] == "correo_simulado"]

# Si no hubo N2 ni N3, avisa en vez de dejar la sección vacía
if not llamadas and not correos:
    st.info("Todavía no hay llamadas ni correos simulados en esta sesión.")

# Tarjeta de llamada simulada (N2)
for llamada in llamadas:
    with st.container(border=True):
        st.markdown("#### 📞 Llamada simulada (N2)")
        st.caption(f"{llamada['fecha']} · Estado: {ESTADOS.get(llamada['estado'], llamada['estado'])}")
        st.write(llamada["contenido"])
        # Fuente de la ubicación (E3-09); vacía si la N2 no la guardó
        if llamada.get("fuente_ubicacion"):
            fuente = "simulada" if llamada["fuente_ubicacion"] == "simulada" else "real"
            st.caption(f"Fuente de la ubicación: {fuente}")
        st.caption("Simulación en pantalla: no se realizó ninguna llamada real.")

# Vista previa del correo al supervisor (N3)
for correo in correos:
    with st.container(border=True):
        st.markdown("#### ✉️ Vista previa del correo al supervisor (N3)")
        st.caption(f"{correo['fecha']} · Estado: {ESTADOS.get(correo.get('verificacion') or correo['estado'], correo['estado'])}")
        st.text(correo["contenido"])
                # Verificación del supervisor (Sprint 5: E2-11); vacía significa pendiente
        verificacion = correo.get("verificacion")
        if verificacion == "confirmada":
            st.success("Verificación: confirmada")
        elif verificacion == "falsa_alarma":
            st.info("Verificación: falsa alarma")
        else:
            st.warning("Verificación: pendiente")

        # Dos botones; la clave lleva el id para que no se confundan entre correos
        col_ok, col_falsa = st.columns(2)
        if col_ok.button("Confirmar", key=f"confirmar_{correo['id']}"):
            database.registrar_verificacion(config.RUTA_BD, correo["id"], "confirmada")
            # Vuelve a dibujar el panel para mostrar el estado nuevo
            st.rerun()
        if col_falsa.button("Falsa alarma", key=f"falsa_{correo['id']}"):
            database.registrar_verificacion(config.RUTA_BD, correo["id"], "falsa_alarma")
            st.rerun()