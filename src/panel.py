"""Programa 2: panel de seguimiento (Streamlit).

Responsable: Sebastián Gil (frente C).
Ejecución: streamlit run src/panel.py
Reutiliza: estilos y estructura visual de referencia/app_v0_prototipo.py.
Regla: ningún indicador se escribe a mano (RNF-07).
"""

# Streamlit construye la página web del panel
import streamlit as st

# Pandas ordena los eventos en tabla y calcula los indicadores
import pandas as pd

# Textos compartidos del proyecto
import config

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

    # Umbrales vigentes, leídos de config.py (se editan allí, RF-13)
    st.markdown("### Umbrales vigentes")
    st.write(f"Umbral de EAR: {config.UMBRAL_EAR}")
    st.write(f"Duración mínima: {config.UMBRAL_SEGUNDOS} s")

def cargar_eventos():
    """Devuelve los eventos de la sesión como tabla.

    TEMPORAL: usa los 4 eventos del ejemplo de docs/05, sección 4.
    Cuando exista database.obtener_resumen (Lorena, día 3), esta función
    leerá la base de datos y el resto del panel no cambia.
    """
    # Lista de eventos de ejemplo: hora, duración en segundos y EAR mínimo
    eventos = [
        {"hora": "10:00:05", "duracion_s": 2.58, "ear_minimo": 0.142},
        {"hora": "10:01:40", "duracion_s": 2.10, "ear_minimo": 0.135},
        {"hora": "10:03:10", "duracion_s": 3.05, "ear_minimo": 0.150},
        {"hora": "10:05:30", "duracion_s": 2.40, "ear_minimo": 0.128},
    ]
    # Convierte la lista en una tabla de pandas
    return pd.DataFrame(eventos)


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

# Cartel que avisa que los datos todavía no vienen de la base de datos
st.info("Datos de ejemplo: el panel aún no está conectado a la base de datos.")

# Carga la tabla de eventos
tabla = cargar_eventos()

# Estado de la sesión (RF-15): se decide según haya eventos o no
st.markdown("### Estado de la sesión")
st.write(f"Conductor: {config.ALIAS_CONDUCTOR} · Vehículo: {config.ALIAS_VEHICULO}")

# Si no hay eventos, avisa en vez de mostrar indicadores vacíos
if tabla.empty:
    st.info("Aún no hay eventos registrados.")
else:
    # Indicadores (RF-16): todos se calculan a partir de la tabla
    st.markdown("### Indicadores")
    col1, col2, col3, col4 = st.columns(4)

    # Número de eventos = cantidad de filas
    col1.metric("Eventos", len(tabla))

    # Duración promedio de los eventos
    col2.metric("Duración promedio", f"{tabla['duracion_s'].mean():.2f} s")

    # Duración máxima de los eventos
    col3.metric("Duración máxima", f"{tabla['duracion_s'].max():.2f} s")

    # EAR más bajo de toda la sesión
    col4.metric("EAR mínimo", f"{tabla['ear_minimo'].min():.3f}")

    # Historial de eventos (RF-17), ordenado por hora
    st.markdown("### Historial de eventos")
    # Copia de la tabla con nombres de columna en español (RNF-06)
    tabla_vista = tabla.sort_values("hora").rename(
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