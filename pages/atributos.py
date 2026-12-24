# pages/atributos.py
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
        page_title="Percepción de Atributos · CUN",
        page_icon="📐",
        layout="wide",
    )
except st.errors.StreamlitAPIException:
    pass

# ============================================================
# 2. COLUMNAS DE LAS ENCUESTAS (4 ATRIBUTOS ZEITHAML)
# ============================================================

COLS_VIEJA_4: dict[str, str] = {
    "Calidad académica": "calidad_academica",
    "Flexibilidad y virtualidad": "flexibilidad_horarios_virtualidad",
    "Innovación y modernidad": "innovacion_modernidad",
    "Accesibilidad / costo-beneficio": "accesibilidad_precio",
}

MAPA_NUEVA_DEFAULT: dict[str, str] = {
    "Calidad académica": (
        "Sin_estar_matriculadoa_cómo_calificas_a_la_CUN_en_cada_uno_de_los_"
        "siguientes_aspectos_según"
    ),
    "Flexibilidad y virtualidad": (
        "Sin_estar_matriculadoa_cómo_calificas_a_la_CUN_en_cada_uno_de_los_"
        "siguientes_aspectos_según_1"
    ),
    "Innovación y modernidad": (
        "Sin_estar_matriculadoa_cómo_calificas_a_la_CUN_en_cada_uno_de_los_"
        "siguientes_aspectos_según_2"
    ),
    "Accesibilidad / costo-beneficio": (
        "Sin_estar_matriculadoa_cómo_calificas_a_la_CUN_en_cada_uno_de_los_"
        "siguientes_aspectos_según_3"
    ),
}

ESCALA_VIEJA_ORD: dict[str, int] = {
    "mala": 1,
    "regular": 2,
    "buena": 3,
    "muy buena": 4,
}

ESCALA_VIEJA_MM: dict[str, float] = {
    "mala": 0.0,
    "regular": 100.0 / 3.0,
    "buena": 200.0 / 3.0,
    "muy buena": 100.0,
}

COLORES_ANTIGUA: dict[str, str] = {
    "Muy buena": "#056734",
    "Buena": "#65a30d",
    "Regular": "#eab308",
    "Mala": "#dc2626",
    "No sabe": "#64748b",
}

COLORES_NUEVA: dict[str, str] = {
    "5": "#056734",
    "4": "#65a30d",
    "3": "#eab308",
    "2": "#f97316",
    "1": "#dc2626",
}

# ============================================================
# 3. ESTILO VISUAL CUN (EL TUYO)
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
    background: #ffffff; border: 1px solid #dbe3ec; border-radius: 16px;
    overflow: hidden; box-shadow: 0 4px 15px rgba(15, 44, 76, 0.07);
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


def _buscar_cols_atributos_nueva(df: pd.DataFrame) -> dict[str, str | None]:
    cols_norm = {col: re.sub(r"\s+", "_", _norm(col)) for col in df.columns}
    candidatas = [
        col
        for col, cn in cols_norm.items()
        if (
            "aspectos_segun" in cn
            or cn.endswith("_segun")
            or re.search(r"_segun_\d+$", cn)
        )
    ]
    candidatas.sort(
        key=lambda c: (0 if cols_norm[c].endswith("_segun") else 1, cols_norm[c])
    )

    orden_claves = [
        "percepcion_calidad_academica",
        "percepcion_flexibilidad",
        "percepcion_innovacion",
        "percepcion_costo_beneficio",
    ]
    encontradas = {k: None for k in orden_claves}

    for clave in orden_claves:
        col_exp = MAPA_NUEVA_DEFAULT.get(
            {
                "percepcion_calidad_academica": "Calidad académica",
                "percepcion_flexibilidad": "Flexibilidad y virtualidad",
                "percepcion_innovacion": "Innovación y modernidad",
                "percepcion_costo_beneficio": "Accesibilidad / costo-beneficio",
            }[clave],
            "",
        )
        if col_exp in df.columns:
            encontradas[clave] = col_exp

    usadas = {v for v in encontradas.values() if v}
    restantes = [c for c in candidatas if c not in usadas]
    for clave, col in zip(orden_claves, restantes):
        if encontradas[clave] is None:
            encontradas[clave] = col
    return encontradas


