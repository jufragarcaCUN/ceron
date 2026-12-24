# pages/no_conocedores.py
from pathlib import Path
import re
import sys
import unicodedata

import numpy as np
import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from components.sidebar import render_sidebar  # pyrefly: ignore[missing-import]

try:
    st.set_page_config(
        page_title="No Conocedores · Antigua vs. Nueva · CUN",
        page_icon="🔍",
        layout="wide",
    )
except st.errors.StreamlitAPIException:
    pass

# ============================================================
# 2. PREGUNTAS (SIN HABLAR DE HOJAS NI DATAFRAMES)
# ============================================================

PARES_EQUIPARABLES: list[tuple[str, str, str, str]] = [
    (
        "Transmisión por el nombre CUN",
        "sin_conocerla_que_le_transmite_el_nombre_cun",
        "Sin_conocerla_qué_le_transmite_el_nombre_CUN",
        "Afecto/confianza inicial ante el estímulo nominal. Presente en Antigua y Nueva.",
    ),
    (
        "Tipo de institución por nombre (costo inferido)",
        "por_el_nombre_que_tipo_de_institucion_cree_que_es",
        "Por_el_nombre_CUN_qué_tipo_de_institución_cree_que_es",
        "Posicionamiento de precio inferido antes de tener experiencia de marca. Presente en Antigua y Nueva.",
    ),
]

SIN_PAR_VIEJA: list[tuple[str, str, str]] = [
    (
        "A qué le suena el nombre Corporación Unificada Nacional",
        "a_que_le_suena_el_nombre_corporacion_unificada_nacional",
        "Decodificación literal del nombre completo. Mide un constructo distinto al encuadre "
        "categórico/actitudinal de la versión nueva; forzar un cruce introduciría error de "
        "medición sistemático.",
    ),
    (
        "Qué cree que ofrece esta institución",
        "que_cree_que_ofrece_esta_institucion",
        "Inferir oferta académica sin contacto previo eleva la varianza por respuesta aleatoria; "
        "en el rediseño se retiró para proteger la fiabilidad del instrumento en no conocedores.",
    ),
]

COLS_SOLO_NUEVA: list[tuple[str, str]] = [
    (
        "Asociación principal por nombre",
        "Únicamente_por_el_nombre_con_qué_tipo_de_institución_la_asocia_principalmente",
    ),
    (
        "Canales donde busca información educativa",
        "Cuando_usted_busca_o_necesita_información_sobre_cursos_carreras_o_temas_educativos_cuáles_so",
    ),
    (
        "Programa percibido según empleo/región",
        "Según_las_necesidades_de_empleo_y_desarrollo_de_su_ciudad_o_región_cuál_cree_que_es_el_progra",
    ),
]

COLS_MERCADEO_ESTUDIANTES_VIEJA: list[tuple[str, str]] = [
    ("Aspectos en los que destaca", "en_que_aspectos_cree_que_destaca_la_cun"),
    ("Volvería a elegir la CUN", "volveria_a_elegir_la_cun"),
    (
        "Factor que más influyó en su decisión",
        "que_fue_lo_que_mas_influyo_en_su_decision_de_estudiar_en_la_cun",
    ),
    ("Qué es lo mejor de la CUN", "que_es_lo_mejor_de_la_cun"),
    ("Qué es lo peor de la CUN", "que_es_lo_peor_de_la_cun"),
    (
        "Palabra o frase corta descriptiva",
        "si_tuviera_que_describir_la_cun_en_una_palabra_o_frase_corta_cual_seria",
    ),
]

_VACIOS = {
    "",
    "nan",
    "none",
    "null",
    "sin dato",
    "sin respuesta",
    "n/a",
    "na",
    "no sabe",
    ".",
}

