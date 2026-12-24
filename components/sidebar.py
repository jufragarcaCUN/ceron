# components/sidebar.py
# pyrefly: ignore[missing-import]
import streamlit as st
import pandas as pd

EXCEL_PATH = "consolidado_marcas_uno_y_dos_v2.xlsx"

HOJAS = {
    "v_no_conoce":     {"version": "Antigua", "segmento": "No conoce"},
    "v_conoce_no_est": {"version": "Antigua", "segmento": "Conoce (no estudiante)"},
    "v_estudiantes":   {"version": "Antigua", "segmento": "Estudiantes"},
    "n_no_conoce":     {"version": "Nueva",   "segmento": "No conoce"},
    "n_conoce_no_est": {"version": "Nueva",   "segmento": "Conoce (no estudiante)"},
}

# Emoji por ciudad según su "vibe"
EMOJI_CIUDAD = {
    "Barranquilla": "🌊",
    "Cartagena de Indias": "🌊",
    "Santa Marta": "🌊",
    "Montería": "🌊",
    "Bogotá, D.C.": "🏔️",
    "Bucaramanga": "🏔️",
    "Ibagué": "🏔️",
    "Neiva": "🏔️",
    "Yopal": "🏔️",
    "Pereira": "🏔️",
    "Medellín": "🌇",
    "Santiago de Cali": "🌇",
    "Villavicencio": "🌇",
    "Sincelejo": "🌾",
}


@st.cache_data(show_spinner="Leyendo el Excel…")
def _cargar_hojas(ruta):
    xls = pd.ExcelFile(ruta)
    hojas = {}
    for nombre in HOJAS:
        if nombre in xls.sheet_names:
            hojas[nombre] = pd.read_excel(ruta, sheet_name=nombre)
        else:
            hojas[nombre] = pd.DataFrame()
    return hojas


def _detectar_ciudad(df):
    for c in ["ciudad", "En_qué_ciudad_vive_actualmente", "en_que_ciudad_vive_actualmente"]:
        if c in df.columns:
            return c
    for c in df.columns:
        if "ciudad" in str(c).lower():
            return c
    return None


def _norm_ciudad(v):
    if pd.isna(v):
        return None
    s = str(v).strip()
    if not s:
        return None
    if s == "Bogotá D.C.":
        return "Bogotá, D.C."
    if s == "Cali":
        return "Santiago de Cali"
    return s


def render_sidebar():
    hojas_raw = _cargar_hojas(EXCEL_PATH)

    ciudades_set = set()
    for df in hojas_raw.values():
        col = _detectar_ciudad(df)
        if col:
            for v in df[col].dropna():
                c = _norm_ciudad(v)
                if c:
                    ciudades_set.add(c)
    ciudades = sorted(ciudades_set)

    if "ciudad_sel" not in st.session_state:
        st.session_state.ciudad_sel = "Todos"

    st.markdown("""
    <style>
        section[data-testid="stSidebar"] {
            background: #052e16 !important;
            border-right: 1px solid rgba(148, 189, 13, 0.25);
        }
        section[data-testid="stSidebar"] .stButton button {
            width: 100%;
            text-align: left;
            background: transparent;
            border: none;
            color: #d1fae5;
            font-weight: 600;
            font-size: 0.86rem;
            padding: 0.65rem 0.8rem;
            border-radius: 10px;
            border-left: 3px solid transparent;
            transition: all 0.2s ease;
        }
        section[data-testid="stSidebar"] .stButton button:hover {
            background: rgba(148, 189, 13, 0.15);
            color: #ffffff;
            border-left-color: #94bd0d;
        }
        section[data-testid="stSidebar"] .stButton button:focus:not(:active) {
            border-color: transparent;
            color: #ffffff;
        }
        .sb-brand { text-align: center; padding: 0.4rem 0 1.2rem; }
        .sb-brand .logo { font-size: 2rem; color: #94bd0d; }
        .sb-brand .cun {
            display: block; font-size: 1.7rem; font-weight: 900;
            color: #ffffff; letter-spacing: 1px; line-height: 1;
        }
        .sb-brand .sub {
            display: block; font-size: 0.7rem; color: #a7f3d0;
            letter-spacing: 1px; margin-top: 2px;
        }
        .sb-label {
            font-size: 0.65rem; font-weight: 700; color: #86efac;
            letter-spacing: 2px; text-transform: uppercase;
            margin: 0.9rem 0 0.4rem 0.2rem;
        }
    </style>
    """, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("""
        <div class="sb-brand">
            <div class="logo">📊</div>
            <span class="cun">CUN</span>
            <span class="sub">Percepción de Marca</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="sb-label">Navegación</div>', unsafe_allow_html=True)
        st.page_link("index.py", label="Portada", icon="🏠")
        st.page_link("pages/resultados.py", label="Resultados", icon="📊")
        st.page_link("pages/atributos.py", label="atributos", icon="📐")

        st.markdown('<div class="sb-label">Ciudades</div>', unsafe_allow_html=True)

        if st.button("🌐 Todos", key="btn_todos"):
            st.session_state.ciudad_sel = "Todos"
            st.rerun()

        for c in ciudades:
            emoji = EMOJI_CIUDAD.get(c, "🏙️")
            if st.button(f"{emoji} {c}", key=f"btn_{c}"):
                st.session_state.ciudad_sel = c
                st.rerun()

    ciudad_sel = st.session_state.ciudad_sel
    hojas_filtradas = {}
    for nombre, df in hojas_raw.items():
        col = _detectar_ciudad(df)
        if ciudad_sel == "Todos":
            hojas_filtradas[nombre] = df.copy() if not df.empty else df
        else:
            if col and not df.empty:
                hojas_filtradas[nombre] = df[df[col].apply(_norm_ciudad) == ciudad_sel].copy()
            else:
                hojas_filtradas[nombre] = df.iloc[0:0].copy()

    st.session_state["hojas_filtradas"] = hojas_filtradas
    return ciudad_sel, hojas_filtradas