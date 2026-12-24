# pages/reputacion.py
from pathlib import Path
import re
import sys
import unicodedata

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# 1. CONFIGURACIÓN GENERAL
# ============================================================

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from components.sidebar import render_sidebar  # pyrefly: ignore[missing-import]

try:
    st.set_page_config(
        page_title="Reputación y Conversión · CUN",
        page_icon="🏅",
        layout="wide",
    )
except st.errors.StreamlitAPIException:
    pass

# ============================================================
# 2. COLUMNAS DE LAS ENCUESTAS
# ============================================================

COL_CONFIANZA_VIEJA = "que_nivel_de_confianza_le_genera_la_cun"
COL_PROB_ESTUDIO_VIEJA = "que_tan_probable_es_que_estudie_en_la_cun"
COL_RECOM_VIEJA = "recomendaria_la_cun_a_alguien_cercano"
COL_BARRERA_VIEJA = "cual_seria_la_principal_razon_para_no_estudiar_en_la_cun"

COL_CONFIANZA_NUEVA = (
    "En_una_escala_de_1_a_5_cómo_calificarías_la_imagen_general_de_la_CUN_en_tu_entorno"
)
COL_PROB_INSCRIPCION_NUEVA = (
    "Qué_tan_probable_es_que_usted_o_un_familiar_cercano_considere_inscribirse_"
    "en_la_CUN_en_los_pró"
)
COL_NPS_NUEVA = (
    "Qué_tan_probable_es_que_recomiendes_la_CUN_a_un_amigo_familiar_o_"
    "compañero_que_busque_univers"
)
COL_BARRERA_NUEVA = (
    "Cuál_considera_que_es_el_principal_motivo_por_el_cual_NO_estudia_o_"
    "NO_se_ha_matriculado_en_la_CUN"
)

MAPA_IMAGEN_1_5 = {
    "1": 1,
    "1 - muy negativa": 1,
    "muy negativa": 1,
    "2": 2,
    "2 - negativa": 2,
    "negativa": 2,
    "3": 3,
    "3 - neutral": 3,
    "neutral": 3,
    "4": 4,
    "4 - positiva": 4,
    "positiva": 4,
    "5": 5,
    "5 - muy positiva": 5,
    "muy positiva": 5,
}

# ============================================================
# 3. ESTILO VISUAL CUN
# ============================================================