# ============================================================
# 3. ESTILO VISUAL CUN
# ============================================================

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap');
html, body, [class*="css"] { font-family: 'Montserrat', sans-serif !important; }
.stApp { background-color: #eef2f6; color: #1e293b; }
.block-container { padding: 1.5rem 2rem 3rem !important; max-width: 100% !important; }

.titulo-pagina { color: #0f2c4c; font-size: 1.65rem; font-weight: 900; margin-bottom: 0.25rem; }
.subtitulo-pagina { color: #64748b; font-size: 0.88rem; margin-bottom: 1.2rem; }

.pbi-card {
    background: #fff; border: 1px solid #dbe3ec; border-radius: 16px;
    overflow: hidden; box-shadow: 0 4px 15px rgba(15,44,76,0.07);
    margin-bottom: 1rem; transition: all 0.25s ease;
}
.pbi-card:hover { transform: translateY(-4px); box-shadow: 0 10px 25px rgba(15,44,76,0.14); }
.pbi-head {
    background: linear-gradient(110deg, #0f2c4c, #17456c); color: #fff;
    font-weight: 800; font-size: 0.84rem; padding: 0.85rem 1rem;
    text-align: center; letter-spacing: 0.02em;
}
.pbi-head-verde { background: linear-gradient(110deg, #056734, #16834b); }
.pbi-body { padding: 0.85rem 0.75rem 0.5rem; }
.pbi-meta { font-size: 0.73rem; color: #64748b; margin: 0.3rem 0 0.5rem; font-weight: 600; }

.kpi-card {
    background: #fff; border: 1px solid #dbe3ec; border-radius: 14px;
    padding: 1rem 1.1rem; box-shadow: 0 3px 12px rgba(15,44,76,0.06);
}
.kpi-label { color: #64748b; font-size: 0.7rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; }
.kpi-value { color: #0f2c4c; font-size: 1.65rem; font-weight: 900; margin-top: 0.2rem; }
.kpi-desc { color: #94a3b8; font-size: 0.68rem; margin-top: 0.1rem; }

.seccion-titulo { color: #0f2c4c; font-weight: 900; font-size: 1.12rem; margin: 1.3rem 0 0.25rem; }
.seccion-descripcion { color: #64748b; font-size: 0.76rem; margin-bottom: 0.8rem; }

.bar-row { display: flex; align-items: center; gap: 0.6rem; font-size: 0.78rem; margin-bottom: 0.5rem; }
.bar-label { flex: 0 0 32%; color: #334155; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.bar-track { flex: 1; background: #e2e8f0; border-radius: 6px; height: 16px; overflow: hidden; }
.bar-fill { display: block; height: 100%; background: linear-gradient(90deg, #94bd0d, #056734); border-radius: 6px; }
.bar-value { flex: 0 0 90px; text-align: right; color: #0f2c4c; font-weight: 800; }

.justif-box {
    background: #f8fafc; border-left: 4px solid #056734;
    border-radius: 8px; padding: 0.9rem 1.1rem;
    font-size: 0.8rem; color: #334155; line-height: 1.6;
    margin-bottom: 1rem;
}
.justif-box strong { color: #0f2c4c; }
.justif-box ul { margin: 0.4rem 0 0 1.1rem; padding: 0; }
.justif-box li { margin-bottom: 0.3rem; }
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# 4. HELPERS
# ============================================================


def _norm(valor: str) -> str:
    s = (
        unicodedata.normalize("NFKD", str(valor))
        .encode("ascii", "ignore")
        .decode("utf-8")
    )
    return re.sub(r"\s+", " ", s.strip().lower())


def _es_vacio(v) -> bool:
    if pd.isna(v):
        return True
    return str(v).strip().lower() in _VACIOS


def _obtener_datos_sidebar():
    resultado = render_sidebar()
    ciudad_sel = "Todos"
    hojas = {}
    if isinstance(resultado, tuple) and len(resultado) == 2:
        c_raw, h_raw = resultado
        if isinstance(c_raw, str) and c_raw.strip():
            ciudad_sel = c_raw.strip()
        if isinstance(h_raw, dict):
            hojas = {str(k): v for k, v in h_raw.items() if isinstance(v, pd.DataFrame)}
    if not hojas and isinstance(st.session_state.get("hojas_filtradas"), dict):
        hojas = {
            str(k): v
            for k, v in st.session_state["hojas_filtradas"].items()
            if isinstance(v, pd.DataFrame)
        }
    if ciudad_sel == "Todos" and isinstance(st.session_state.get("ciudad_sel"), str):
        if st.session_state["ciudad_sel"].strip():
            ciudad_sel = st.session_state["ciudad_sel"].strip()
    return ciudad_sel, hojas


def _buscar_hoja(hojas, candidatos):
    limpias = {k: v for k, v in hojas.items() if "cuarentena" not in _norm(k)}
    for cand in candidatos:
        if cand in limpias:
            return limpias[cand]
    for nombre, df in limpias.items():
        cn = _norm(nombre)
        if any(cand in cn for cand in candidatos):
            return df
    return None


def _resolver_columna(df, col_esperada):
    if not isinstance(df, pd.DataFrame) or df.empty:
        return None
    if col_esperada in df.columns:
        return col_esperada
    objetivo = _norm(col_esperada).replace(" ", "_")
    for c in df.columns:
        if _norm(str(c)).replace(" ", "_") == objetivo:
            return c
    for c in df.columns:
        if objetivo in _norm(str(c)).replace(" ", "_"):
            return c
    return None


def _freq(df, col_esperada):
    if not isinstance(df, pd.DataFrame) or df.empty:
        return pd.DataFrame(columns=["categoria", "n", "pct"])
    real = _resolver_columna(df, col_esperada)
    if not real:
        return pd.DataFrame(columns=["categoria", "n", "pct"])
    serie = df[real].astype(str).str.strip()
    serie = serie[~serie.apply(_es_vacio)]
    if serie.empty:
        return pd.DataFrame(columns=["categoria", "n", "pct"])
    vc = serie.value_counts()
    total = max(int(vc.sum()), 1)
    return pd.DataFrame(
        {
            "categoria": vc.index,
            "n": vc.values.astype(int),
            "pct": np.round(vc.values / total * 100, 1),
        }
    )


def _bar_html(df_cat):
    if df_cat.empty:
        return None
    top = df_cat.head(8).copy()
    max_pct = float(top["pct"].max()) if not top.empty else 100.0
    if max_pct <= 0:
        max_pct = 1.0
    html = ""
    for _, row in top.iterrows():
        pct = row["pct"]
        n = row["n"]
        ancho = round((pct / max_pct) * 100)
        html += (
            '<div class="bar-row">'
            f'<span class="bar-label">{row["categoria"]}</span>'
            '<span class="bar-track">'
            f'<span class="bar-fill" style="width:{ancho}%;"></span>'
            "</span>"
            f'<span class="bar-value">{n:,} ({pct:.1f}%)</span>'
            "</div>"
        )
    return html


# ============================================================
# 5. RENDER DE TARJETAS
# ============================================================


def _tarjeta_pregunta(titulo, badge, df, col, key):
    df_f = _freq(df, col)
    html = _bar_html(df_f)
    if not html:
        return
    st.markdown(
        f'<div class="pbi-card"><div class="pbi-head{" pbi-head-verde" if badge == "Nueva" else ""}">'
        f"ENCUESTA {badge.upper()} · {titulo.upper()}</div>"
        '<div class="pbi-body">'
        f'<div class="pbi-meta">n = {int(df_f["n"].sum()):,}</div>'
        f"{html}</div></div>",
        unsafe_allow_html=True,
    )


def _justificacion_no_conocedores():
    st.markdown(
        """
        <div class="justif-box">
        <strong>Justificación metodológica · No Conocedores (Cocoon Branding)</strong>
        <ul>
            <li><strong>Universo de referencia:</strong> los no conocedores evalúan la marca
            solo por estímulo nominal, sin experiencia previa. Por eso las preguntas de
            posicionamiento (PODs), reputación (NPS, confianza) y atributos (calidad, precio,
            flexibilidad, innovación) no aplican aquí; se miden en conocedores.</li>
            <li><strong>Pares equiparables Antigua vs. Nueva:</strong> "Transmisión por el nombre"
            y "Tipo de institución por nombre (costo inferido)" miden el mismo constructo de
            afecto/confianza inicial y posicionamiento de precio inferido. Se comparan lado a
            lado porque están presentes en ambas encuestas.</li>
            <li><strong>Preguntas exclusivas de la Antigua:</strong> "A qué le suena el nombre
            completo" y "Qué cree que ofrece" miden decodificación literal y especulación de
            oferta; se retiraron en el rediseño para proteger la fiabilidad y evitar varianza
            por respuesta aleatoria en no conocedores.</li>
            <li><strong>Preguntas exclusivas de la Nueva:</strong> "Asociación principal por
            nombre", "Canales donde busca información" y "Programa percibido según
            empleo/región" consolidan el encuadre de categoría y el comportamiento de búsqueda
            en el segmento de no conocedores.</li>
            <li><strong>Bloque de Mercadeo/Estudiantes excluido:</strong> preguntas de
            experiencia (destaca, volvería a elegir, mejor/peor, influencia de decisión)
            corresponden a estudiantes con contacto previo; incluirlas en no conocedores
            sesga el constructo y tiene baja potencia muestral.</li>
        </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 6. MAIN
# ============================================================


def main():
    st.markdown(
        '<div class="titulo-pagina">No Conocedores · Antigua vs. Nueva · CUN</div>'
        '<div class="subtitulo-pagina">Cocoon Branding · Estímulo nominal sin experiencia previa · '
        "¿Qué transmite el nombre y cómo se encuadra la CUN en la categoría?</div>",
        unsafe_allow_html=True,
    )

    _justificacion_no_conocedores()

    ciudad_sel, hojas = _obtener_datos_sidebar()
    df_vieja = _buscar_hoja(
        hojas, ["v_no_conoce", "no_conoce_vieja", "vieja_no_conoce"]
    )
    df_nueva = _buscar_hoja(
        hojas, ["n_no_conoce", "no_conoce_nueva", "nueva_no_conoce"]
    )

    # KPIs de participación
    k1, k2 = st.columns(2)
    if df_vieja is not None and not df_vieja.empty:
        with k1:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">Encuesta Antigua</div>'
                f'<div class="kpi-value">{len(df_vieja):,}</div>'
                f'<div class="kpi-desc">No conocedores · {ciudad_sel}</div></div>',
                unsafe_allow_html=True,
            )
    if df_nueva is not None and not df_nueva.empty:
        with k2:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">Encuesta Nueva</div>'
                f'<div class="kpi-value">{len(df_nueva):,}</div>'
                f'<div class="kpi-desc">No conocedores · {ciudad_sel}</div></div>',
                unsafe_allow_html=True,
            )

    # 1) Pares equiparables
    for titulo, col_v, col_n, desc in PARES_EQUIPARABLES:
        st.markdown(
            f'<div class="seccion-titulo">{titulo}</div>'
            f'<div class="seccion-descripcion">{desc}</div>',
            unsafe_allow_html=True,
        )
        c_v, c_n = st.columns(2, gap="medium")
        with c_v:
            _tarjeta_pregunta(titulo, "Antigua", df_vieja, col_v, f"par_v_{titulo}")
        with c_n:
            _tarjeta_pregunta(titulo, "Nueva", df_nueva, col_n, f"par_n_{titulo}")

    # 2) Exclusivas de la Antigua
    st.markdown(
        '<div class="seccion-titulo">Preguntas exclusivas de la Encuesta Antigua</div>'
        '<div class="seccion-descripcion">Sin equivalente en la Nueva · se muestran como contexto histórico</div>',
        unsafe_allow_html=True,
    )
    cols_va = st.columns(2, gap="medium")
    for idx, (titulo_v, col_v, sustento) in enumerate(SIN_PAR_VIEJA):
        with cols_va[idx % 2]:
            _tarjeta_pregunta(titulo_v, "Antigua", df_vieja, col_v, f"sinpar_v_{col_v}")
            st.markdown(
                f'<div class="justif-box"><strong>Por qué no se cruza:</strong> {sustento}</div>',
                unsafe_allow_html=True,
            )

    # 3) Exclusivas de la Nueva
    st.markdown(
        '<div class="seccion-titulo">Preguntas exclusivas de la Encuesta Nueva</div>'
        '<div class="seccion-descripcion">Sin equivalente en la Antigua · encuadre actual de no conocedores</div>',
        unsafe_allow_html=True,
    )
    cols_nv = st.columns(3, gap="medium")
    for idx, (titulo_n, col_n) in enumerate(COLS_SOLO_NUEVA):
        with cols_nv[idx % 3]:
            _tarjeta_pregunta(titulo_n, "Nueva", df_nueva, col_n, f"solo_n_{col_n}")

    # 4) Bloque de Mercadeo/Estudiantes excluido
    st.markdown(
        '<div class="seccion-titulo">Bloque de Mercadeo / Estudiantes (excluido)</div>'
        '<div class="seccion-descripcion">Preguntas de experiencia previa · no aplican en no conocedores</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="justif-box">'
        "<strong>Por qué se excluye:</strong> evalúan experiencia o decisión de matrícula "
        "en un segmento sin contacto previo. Incluirlas sesga el constructo y tiene baja "
        "potencia muestral (llenado residual en no conocedores).</div>",
        unsafe_allow_html=True,
    )
    cols_m = st.columns(2, gap="medium")
    for idx, (titulo_m, col_m) in enumerate(COLS_MERCADEO_ESTUDIANTES_VIEJA):
        real = _resolver_columna(df_vieja, col_m) if df_vieja is not None else None
        n_validos = (
            int(df_vieja[real].notna().sum()) if real and df_vieja is not None else 0
        )
        if n_validos > 0:
            with cols_m[idx % 2]:
                st.markdown(
                    f'<div class="pbi-card"><div class="pbi-head">EXCLUIDO · {titulo_m.upper()}</div>'
                    '<div class="pbi-body">'
                    f'<div class="pbi-meta">No aplica en no conocedores</div>'
                    "</div></div>",
                    unsafe_allow_html=True,
                )


if __name__ == "__main__":
    main()