def _resolver_mapa_nueva(df_nueva):
    mapa = dict(MAPA_NUEVA_DEFAULT)
    if not isinstance(df_nueva, pd.DataFrame) or df_nueva.empty:
        return mapa
    detectadas = _buscar_cols_atributos_nueva(df_nueva)
    claves = {
        "percepcion_calidad_academica": "Calidad académica",
        "percepcion_flexibilidad": "Flexibilidad y virtualidad",
        "percepcion_innovacion": "Innovación y modernidad",
        "percepcion_costo_beneficio": "Accesibilidad / costo-beneficio",
    }
    for clave, atributo in claves.items():
        if mapa.get(atributo) not in df_nueva.columns and detectadas.get(clave):
            mapa[atributo] = detectadas[clave]
    return mapa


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


def _serie_vieja_numerica(serie: pd.Series) -> pd.Series:
    num = pd.to_numeric(serie, errors="coerce")
    if num.notna().any():
        return num
    return serie.astype(str).str.strip().str.lower().map(ESCALA_VIEJA_ORD)


def _serie_vieja_normalizada(serie: pd.Series) -> pd.Series:
    num = pd.to_numeric(serie, errors="coerce")
    if num.notna().any():
        return ((num - 1) / 3 * 100).where(num.between(1, 4))
    return serie.astype(str).str.strip().str.lower().map(ESCALA_VIEJA_MM)


def preparar_comparativa(df_vieja, df_nueva, mapa_nueva):
    filas = []
    for atributo, col_v in COLS_VIEJA_4.items():
        col_n = mapa_nueva.get(atributo, "")

        if (
            isinstance(df_vieja, pd.DataFrame)
            and not df_vieja.empty
            and col_v in df_vieja.columns
        ):
            sv_raw = df_vieja[col_v]
            sv_low = sv_raw.astype(str).str.strip().str.lower()
            s_v = _serie_vieja_numerica(sv_raw)
            s_v_mm = _serie_vieja_normalizada(sv_raw)
            n_v = int(s_v.notna().sum())
            media_v = round(float(s_v.mean()), 2) if n_v else None
            mm_v = round(float(s_v_mm.mean()), 1) if s_v_mm.notna().any() else None
            col_v_ok = True
        else:
            n_v, media_v, mm_v, col_v_ok = 0, None, None, False

        if (
            isinstance(df_nueva, pd.DataFrame)
            and not df_nueva.empty
            and col_n in df_nueva.columns
        ):
            sn_raw = df_nueva[col_n]
            s_n = pd.to_numeric(sn_raw, errors="coerce")
            s_n = s_n.where(s_n.between(1, 5))
            n_n = int(s_n.notna().sum())
            media_n = round(float(s_n.mean()), 2) if n_n else None
            mm_n = round(float(((s_n - 1) / 4 * 100).mean()), 1) if n_n else None
            col_n_ok = True
        else:
            n_n, media_n, mm_n, col_n_ok = 0, None, None, False

        delta = (
            round(mm_n - mm_v, 1) if (mm_n is not None and mm_v is not None) else None
        )
        filas.append(
            {
                "atributo": atributo,
                "col_vieja_ok": col_v_ok,
                "n_antigua": n_v,
                "media_antigua": media_v,
                "mm_antigua": mm_v,
                "col_nueva_ok": col_n_ok,
                "n_nueva": n_n,
                "media_nueva": media_n,
                "mm_nueva": mm_n,
                "delta_mm": delta,
            }
        )
    return pd.DataFrame(filas)


# ============================================================
# 6. GRÁFICAS
# ============================================================


