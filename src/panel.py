"""Programa 2: panel de seguimiento (Streamlit).

Responsable: Sebastián Gil (frente C).
Ejecución: streamlit run src/panel.py
Reutiliza: estilos y estructura visual de referencia/app_v0_prototipo.py.
Regla: ningún indicador se escribe a mano (RNF-07).
"""

# Streamlit construye la página web del panel
import streamlit as st

# Textos compartidos del proyecto
import config

# Configura la pestaña del navegador y el diseño ancho
st.set_page_config(page_title="SOMNUS AI", page_icon="🧠", layout="wide")

# Encabezado del panel
st.title("🧠 SOMNUS AI")
st.subheader("Panel de seguimiento de eventos de posible microsueño")

# Aviso obligatorio de prototipo (RF-21)
st.warning(config.AVISO_PROTOTIPO)

# Mensaje temporal hasta que existan los indicadores (días 2 a 4)
st.info("Sprint 0: estructura del proyecto lista. El panel se construye entre los días 2 y 4.")