st.markdown(
    """
<style>
    .stApp {
        background-color: #eef2f6;
        color: #1e293b;
    }

    .block-container {
        padding: 1.5rem 2rem 3rem !important;
        max-width: 100% !important;
    }

    .chart-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 1.4rem 1.2rem;
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.08);
        margin-bottom: 1.2rem;
    }

    .chart-card.grafica {
        text-align: left;
    }

    .chart-card h3 {
        font-size: 1rem;
        font-weight: 800;
        color: #0f2c4c;
        margin: 0 0 0.25rem 0;
    }

    .chart-card .subtitulo {
        font-size: 0.78rem;
        color: #64748b;
        margin-bottom: 1rem;
    }

    .chart-card .badge-ver {
        display: inline-block;
        font-size: 0.65rem;
        font-weight: 800;
        text-transform: uppercase;
        padding: 0.2rem 0.6rem;
        border-radius: 999px;
        margin-bottom: 0.5rem;
    }

    .badge-antigua {
        background: #e2e8f0;
        color: #475569;
    }

    .badge-nueva {
        background: #dcfce7;
        color: #166534;
    }

    .chart-card .segmento {
        font-size: 0.78rem;
        color: #64748b;
        font-weight: 700;
    }

    .chart-card .num {
        font-size: 2.2rem;
        font-weight: 900;
        color: #056734;
    }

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

    div[data-testid="stPlotlyChart"] { border-radius: 10px; overflow: hidden; }
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# 4. DATOS DESDE SIDEBAR
# ============================================================


def _norm(valor: str) -> str:
    s = (
        unicodedata.normalize("NFKD", str(valor))
        .encode("ascii", "ignore")
        .decode("utf-8")
    )
    return re.sub(r"\s+", " ", s.strip().lower())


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


def _mapear_imagen_1_5(serie: pd.Series) -> pd.Series:
    num = pd.to_numeric(serie, errors="coerce")
    vals = serie.astype(str).map(
        lambda v: MAPA_IMAGEN_1_5.get(
            re.sub(r"\s+", " ", _norm(v).split("*")[0].strip())
        )
    )
    mapeada = num.where(num.between(1, 5), pd.to_numeric(vals, errors="coerce"))
    return mapeada.where(mapeada.between(1, 5)).dropna()


# ============================================================
# 5. CÁLCULOS (SIN "SIN DATO")
# ============================================================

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


def _es_vacio(v) -> bool:
    if pd.isna(v):
        return True
    return str(v).strip().lower() in _VACIOS


def _freq(df, col_esperada, nombre):
    if not isinstance(df, pd.DataFrame) or df.empty:
        return pd.DataFrame(columns=[nombre, "n", "pct"])
    real = _resolver_columna(df, col_esperada)
    if not real:
        return pd.DataFrame(columns=[nombre, "n", "pct"])
    serie = df[real].astype(str).str.strip()
    serie = serie[~serie.apply(_es_vacio)]
    if serie.empty:
        return pd.DataFrame(columns=[nombre, "n", "pct"])
    vc = serie.value_counts()
    total = max(int(vc.sum()), 1)
    return pd.DataFrame(
        {
            nombre: vc.index,
            "n": vc.values.astype(int),
            "pct": np.round(vc.values / total * 100, 1),
        }
    )


def _nps(df, col_esperada):
    vacio = {
        "n": 0,
        "nps": None,
        "prom_pct": 0.0,
        "pas_pct": 0.0,
        "det_pct": 0.0,
        "prom_n": 0,
        "pas_n": 0,
        "det_n": 0,
    }
    if not isinstance(df, pd.DataFrame) or df.empty:
        return vacio
    real = _resolver_columna(df, col_esperada)
    if not real:
        return vacio
    s = pd.to_numeric(df[real], errors="coerce").dropna()
    s = s.where(s.between(0, 10)).dropna()
    n = int(len(s))
    if n == 0:
        return vacio
    prom = int((s >= 9).sum())
    pas = int(s.isin([7, 8]).sum())
    det = int((s <= 6).sum())
    prom_pct = prom / n * 100
    pas_pct = pas / n * 100
    det_pct = det / n * 100
    return {
        "n": n,
        "nps": round(prom_pct - det_pct, 1),
        "prom_pct": round(prom_pct, 1),
        "pas_pct": round(pas_pct, 1),
        "det_pct": round(det_pct, 1),
        "prom_n": prom,
        "pas_n": pas,
        "det_n": det,
    }


def _serie_nueva_1_5(df, col_esperada):
    if not isinstance(df, pd.DataFrame) or df.empty:
        return None
    real = _resolver_columna(df, col_esperada)
    if not real:
        return None
    if _norm(col_esperada) == _norm(COL_CONFIANZA_NUEVA):
        s = _mapear_imagen_1_5(df[real])
    else:
        s = pd.to_numeric(df[real], errors="coerce")
        s = s.where(s.between(1, 5)).dropna()
    return s if not s.empty else None


# ============================================================
# 6. GRÁFICAS
# ============================================================


def _bar_html(df_cat, col_lbl):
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
            f'<span class="bar-label">{row[col_lbl]}</span>'
            '<span class="bar-track">'
            f'<span class="bar-fill" style="width:{ancho}%;"></span>'
            "</span>"
            f'<span class="bar-value">{n:,} ({pct:.1f}%)</span>'
            "</div>"
        )
    return html


def _fig_nps(nps_info):
    labels = ["Detractores (0–6)", "Pasivos (7–8)", "Promotores (9–10)"]
    vals = [
        float(nps_info["det_pct"]),
        float(nps_info["pas_pct"]),
        float(nps_info["prom_pct"]),
    ]
    ns = [int(nps_info["det_n"]), int(nps_info["pas_n"]), int(nps_info["prom_n"])]
    colors = ["#dc2626", "#64748b", "#056734"]
    fig = go.Figure(
        go.Bar(
            y=labels[::-1],
            x=vals[::-1],
            orientation="h",
            marker={"color": colors[::-1], "line": {"color": "#fff", "width": 1.5}},
            text=[f"{n:,} ({v:.1f}%)" for n, v in zip(ns[::-1], vals[::-1])],
            textposition="outside",
            cliponaxis=False,
        )
    )
    max_v = max(vals) if vals else 100.0
    fig.update_layout(
        height=220,
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        margin={"l": 12, "r": 45, "t": 20, "b": 15},
        xaxis={"visible": False, "range": [0, max(max_v * 1.35, 20)]},
        yaxis={"tickfont": {"size": 10, "color": "#475569"}},
        font={"family": "Montserrat"},
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    fig.update_yaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    return fig


def _fig_barras_cat(df_cat, col_lbl, color="#0f2c4c"):
    ordenado = df_cat.iloc[::-1]
    fig = go.Figure(
        go.Bar(
            y=ordenado[col_lbl],
            x=ordenado["pct"],
            orientation="h",
            marker={"color": color, "line": {"color": "#fff", "width": 1.5}},
            text=[f"{n:,} ({p:.1f}%)" for n, p in zip(ordenado["n"], ordenado["pct"])],
            textposition="outside",
            cliponaxis=False,
        )
    )
    max_pct = float(ordenado["pct"].max()) if not ordenado.empty else 100.0
    fig.update_layout(
        height=260,
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        margin={"l": 12, "r": 90, "t": 20, "b": 15},
        xaxis={"visible": False, "range": [0, max(max_pct * 1.35, 15)]},
        yaxis={"tickfont": {"size": 10, "color": "#475569"}},
        font={"family": "Montserrat"},
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    fig.update_yaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    return fig


def _fig_escala_1_5(serie):
    orden = [
        ("5 - Muy positiva", 5),
        ("4 - Positiva", 4),
        ("3 - Neutral", 3),
        ("2 - Negativa", 2),
        ("1 - Muy negativa", 1),
    ]
    labels = [l for l, _ in orden]
    counts = [int((serie == v).sum()) for _, v in orden]
    total = max(sum(counts), 1)
    pcts = [round(c / total * 100, 1) for c in counts]
    colors = ["#056734", "#65a30d", "#eab308", "#f97316", "#dc2626"]
    fig = go.Figure(
        go.Bar(
            y=labels[::-1],
            x=counts[::-1],
            orientation="h",
            marker={"color": colors[::-1], "line": {"color": "#fff", "width": 1.5}},
            text=[f"{c:,} ({p}%)" for c, p in zip(counts[::-1], pcts[::-1])],
            textposition="outside",
            cliponaxis=False,
        )
    )
    fig.update_layout(
        height=240,
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        margin={"l": 12, "r": 95, "t": 20, "b": 15},
        xaxis={"visible": False, "range": [0, max(counts + [1]) * 1.35]},
        yaxis={"tickfont": {"size": 10, "color": "#475569"}},
        font={"family": "Montserrat"},
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    fig.update_yaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    return fig


# ============================================================
# 7. JUSTIFICACIÓN METODOLÓGICA (REICHHELD · COCOON BRANDING)
# ============================================================


def _justificacion():
    st.markdown(
        """
        <div class="justif-box">
        <strong>Justificación metodológica · Reputación y Conversión (Reichheld, 2003 · Cocoon Branding)</strong>
        <ul>
            <li><strong>NPS como indicador de lealtad:</strong> Reichheld (2003) define el
            Net Promoter Score como %Promotores (9–10) − %Detractores (0–6). Mide
            disposición a recomendar, es decir, lealtad/recomendación, no atributos de
            calidad percibida. Por eso el NPS va en este pilar y no en Atributos.</li>
            <li><strong>Embudo de conversión:</strong> Confianza → Probabilidad de estudio/
            inscripción → Recomendación → Barrera de no matrícula. Esta secuencia sigue la
            lógica de Cocoon Branding: el núcleo de marca (confianza) se traduce en
            intención (probabilidad) y en lealtad (NPS), y se identifica la fricción que
            impide la conversión (barrera).</li>
            <li><strong>Unificación de ítems:</strong> en la Encuesta Antigua la confianza,
            la probabilidad de estudio y la recomendación se medían con ítems separados de
            opción única; en la Nueva se consolidan en escalas 0–10 (NPS) y 1–5
            (confianza/probabilidad), lo que reduce fatiga del encuestado y mejora la
            comparabilidad sin perder el constructo de lealtad.</li>
            <li><strong>Redundancia estadística:</strong> los ítems de recomendación y
            probabilidad de estudio correlacionaban alto con confianza en la Antigua, por
            eso se unificaron en el bloque NPS + Probabilidad; se conserva el constructo
            de lealtad y se elimina la duplicación.</li>
            <li><strong>Universo de referencia:</strong> la comparación se hace sobre
            conocedores no estudiantes (segmento donde la confianza y la recomendación son
            evaluables). La base cero no se grafica: si el filtro de ciudad deja la base en
            cero, la tarjeta no se renderiza.</li>
        </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 8. RENDER PRINCIPAL
# ============================================================


def main():
    st.markdown(
        '<div class="titulo-pagina">Reputación y Conversión · CUN</div>'
        '<div class="subtitulo-pagina">Reichheld (2003) · NPS y Lealtad · '
        "¿Qué nivel de confianza genera la CUN? · "
        "Impacto: optimización del embudo de ventas · Segmento: Conocedores</div>",
        unsafe_allow_html=True,
    )

    _justificacion()

    ciudad_sel, hojas = _obtener_datos_sidebar()
    limpias = {k: v for k, v in hojas.items() if "cuarentena" not in _norm(k)}
    df_vieja = limpias.get("v_conoce_no_est")
    df_nueva = limpias.get("n_conoce_no_est")

    if df_vieja is None and df_nueva is None:
        return

    # ---------------- NPS (SOLO NUEVA) ----------------
    nps_info = _nps(df_nueva, COL_NPS_NUEVA)
    if nps_info["n"] > 0:
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">NPS</div>'
                f'<div class="kpi-value">{nps_info["nps"]}</div>'
                f'<div class="kpi-desc">n = {nps_info["n"]:,} · {ciudad_sel}</div></div>',
                unsafe_allow_html=True,
            )
        with k2:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">Promotores (9–10)</div>'
                f'<div class="kpi-value">{nps_info["prom_pct"]:.1f}%</div>'
                f'<div class="kpi-desc">n = {nps_info["prom_n"]:,}</div></div>',
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">Pasivos (7–8)</div>'
                f'<div class="kpi-value">{nps_info["pas_pct"]:.1f}%</div>'
                f'<div class="kpi-desc">n = {nps_info["pas_n"]:,}</div></div>',
                unsafe_allow_html=True,
            )
        with k4:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">Detractores (0–6)</div>'
                f'<div class="kpi-value">{nps_info["det_pct"]:.1f}%</div>'
                f'<div class="kpi-desc">n = {nps_info["det_n"]:,}</div></div>',
                unsafe_allow_html=True,
            )

        st.markdown(
            '<div class="pbi-card"><div class="pbi-head pbi-head-verde">'
            f'DISTRIBUCIÓN NPS · {ciudad_sel.upper()}</div><div class="pbi-body">',
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            _fig_nps(nps_info),
            use_container_width=True,
            key="nps_reputacion",
            config={"displayModeBar": False, "responsive": True},
        )
        st.markdown("</div></div>", unsafe_allow_html=True)

    # ---------------- CONFIANZA (ANTIGUA vs NUEVA) ----------------
    conf_v = _freq(df_vieja, COL_CONFIANZA_VIEJA, "categoria")
    serie_conf_n = _serie_nueva_1_5(df_nueva, COL_CONFIANZA_NUEVA)

    if not conf_v.empty or serie_conf_n is not None:
        st.markdown(
            '<div class="seccion-titulo">Confianza en la CUN</div>'
            '<div class="seccion-descripcion">Comparativa Antigua vs. Nueva</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            html_v = _bar_html(conf_v, "categoria")
            if html_v:
                st.markdown(
                    '<div class="pbi-card"><div class="pbi-head">ENCUESTA ANTIGUA · CONFIANZA</div>'
                    '<div class="pbi-body">'
                    f'<div class="pbi-meta">n = {int(conf_v["n"].sum()):,}</div>'
                    f"{html_v}</div></div>",
                    unsafe_allow_html=True,
                )
        with c2:
            if serie_conf_n is not None:
                st.markdown(
                    '<div class="pbi-card"><div class="pbi-head pbi-head-verde">ENCUESTA NUEVA · IMAGEN GENERAL / CONFIANZA (1–5)</div>'
                    '<div class="pbi-body">'
                    f'<div class="pbi-meta">n = {len(serie_conf_n):,} · media = {serie_conf_n.mean():.2f}/5</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    _fig_escala_1_5(serie_conf_n),
                    use_container_width=True,
                    key="conf_nueva",
                    config={"displayModeBar": False, "responsive": True},
                )
                st.markdown("</div></div>", unsafe_allow_html=True)

    # ---------------- PROBABILIDAD DE ESTUDIO / INSCRIPCIÓN ----------------
    prob_v = _freq(df_vieja, COL_PROB_ESTUDIO_VIEJA, "categoria")
    prob_n = _freq(df_nueva, COL_PROB_INSCRIPCION_NUEVA, "categoria")

    if not prob_v.empty or not prob_n.empty:
        st.markdown(
            '<div class="seccion-titulo">Probabilidad de estudio / inscripción</div>'
            '<div class="seccion-descripcion">Comparativa Antigua vs. Nueva</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            html_v = _bar_html(prob_v, "categoria")
            if html_v:
                st.markdown(
                    '<div class="pbi-card"><div class="pbi-head">ENCUESTA ANTIGUA · PROBABILIDAD DE ESTUDIO</div>'
                    '<div class="pbi-body">'
                    f'<div class="pbi-meta">n = {int(prob_v["n"].sum()):,}</div>'
                    f"{html_v}</div></div>",
                    unsafe_allow_html=True,
                )
        with c2:
            html_n = _bar_html(prob_n, "categoria")
            if html_n:
                st.markdown(
                    '<div class="pbi-card"><div class="pbi-head pbi-head-verde">ENCUESTA NUEVA · PROBABILIDAD DE INSCRIPCIÓN</div>'
                    '<div class="pbi-body">'
                    f'<div class="pbi-meta">n = {int(prob_n["n"].sum()):,}</div>'
                    f"{html_n}</div></div>",
                    unsafe_allow_html=True,
                )

    # ---------------- BARRERA DE NO MATRÍCULA ----------------
    barrera_n = _freq(df_nueva, COL_BARRERA_NUEVA, "motivo")
    barrera_v = _freq(df_vieja, COL_BARRERA_VIEJA, "motivo")

    if not barrera_n.empty or not barrera_v.empty:
        st.markdown(
            '<div class="seccion-titulo">Barrera de no matrícula</div>'
            '<div class="seccion-descripcion">Fricción principal para el ajuste de campaña</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            if not barrera_v.empty:
                st.markdown(
                    '<div class="pbi-card"><div class="pbi-head">ENCUESTA ANTIGUA · BARRERA</div>'
                    '<div class="pbi-body">'
                    f'<div class="pbi-meta">n = {int(barrera_v["n"].sum()):,}</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    _fig_barras_cat(barrera_v, "motivo", color="#64748b"),
                    use_container_width=True,
                    key="barrera_vieja",
                    config={"displayModeBar": False, "responsive": True},
                )
                st.markdown("</div></div>", unsafe_allow_html=True)
        with c2:
            if not barrera_n.empty:
                st.markdown(
                    '<div class="pbi-card"><div class="pbi-head pbi-head-verde">ENCUESTA NUEVA · BARRERA</div>'
                    '<div class="pbi-body">'
                    f'<div class="pbi-meta">n = {int(barrera_n["n"].sum()):,}</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    _fig_barras_cat(barrera_n, "motivo", color="#0f2c4c"),
                    use_container_width=True,
                    key="barrera_nueva",
                    config={"displayModeBar": False, "responsive": True},
                )
                st.markdown("</div></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
