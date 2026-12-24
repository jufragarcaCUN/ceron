import streamlit as st
import pandas as pd

# ============================================================
# 1. CONFIGURACIÓN GENERAL
# ============================================================

EXCEL_PATH = "consolidado_marcas_uno_y_dos_v2.xlsx"

HOJAS = {
    "v_no_conoce": {
        "version": "Antigua",
        "segmento": "No conoce",
    },
    "v_conoce_no_est": {
        "version": "Antigua",
        "segmento": "Conoce (no estudiante)",
    },
    "v_estudiantes": {
        "version": "Antigua",
        "segmento": "Estudiantes",
    },
    "n_no_conoce": {
        "version": "Nueva",
        "segmento": "No conoce",
    },
    "n_conoce_no_est": {
        "version": "Nueva",
        "segmento": "Conoce (no estudiante)",
    },
}


# ============================================================
# 2. EMOJIS POR CIUDAD
# ============================================================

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


# ============================================================
# 3. CARGA DE DATOS
# ============================================================


@st.cache_data(show_spinner="Leyendo el Excel…")
def _cargar_hojas(ruta):

    xls = pd.ExcelFile(ruta)

    hojas = {}

    for nombre in HOJAS:

        if nombre in xls.sheet_names:
            hojas[nombre] = pd.read_excel(
                ruta,
                sheet_name=nombre,
            )
        else:
            hojas[nombre] = pd.DataFrame()

    return hojas


# ============================================================
# 4. DETECCIÓN Y NORMALIZACIÓN DE CIUDADES
# ============================================================


def _detectar_ciudad(df):

    columnas_posibles = [
        "ciudad",
        "En_qué_ciudad_vive_actualmente",
        "en_que_ciudad_vive_actualmente",
    ]

    for columna in columnas_posibles:

        if columna in df.columns:
            return columna

    for columna in df.columns:

        if "ciudad" in str(columna).lower():
            return columna

    return None


def _norm_ciudad(valor):

    if pd.isna(valor):
        return None

    ciudad = str(valor).strip()

    if not ciudad:
        return None

    equivalencias = {
        "Bogotá D.C.": "Bogotá, D.C.",
        "Cali": "Santiago de Cali",
    }

    return equivalencias.get(ciudad, ciudad)


# ============================================================
# 5. SIDEBAR Y FILTROS
# ============================================================


def render_sidebar():

    # --------------------------------------------------------
    # 5.1. Cargar hojas del Excel
    # --------------------------------------------------------

    hojas_raw = _cargar_hojas(EXCEL_PATH)

    # --------------------------------------------------------
    # 5.2. Identificar ciudades disponibles
    # --------------------------------------------------------

    ciudades_set = set()

    for df in hojas_raw.values():

        columna_ciudad = _detectar_ciudad(df)

        if columna_ciudad:

            for valor in df[columna_ciudad].dropna():

                ciudad = _norm_ciudad(valor)

                if ciudad:
                    ciudades_set.add(ciudad)

    ciudades = sorted(ciudades_set)

    # --------------------------------------------------------
    # 5.3. Inicializar ciudad seleccionada
    # --------------------------------------------------------

    if "ciudad_sel" not in st.session_state:
        st.session_state.ciudad_sel = "Todos"

    # --------------------------------------------------------
    # 5.4. Estilos del sidebar
    # --------------------------------------------------------

    st.markdown(
        """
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

            .sb-brand {
                text-align: center;
                padding: 0.4rem 0 1.2rem;
            }

            .sb-brand .logo {
                font-size: 2rem;
                color: #94bd0d;
            }

            .sb-brand .cun {
                display: block;
                font-size: 1.7rem;
                font-weight: 900;
                color: #ffffff;
                letter-spacing: 1px;
                line-height: 1;
            }

            .sb-brand .sub {
                display: block;
                font-size: 0.7rem;
                color: #a7f3d0;
                letter-spacing: 1px;
                margin-top: 2px;
            }

            .sb-label {
                font-size: 0.65rem;
                font-weight: 700;
                color: #86efac;
                letter-spacing: 2px;
                text-transform: uppercase;
                margin: 0.9rem 0 0.4rem 0.2rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------
    # 5.5. Construcción del sidebar
    # --------------------------------------------------------

    with st.sidebar:

        st.markdown(
            """
            <div class="sb-brand">
                <div class="logo">📊</div>
                <span class="cun">CUN</span>
                <span class="sub">Percepción de Marca</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Navegación
        st.markdown(
            '<div class="sb-label">Navegación</div>',
            unsafe_allow_html=True,
        )
        st.page_link(
            "pages/reseumen_ejecutivo.py",
            label="Resumen Ejecutivo",
            icon="📋",
        )

        st.page_link(
            "index.py",
            label="Portada",
            icon="🏠",
        )

        st.page_link(
            "pages/resultados.py",
            label="Resultados",
            icon="📊",
        )

        st.page_link(
            "pages/atributos.py",
            label="Atributos",
            icon="📐",
        )

        st.page_link(
            "pages/reputacion.py",
            label="Reputación",
            icon="📐",
        )

        st.page_link(
            "pages/posicionamiento.py",
            label="Posicionamiento",
            icon="📐",
        )
        st.page_link(
            "pages/noconoce.py",
            label="No Conoce",
            icon="📐",
        )
        # Filtro por ciudades
        st.markdown(
            '<div class="sb-label">Ciudades</div>',
            unsafe_allow_html=True,
        )

        if st.button("🌐 Todos", key="btn_todos"):

            st.session_state.ciudad_sel = "Todos"
            st.rerun()

        for ciudad in ciudades:

            emoji = EMOJI_CIUDAD.get(ciudad, "🏙️")

            if st.button(
                f"{emoji} {ciudad}",
                key=f"btn_{ciudad}",
            ):

                st.session_state.ciudad_sel = ciudad
                st.rerun()

    # --------------------------------------------------------
    # 5.6. Aplicar filtro de ciudad a todas las hojas
    # --------------------------------------------------------

    ciudad_sel = st.session_state.ciudad_sel

    hojas_filtradas = {}

    for nombre, df in hojas_raw.items():

        columna_ciudad = _detectar_ciudad(df)

        if ciudad_sel == "Todos":

            hojas_filtradas[nombre] = df.copy() if not df.empty else df

        elif columna_ciudad and not df.empty:

            hojas_filtradas[nombre] = df[
                df[columna_ciudad].apply(_norm_ciudad) == ciudad_sel
            ].copy()

        else:

            hojas_filtradas[nombre] = df.iloc[0:0].copy()

    # --------------------------------------------------------
    # 5.7. Guardar datos filtrados y retornar resultados
    # --------------------------------------------------------

    st.session_state["hojas_filtradas"] = hojas_filtradas

    return ciudad_sel, hojas_filtradas
