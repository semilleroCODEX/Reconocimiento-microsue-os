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

# Textos y rutas compartidos del proyecto
import config

# Acceso a la base de datos compartida con el monitor
import database

# Configura la pestaña del navegador y el diseño ancho
st.set_page_config(page_title="SOMNUS AI", page_icon="🧠", layout="wide")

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
    # Señal que decide si los ojos están cerrados, leída de config.py (D-17)
    st.markdown("### Detección vigente")
    if config.SENAL_CIERRE == "parpadeo":
        # Con esta señal, el ojo está cerrado si el puntaje de parpadeo supera el umbral
        st.write("Señal de cierre: parpadeo (MediaPipe)")
        st.write(f"Umbral de parpadeo: {config.UMBRAL_PARPADEO}")
    else:
        # Con esta señal, el ojo está cerrado si el EAR baja del umbral
        st.write("Señal de cierre: EAR")
        st.write(f"Umbral de EAR: {config.UMBRAL_EAR}")
    # Duración mínima del cierre para registrar un evento
    st.write(f"Duración mínima: {config.UMBRAL_SEGUNDOS} s")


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

# Notificaciones simuladas (RF-18 y RF-19)
st.markdown("### Notificaciones simuladas")

# Nombres legibles de los estados que guarda la base de datos
ESTADOS = {
    "emitida": "Emitida",
    "pendiente_verificacion": "Pendiente de verificación",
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
        st.caption("Simulación en pantalla: no se realizó ninguna llamada real.")

# Vista previa del correo al supervisor (N3)
for correo in correos:
    with st.container(border=True):
        st.markdown("#### ✉️ Vista previa del correo al supervisor (N3)")
        st.caption(f"{correo['fecha']} · Estado: {ESTADOS.get(correo['estado'], correo['estado'])}")
        st.text(correo["contenido"])