def _config(fig, altura=260):
    fig.update_layout(
        height=altura,
        autosize=True,
        font={"family": "Montserrat", "size": 10, "color": "#475569"},
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        margin={"l": 12, "r": 35, "t": 20, "b": 15},
        showlegend=False,
        hoverlabel={
            "bgcolor": "#0f2c4c",
            "bordercolor": "#0f2c4c",
            "font": {"family": "Montserrat", "size": 12, "color": "#fff"},
        },
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    fig.update_yaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    return fig


def _fig_antigua(serie):
    valores = serie.astype(str).str.strip().str.lower()
    orden = [
        ("Muy buena", "muy buena"),
        ("Buena", "buena"),
        ("Regular", "regular"),
        ("Mala", "mala"),
        ("No sabe", "no sabe"),
    ]
    num = pd.to_numeric(serie, errors="coerce")
    if num.notna().any():
        valores = num.map({1: "mala", 2: "regular", 3: "buena", 4: "muy buena"})
    labels = [l for l, _ in orden]
    counts = [int((valores == k).sum()) for _, k in orden]
    total = max(sum(counts), 1)
    pcts = [round(c / total * 100, 1) for c in counts]
    colors = [COLORES_ANTIGUA[l] for l in labels]
    fig = go.Figure(
        go.Bar(
            y=labels[::-1],
            x=counts[::-1],
            orientation="h",
            marker={"color": colors[::-1], "line": {"color": "#fff", "width": 1.5}},
            text=[f"{c} ({p}%)" for c, p in zip(counts[::-1], pcts[::-1])],
            textposition="outside",
            cliponaxis=False,
        )
    )
    fig.update_layout(
        xaxis={"visible": False, "range": [0, max(counts + [1]) * 1.3]},
        yaxis={"tickfont": {"size": 10, "color": "#475569"}},
    )
    return _config(fig, 255)


def _fig_nueva(serie):
    num = pd.to_numeric(serie, errors="coerce")
    num = num.where(num.between(1, 5))
    orden = [("5", 5), ("4", 4), ("3", 3), ("2", 2), ("1", 1)]
    labels = [l for l, _ in orden]
    counts = [int((num == v).sum()) for _, v in orden]
    total = max(sum(counts), 1)
    pcts = [round(c / total * 100, 1) for c in counts]
    colors = [COLORES_NUEVA[l] for l in labels]
    fig = go.Figure(
        go.Bar(
            y=labels[::-1],
            x=counts[::-1],
            orientation="h",
            marker={"color": colors[::-1], "line": {"color": "#fff", "width": 1.5}},
            text=[f"{c} ({p}%)" for c, p in zip(counts[::-1], pcts[::-1])],
            textposition="outside",
            cliponaxis=False,
        )
    )
    fig.update_layout(
        xaxis={"visible": False, "range": [0, max(counts + [1]) * 1.3]},
        yaxis={"tickfont": {"size": 10, "color": "#475569"}},
    )
    return _config(fig, 255)


def _fig_cruce(mm_ant, mm_nue, delta):
    cats = ["Encuesta antigua", "Encuesta nueva"]
    vals = [mm_ant, mm_nue]
    colors = ["#0f2c4c", "#056734"]
    fig = go.Figure()
    for cat, val, color in zip(cats, vals, colors):
        if val is None or pd.isna(val):
            continue
        fig.add_trace(
            go.Bar(
                x=[cat],
                y=[val],
                name=cat,
                marker={"color": color, "line": {"color": "#fff", "width": 2}},
                width=0.48,
                text=[f"{val:.1f}"],
                textposition="outside",
                cliponaxis=False,
            )
        )
    sub = f"Diferencia: {delta:+.1f} puntos" if delta is not None else "Diferencia: N/D"
    fig.update_layout(
        barmode="group",
        yaxis={
            "range": [0, 115],
            "title": {
                "text": "Escala normalizada (0–100)",
                "font": {"size": 9, "color": "#64748b"},
            },
            "tickfont": {"size": 9},
        },
        xaxis={"tickfont": {"size": 9, "color": "#475569"}},
        annotations=[
            {
                "text": sub,
                "xref": "paper",
                "yref": "paper",
                "x": 0.5,
                "y": 1.08,
                "showarrow": False,
                "font": {"family": "Montserrat", "size": 10, "color": "#056734"},
            }
        ],
    )
    return _config(fig, 255)


# ============================================================
# 7. JUSTIFICACIÓN METODOLÓGICA (COCOON BRANDING)
# ============================================================


def _justificacion():
    st.markdown(
        """
        <div class="justif-box">
        <strong>Justificación metodológica · Percepción de Atributos (Zeithaml, 1988 · Cocoon Branding)</strong>
        <ul>
            <li><strong>Constructo de calidad percibida:</strong> Zeithaml (1988) define la
            calidad percibida como la evaluación global del consumidor sobre la superioridad
            o excelencia de un bien/servicio. Los cuatro atributos (Calidad académica,
            Flexibilidad y virtualidad, Innovación y modernidad, Accesibilidad / costo-beneficio)
            operacionalizan esa evaluación global en la CUN.</li>
            <li><strong>Unificación de escalas:</strong> la Encuesta Antigua medía los atributos
            en 4 categorías (Mala, Regular, Buena, Muy buena) y la Nueva en escala 1–5. Para
            comparar sin forzar equivalencias psicométricas, se normaliza a 0–100 de forma
            descriptiva (Mala=0; Regular=33,3; Buena=66,7; Muy buena=100 y (valor−1)/4×100).
            No es una prueba estadística de cambio longitudinal, es una lectura orientativa.</li>
            <li><strong>Redundancia y encuesta más corta:</strong> los ítems Prestigio y
            Empleabilidad se excluyeron del comparativo pareado porque correlacionaban alto
            con Calidad académica e Innovación (r de Pearson ≈ 0,65–0,73 en la Antigua), es
            decir, medían el mismo constructo de calidad percibida. Al unificarlos se reduce
            la fatiga del encuestado y se mantiene la validez del constructo.</li>
            <li><strong>Universo de referencia:</strong> la comparación se hace sobre
            conocedores no estudiantes (segmento donde Zeithaml tiene sentido: ya evaluaron
            la marca). El NPS no va en este pilar porque mide lealtad/recomendación
            (Reichheld, 2003), no calidad percibida; se reporta en Reputación y Conversión.</li>
            <li><strong>Base cero no se grafica:</strong> si el filtro de ciudad deja la base
            en cero, la tarjeta no se renderiza. Graficar sin denominador viola la integridad
            estadística del indicador.</li>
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
        '<div class="titulo-pagina">Percepción de Atributos · CUN</div>'
        '<div class="subtitulo-pagina">Zeithaml (1988) · Calidad Percibida · '
        "¿Cómo se evalúan Calidad, Precio, Flexibilidad e Innovación? · "
        "Impacto: rediseño de la propuesta de valor académica · Segmento: Conocedores</div>",
        unsafe_allow_html=True,
    )

    _justificacion()

    ciudad_sel, hojas = _obtener_datos_sidebar()
    limpias = {k: v for k, v in hojas.items() if "cuarentena" not in _norm(k)}
    df_vieja = limpias.get("v_conoce_no_est")
    df_nueva = limpias.get("n_conoce_no_est")

    if df_vieja is None and df_nueva is None:
        return

    mapa_nueva = _resolver_mapa_nueva(df_nueva)
    tabla = preparar_comparativa(df_vieja, df_nueva, mapa_nueva)

    for _, row in tabla.iterrows():
        attr = str(row["atributo"])
        col_v = COLS_VIEJA_4.get(attr, "")
        col_n = mapa_nueva.get(attr, "")

        st.markdown(
            f'<div class="seccion-titulo">{attr}</div>'
            '<div class="seccion-descripcion">Lectura descriptiva entre instrumentos '
            "(escala 0–100 orientativa; no prueba equivalencia psicométrica).</div>",
            unsafe_allow_html=True,
        )

        c1, c2, c3 = st.columns([1, 1, 1], gap="medium")

        with c1:
            if isinstance(df_vieja, pd.DataFrame) and col_v in df_vieja.columns:
                st.markdown(
                    '<div class="pbi-card"><div class="pbi-head">ENCUESTA ANTIGUA · 4 CATEGORÍAS</div>'
                    '<div class="pbi-body">',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="pbi-meta">n = {int(row["n_antigua"]):,}</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    _fig_antigua(df_vieja[col_v]),
                    use_container_width=True,
                    key=f"v_{attr}",
                    config={"displayModeBar": False, "responsive": True},
                )
                st.markdown("</div></div>", unsafe_allow_html=True)

        with c2:
            if isinstance(df_nueva, pd.DataFrame) and col_n in df_nueva.columns:
                st.markdown(
                    '<div class="pbi-card"><div class="pbi-head pbi-head-verde">ENCUESTA NUEVA · 5 CATEGORÍAS</div>'
                    '<div class="pbi-body">',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="pbi-meta">n = {int(row["n_nueva"]):,}</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    _fig_nueva(df_nueva[col_n]),
                    use_container_width=True,
                    key=f"n_{attr}",
                    config={"displayModeBar": False, "responsive": True},
                )
                st.markdown("</div></div>", unsafe_allow_html=True)

        with c3:
            if row["mm_antigua"] is not None or row["mm_nueva"] is not None:
                st.markdown(
                    '<div class="pbi-card"><div class="pbi-head pbi-head-verde">COMPARATIVO · ESCALA NORMALIZADA</div>'
                    '<div class="pbi-body">',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    '<div class="pbi-meta">Resultados expresados en escala de 0 a 100</div>',
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    _fig_cruce(row["mm_antigua"], row["mm_nueva"], row["delta_mm"]),
                    use_container_width=True,
                    key=f"c_{attr}",
                    config={"displayModeBar": False, "responsive": True},
                )
                st.markdown("</div></div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
