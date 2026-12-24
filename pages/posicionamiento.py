# pages/posicionamiento.py
from pathlib import Path
import re
import sys
import unicodedata

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from components.sidebar import render_sidebar  # pyrefly: ignore[missing-import]

try:
    st.set_page_config(
        page_title="Posicionamiento y Diferenciación · CUN",
        page_icon="🎯",
        layout="wide",
    )
except st.errors.StreamlitAPIException:
    pass

# ============================================================
# 2. MAPEO DE PODs POR PALABRA CLAVE
# ============================================================

POD_PALABRAS = {
    "Empleabilidad": ["enfoque_en_emp"],
    "Tecnología e innovación": ["tecnolog"],
    "Modelo educativo": ["modelo_educativo"],
    "Horarios flexibles": ["horarios_flex"],
    "Precios accesibles": ["precios_acces"],
}

COL_ASOC_NOMBRE_NUEVA = (
    "Únicamente_por_el_nombre_con_qué_tipo_de_institución_la_asocia_principalmente"
)

PREGUNTAS_VIEJA = {
    "Diferenciación (elección única)": "que_cree_que_diferencia_a_la_cun_de_otras_universidades",
    "Asociación principal": "con_cual_de_estas_ideas_asocia_mas_a_la_cun",
}

COLORES_PODS = ["#056734", "#16834b", "#0f2c4c", "#17456c", "#64748b"]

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
.pbi-card { background: #fff; border: 1px solid #dbe3ec; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 15px rgba(15,44,76,0.07); margin-bottom: 1rem; }
.pbi-head { background: linear-gradient(110deg, #0f2c4c, #17456c); color: #fff; font-weight: 800; font-size: 0.84rem; padding: 0.85rem 1rem; text-align: center; }
.pbi-head-verde { background: linear-gradient(110deg, #056734, #16834b); }
.pbi-body { padding: 0.85rem 0.75rem 0.5rem; }
.pbi-meta { font-size: 0.73rem; color: #64748b; margin: 0.3rem 0 0.5rem; font-weight: 600; }
.kpi-card { background: #fff; border: 1px solid #dbe3ec; border-radius: 14px; padding: 1rem 1.1rem; box-shadow: 0 3px 12px rgba(15,44,76,0.06); }
.kpi-label { color: #64748b; font-size: 0.7rem; font-weight: 800; text-transform: uppercase; }
.kpi-value { color: #0f2c4c; font-size: 1.65rem; font-weight: 900; margin-top: 0.2rem; }
.kpi-desc { color: #94a3b8; font-size: 0.68rem; margin-top: 0.1rem; }
.seccion-titulo { color: #0f2c4c; font-weight: 900; font-size: 1.12rem; margin: 1.3rem 0 0.25rem; }
.seccion-descripcion { color: #64748b; font-size: 0.76rem; margin-bottom: 0.8rem; }
.bar-row { display: flex; align-items: center; gap: 0.6rem; font-size: 0.78rem; margin-bottom: 0.5rem; }
.bar-label { flex: 0 0 32%; color: #334155; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.bar-track { flex: 1; background: #e2e8f0; border-radius: 6px; height: 16px; overflow: hidden; }
.bar-fill { display: block; height: 100%; background: linear-gradient(90deg, #94bd0d, #056734); border-radius: 6px; }
.bar-value { flex: 0 0 90px; text-align: right; color: #0f2c4c; font-weight: 800; }
.justif-box { background: #f8fafc; border-left: 4px solid #056734; border-radius: 8px; padding: 0.9rem 1.1rem; font-size: 0.8rem; color: #334155; line-height: 1.6; margin-bottom: 1rem; }
.justif-box strong { color: #0f2c4c; }
.justif-box ul { margin: 0.4rem 0 0 1.1rem; padding: 0; }
.justif-box li { margin-bottom: 0.3rem; }
div[data-testid="stPlotlyChart"] { border-radius: 10px; overflow: hidden; }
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


def _resolver_pods(df):
    """Busca las 5 columnas POD por palabra clave sobre el nombre normalizado."""
    if not isinstance(df, pd.DataFrame) or df.empty:
        return {}
    cols_norm = {c: _norm(c).replace(" ", "_") for c in df.columns}
    encontrados = {}
    for etiqueta, palabras in POD_PALABRAS.items():
        for c, cn in cols_norm.items():
            if "diferente" in cn and any(p in cn for p in palabras):
                encontrados[etiqueta] = c
                break
    return encontrados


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


def _a_escala_1_5(serie):
    """Extrae 1–5 aunque venga como 'Valor:5', '5', '5.0', etc."""
    num = pd.to_numeric(serie, errors="coerce")
    if num.notna().any():
        return num.where(num.between(1, 5))
    extraido = serie.astype(str).str.extract(r"(\d)")[0]
    num2 = pd.to_numeric(extraido, errors="coerce")
    return num2.where(num2.between(1, 5))


# ============================================================
# 5. CÁLCULOS
# ============================================================


def _pods_df(df, mapa_pods):
    if not isinstance(df, pd.DataFrame) or df.empty or not mapa_pods:
        return pd.DataFrame(columns=["pod", "n", "media", "score", "top2"])
    filas = []
    for pod, real in mapa_pods.items():
        s = _a_escala_1_5(df[real]).dropna()
        if s.empty:
            continue
        filas.append(
            {
                "pod": pod,
                "n": int(len(s)),
                "media": round(float(s.mean()), 2),
                "score": round(float(((s - 1) / 4 * 100).mean()), 1),
                "top2": round(float((s >= 4).mean() * 100), 1),
            }
        )
    if not filas:
        return pd.DataFrame(columns=["pod", "n", "media", "score", "top2"])
    return (
        pd.DataFrame(filas).sort_values("score", ascending=False).reset_index(drop=True)
    )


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


# ============================================================
# 6. GRÁFICAS
# ============================================================


def _fig_pods(df_pods):
    ordenado = df_pods.iloc[::-1]
    fig = go.Figure(
        go.Bar(
            y=ordenado["pod"],
            x=ordenado["score"],
            orientation="h",
            marker={
                "color": COLORES_PODS[: len(ordenado)][::-1],
                "line": {"color": "#fff", "width": 1.5},
            },
            text=[
                f"{s:.1f}/100 ({m:.2f}/5 · Top2 {t:.1f}%)"
                for s, m, t in zip(
                    ordenado["score"], ordenado["media"], ordenado["top2"]
                )
            ],
            textposition="outside",
            cliponaxis=False,
        )
    )
    fig.update_layout(
        height=300,
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        margin={"l": 12, "r": 165, "t": 20, "b": 20},
        xaxis={"range": [0, 100], "visible": False, "fixedrange": True},
        yaxis={"tickfont": {"size": 11, "color": "#1e293b"}, "fixedrange": True},
        font={"family": "Montserrat"},
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    fig.update_yaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    return fig


def _fig_barras_pct(df_cat, col_lbl, color="#0f2c4c"):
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
        height=300,
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        margin={"l": 12, "r": 100, "t": 20, "b": 20},
        xaxis={
            "range": [0, max(max_pct * 1.35, 15)],
            "visible": False,
            "fixedrange": True,
        },
        yaxis={"tickfont": {"size": 10, "color": "#1e293b"}, "fixedrange": True},
        font={"family": "Montserrat"},
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    fig.update_yaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    return fig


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


# ============================================================
# 7. JUSTIFICACIÓN
# ============================================================


def _justificacion():
    st.markdown(
        """
        <div class="justif-box">
        <strong>Justificación metodológica · Posicionamiento y Diferenciación (Kotler &amp; Keller, 2012 · Cocoon Branding)</strong>
        <ul>
            <li><strong>Constructo de posicionamiento:</strong> Kotler &amp; Keller (2012)
            definen el posicionamiento como el acto de diseñar la oferta y la imagen de la
            empresa para ocupar un lugar distintivo en la mente del consumidor. Los PODs
            operacionalizan las ventajas competitivas que la CUN asocia en la mente del mercado.</li>
            <li><strong>Secuencia Cocoon Branding:</strong> primero se identifica el núcleo
            de marca (PODs 1–5) y luego el encuadre por nombre (asociación por nombre). La
            fricción de conversión (barrera) se reporta en Reputación y Conversión.</li>
            <li><strong>Unificación de ítems:</strong> en la Encuesta Antigua la
            diferenciación y la asociación se medían con ítems separados de opción única;
            en la Nueva se consolidan en PODs (1–5) y asociación por nombre.</li>
            <li><strong>Redundancia estadística:</strong> los ítems de diferenciación y
            asociación correlacionaban alto en la Antigua; se unificaron en el bloque
            PODs + Asociación conservando la validez y eliminando la duplicación.</li>
            <li><strong>Universo de referencia:</strong> la comparación histórica se hace
            sobre conocedores no estudiantes; la Nueva consolida conocedores y no
            conocedores. La base cero no se grafica.</li>
        </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 8. MAIN
# ============================================================


def main():
    st.markdown(
        '<div class="titulo-pagina">Posicionamiento y Diferenciación · CUN</div>'
        '<div class="subtitulo-pagina">Kotler &amp; Keller (2012) · '
        "¿Con qué ventajas competitivas se asocia a la CUN? · "
        "Impacto: ajuste del concepto creativo de campaña · Segmento: Todos</div>",
        unsafe_allow_html=True,
    )

    _justificacion()

    ciudad_sel, hojas = _obtener_datos_sidebar()
    limpias = {k: v for k, v in hojas.items() if "cuarentena" not in _norm(k)}
    df_nueva = limpias.get("n_conoce_no_est")
    df_vieja = limpias.get("v_conoce_no_est")

    if df_nueva is None and df_vieja is None:
        return

    mapa_pods = _resolver_pods(df_nueva)
    df_pods = _pods_df(df_nueva, mapa_pods)
    df_asoc = _freq(df_nueva, COL_ASOC_NOMBRE_NUEVA, "asociacion")

    # KPIs
    if not df_pods.empty or not df_asoc.empty:
        k1, k2 = st.columns(2)
        if not df_pods.empty:
            lider = df_pods.iloc[0]
            with k1:
                st.markdown(
                    f'<div class="kpi-card"><div class="kpi-label">POD líder</div>'
                    f'<div class="kpi-value">{lider["pod"]}</div>'
                    f'<div class="kpi-desc">{lider["media"]}/5 · {lider["score"]}/100 · {ciudad_sel}</div></div>',
                    unsafe_allow_html=True,
                )
        if not df_asoc.empty:
            top = df_asoc.iloc[0]
            with k2:
                st.markdown(
                    f'<div class="kpi-card"><div class="kpi-label">Asociación por nombre líder</div>'
                    f'<div class="kpi-value">{top["pct"]:.1f}%</div>'
                    f'<div class="kpi-desc">{top["asociacion"]} · {ciudad_sel}</div></div>',
                    unsafe_allow_html=True,
                )

    # PODs
    if not df_pods.empty:
        st.markdown(
            '<div class="seccion-titulo">Ventajas Competitivas / PODs (Encuesta Nueva · 1–5 → 0–100)</div>'
            '<div class="seccion-descripcion">Media, score normalizado y % Top-2 (4–5)</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="pbi-card"><div class="pbi-head pbi-head-verde">'
            f'BATERÍA POD · {ciudad_sel.upper()}</div><div class="pbi-body">',
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            _fig_pods(df_pods),
            use_container_width=True,
            key="pods_pos",
            config={"displayModeBar": False, "responsive": True},
        )
        st.markdown("</div></div>", unsafe_allow_html=True)

    # Asociación por nombre
    if not df_asoc.empty:
        st.markdown(
            '<div class="seccion-titulo">Asociación por nombre · Encuesta Nueva</div>'
            '<div class="seccion-descripcion">Encuadre en conocedores</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="pbi-card"><div class="pbi-head">ASOCIACIÓN POR NOMBRE · ENCUESTA NUEVA</div>'
            '<div class="pbi-body">',
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            _fig_barras_pct(df_asoc, "asociacion", color="#0f2c4c"),
            use_container_width=True,
            key="asoc_pos",
            config={"displayModeBar": False, "responsive": True},
        )
        st.markdown("</div></div>", unsafe_allow_html=True)

    # Contexto histórico Antigua
    if isinstance(df_vieja, pd.DataFrame) and not df_vieja.empty:
        st.markdown(
            '<div class="seccion-titulo">Contexto histórico · Encuesta Antigua</div>'
            '<div class="seccion-descripcion">Diferenciación y asociación en conocedores no estudiantes</div>',
            unsafe_allow_html=True,
        )
        cols_v = st.columns(2, gap="medium")
        for col_ui, (titulo, col_v) in zip(cols_v, PREGUNTAS_VIEJA.items()):
            df_v = _freq(df_vieja, col_v, "categoria")
            html_v = _bar_html(df_v, "categoria")
            if html_v:
                with col_ui:
                    st.markdown(
                        f'<div class="pbi-card"><div class="pbi-head">{titulo.upper()}</div>'
                        '<div class="pbi-body">'
                        f'<div class="pbi-meta">n = {int(df_v["n"].sum()):,}</div>'
                        f"{html_v}</div></div>",
                        unsafe_allow_html=True,
                    )


if __name__ == "__main__":
    main()
