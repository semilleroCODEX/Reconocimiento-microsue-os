import streamlit as st
import cv2
import dlib
import numpy as np
from scipy.spatial import distance as dist
from PIL import Image
import io
from pathlib import Path

# ============================================================
# SOMNUS AI
# Prototipo de detección de microsueño mediante análisis facial
# ============================================================

st.set_page_config(
    page_title="SOMNUS AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# ESTILO
# -----------------------------
st.markdown(
    """
    <style>
    .stApp {
        background: #f3f6fa;
    }

    section[data-testid="stSidebar"] {
        background: #071426;
    }

    section[data-testid="stSidebar"] * {
        color: white;
    }

    .hero {
        background: linear-gradient(135deg, #071426, #102a46);
        padding: 32px 38px;
        border-radius: 0 0 18px 18px;
        color: white;
        margin-bottom: 25px;
        box-shadow: 0 8px 25px rgba(0,0,0,.12);
    }

    .hero h1 {
        margin: 0;
        font-size: 42px;
        font-weight: 700;
    }

    .hero p {
        margin: 8px 0 0 0;
        color: #d8e4f2;
    }

    .status {
        background: #ffffff;
        border: 1px solid #dbe3ec;
        border-radius: 14px;
        padding: 22px;
        text-align: center;
        box-shadow: 0 3px 12px rgba(0,0,0,.05);
    }

    .status-title {
        color: #64748b;
        font-size: 14px;
        margin-bottom: 8px;
    }

    .status-value {
        color: #071426;
        font-size: 25px;
        font-weight: 700;
    }

    .card {
        background: white;
        border: 1px solid #dbe3ec;
        border-radius: 14px;
        padding: 24px;
        box-shadow: 0 3px 12px rgba(0,0,0,.05);
    }

    .result-open {
        background: #e8f8ef;
        border-left: 6px solid #16a34a;
        padding: 18px;
        border-radius: 10px;
        font-weight: 700;
        color: #166534;
    }

    .result-warning {
        background: #fff1f2;
        border-left: 6px solid #dc2626;
        padding: 18px;
        border-radius: 10px;
        font-weight: 700;
        color: #991b1b;
    }

    .small {
        color: #64748b;
        font-size: 13px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# SIDEBAR
# -----------------------------
with st.sidebar:
    st.markdown("## 🧠 SOMNUS AI")
    st.caption("Inteligencia de Seguridad del Conductor")

    st.divider()

    st.markdown("### Panel de control")
    st.info(
        "Sistema académico de inteligencia artificial para apoyar "
        "la detección de posibles episodios de microsueño mediante análisis facial."
    )

    st.markdown("### Parámetros")

    ear_threshold = st.slider(
        "Ojea umbral",
        min_value=0.15,
        max_value=0.35,
        value=0.21,
        step=0.01,
        help="Un EAR inferior al umbral puede indicar cierre de ojos.",
    )

    st.markdown(
        "Un valor EAR inferior al umbral puede indicar cierre de ojos."
    )

    st.markdown("### Sistema")
    st.success("● Facial motor disponible")

    st.markdown("### Tecnología")
    st.write("Dlib + OpenCV + SciPy")


# -----------------------------
# FUNCIONES
# -----------------------------
@st.cache_resource
def load_models():
    detector = dlib.get_frontal_face_detector()

    possible_models = [
        Path("shape_predictor_68_face_landmarks.dat"),
        Path("shape_predictor_70_face_landmarks.dat"),
        Path("models/shape_predictor_68_face_landmarks.dat"),
        Path("models/shape_predictor_70_face_landmarks.dat"),
        Path("data/shape_predictor_68_face_landmarks.dat"),
        Path("data/shape_predictor_70_face_landmarks.dat"),
    ]

    model_path = next((p for p in possible_models if p.exists()), None)

    if model_path is None:
        # Buscar archivos .dat en el proyecto por si tienen otro nombre.
        dat_files = list(Path(".").glob("*.dat"))
        if not dat_files:
            dat_files = list(Path("models").glob("*.dat")) if Path("models").exists() else []

        if dat_files:
            model_path = dat_files[0]

    if model_path is None:
        return detector, None, None

    predictor = dlib.shape_predictor(str(model_path))
    return detector, predictor, str(model_path)


def eye_aspect_ratio(eye):
    """Calcula el Eye Aspect Ratio (EAR)."""
    a = dist.euclidean(eye[1], eye[5])
    b = dist.euclidean(eye[2], eye[4])
    c = dist.euclidean(eye[0], eye[3])

    if c == 0:
        return 0.0

    return (a + b) / (2.0 * c)


def shape_to_np(shape):
    """Convierte los puntos dlib a un arreglo NumPy."""
    coords = np.zeros((shape.num_parts, 2), dtype="int")

    for i in range(shape.num_parts):
        coords[i] = (shape.part(i).x, shape.part(i).y)

    return coords


def analyze_face(image_bgr, detector, predictor, threshold):
    """Analiza una imagen y devuelve la imagen anotada y resultados."""
    frame = image_bgr.copy()

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = detector(gray, 0)

    results = []

    for face in faces:
        landmarks = predictor(gray, face)
        points = shape_to_np(landmarks)

        # Este análisis utiliza la distribución estándar de 68 puntos.
        if len(points) < 68:
            continue

        # Ojo derecho e izquierdo según el modelo facial de 68 puntos.
        right_eye = points[36:42]
        left_eye = points[42:48]

        right_ear = eye_aspect_ratio(right_eye)
        left_ear = eye_aspect_ratio(left_eye)

        ear = (right_ear + left_ear) / 2.0

        eyes_closed = ear < threshold

        # Marco facial
        x1 = max(0, face.left())
        y1 = max(0, face.top())
        x2 = min(frame.shape[1], face.right())
        y2 = min(frame.shape[0], face.bottom())

        # Color de los ojos
        eye_color = (0, 255, 0)

        cv2.polylines(
            frame,
            [right_eye],
            True,
            eye_color,
            2,
        )

        cv2.polylines(
            frame,
            [left_eye],
            True,
            eye_color,
            2,
        )

        # Dibujar puntos faciales
        for (x, y) in points:
            cv2.circle(frame, (int(x), int(y)), 1, (0, 255, 0), -1)

        # Estado
        if eyes_closed:
            state = "POSIBLE MICROSUEÑO"
            text_color = (0, 0, 255)
        else:
            state = "OJOS ABIERTOS"
            text_color = (0, 255, 0)

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (255, 180, 0),
            2,
        )

        cv2.putText(
            frame,
            state,
            (x1, max(30, y1 - 15)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            text_color,
            2,
            cv2.LINE_AA,
        )

        cv2.putText(
            frame,
            f"EAR: {ear:.3f}",
            (x1, min(frame.shape[0] - 15, y2 + 25)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            text_color,
            2,
            cv2.LINE_AA,
        )

        results.append(
            {
                "ear": ear,
                "state": state,
                "eyes_closed": eyes_closed,
            }
        )

    return frame, results


# -----------------------------
# CARGAR MODELOS
# -----------------------------
try:
    detector, predictor, model_used = load_models()
except Exception as e:
    detector = None
    predictor = None
    model_used = None
    model_error = str(e)
else:
    model_error = None


# -----------------------------
# ENCABEZADO
# -----------------------------
st.markdown(
    """
    <div class="hero">
        <h1>🧠 SOMNUS AI</h1>
        <p>INTELIGENCIA DE SEGURIDAD DEL CONDUCTOR</p>
        <p>Sistema inteligente de detección de microsueño</p>
        <br>
        <span style="
            background:#00695c;
            padding:10px 18px;
            border-radius:20px;
            font-weight:600;
        ">● SISTEMA OPERATIVO</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# ESTADOS
# -----------------------------
c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(
        """
        <div class="status">
            <div class="status-title">🟢 Sistema</div>
            <div class="status-value">ACTIVO</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c2:
    st.markdown(
        """
        <div class="status">
            <div class="status-title">👁️ Visión artificial</div>
            <div class="status-value">PREPARADA</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c3:
    st.markdown(
        """
        <div class="status">
            <div class="status-title">🚗 Monitoreo</div>
            <div class="status-value">LISTO</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# -----------------------------
# CÁMARA
# -----------------------------
st.markdown("## 📷 Captura y análisis facial")

st.markdown(
    """
    <div class="card">
        <h3>📷 Análisis del conductor</h3>
        <p>Realiza una captura utilizando la cámara.</p>
        <p>SOMNUS AI analizará el rostro y calculará el Eye Aspect Ratio (EAR).</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")

if model_error:
    st.error(
        "No se pudo cargar el modelo facial. "
        "Revisa el archivo .dat del proyecto.\n\n"
        f"Detalle: {model_error}"
    )
elif predictor is None:
    st.warning(
        "Falta el modelo facial .dat. "
        "Coloca en la carpeta del proyecto uno de estos archivos: "
        "shape_predictor_68_face_landmarks.dat"
    )
else:
    st.success(f"Motor facial disponible · Modelo: {Path(model_used).name}")

# IMPORTANTE:
# st.camera_input toma una foto y evita mantener un componente de video
# actualizándose continuamente, lo que reduce los errores React/removeChild.
photo = st.camera_input(
    "Capturar imagen del conductor",
    key="somnus_camera",
)

# Alternativa por si el navegador no permite cámara.
uploaded = st.file_uploader(
    "O selecciona una imagen",
    type=["jpg", "jpeg", "png"],
    key="somnus_upload",
)

image_source = photo if photo is not None else uploaded

if image_source is not None and predictor is not None:
    try:
        image_bytes = image_source.getvalue()
        pil_image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        image_rgb = np.array(pil_image)
        image_bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)

        analyzed, results = analyze_face(
            image_bgr,
            detector,
            predictor,
            ear_threshold,
        )

        analyzed_rgb = cv2.cvtColor(analyzed, cv2.COLOR_BGR2RGB)

        st.divider()
        st.markdown("## 🔎 Resultado del análisis")

        if len(results) == 0:
            st.warning(
                "No se detectó un rostro. "
                "Ubica el rostro frente a la cámara e intenta nuevamente."
            )
        else:
            st.image(
                analyzed_rgb,
                caption="Análisis facial SOMNUS AI",
                use_container_width=True,
            )

            # Si hay varios rostros, mostramos el primero para el prototipo.
            result = results[0]
            ear_value = result["ear"]
            state = result["state"]

            a, b, c = st.columns(3)

            with a:
                st.metric("Rostros detectados", len(results))

            with b:
                st.metric("EAR", f"{ear_value:.3f}")

            with c:
                st.metric("Umbral EAR", f"{ear_threshold:.2f}")

            st.write("")

            if result["eyes_closed"]:
                st.error(
                    "🚨 POSIBLE MICROSUEÑO\n\n"
                    "Los ojos presentan un EAR inferior al umbral configurado."
                )
            else:
                st.success(
                    "🟢 OJOS ABIERTOS\n\n"
                    "No se identifica cierre ocular en esta captura."
                )

            st.caption(
                "Nota: este prototipo realiza análisis sobre una captura. "
                "La detección continua en tiempo real se puede incorporar "
                "posteriormente."
            )

    except Exception as e:
        st.error(f"No fue posible analizar la imagen: {e}")

# -----------------------------
# EVOLUCIÓN DEL PROYECTO
# -----------------------------
st.divider()

st.markdown("## 🚀 Evolución de SOMNUS AI")

st.markdown(
    """
    <div class="card">
        <p>El prototipo actual permite analizar:</p>
        <ul>
            <li>Detección facial</li>
            <li>68 puntos faciales</li>
            <li>Relación de aspecto ocular (EAR)</li>
            <li>Identificación de posible cierre de ojos</li>
            <li>Alerta de posible microsueño</li>
        </ul>

        <p><b>Próximas etapas:</b></p>
        <ul>
            <li>Monitoreo continuo</li>
            <li>Histórico de eventos</li>
            <li>Detección de uso de celular</li>
            <li>Uso del cinturón de seguridad</li>
            <li>Integración con telemetría</li>
            <li>Perfil de riesgo del conductor</li>
        </ul>
    </div>
    """,
    unsafe_allow_html=True,
)
