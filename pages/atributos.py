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

NOMBRE_EXCEL = "consolidado_marcas_uno_y_dos_v2.xlsx"

st.set_page_config(
    page_title="Comparativo · Percepción de Marca CUN",
    page_icon="📊",
    layout="wide",
)

# ============================================================
# 2. COLUMNAS DE LAS ENCUESTAS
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

CLAVES_A_ATRIBUTO: dict[str, str] = {
    "percepcion_calidad_academica": "Calidad académica",
    "percepcion_flexibilidad": "Flexibilidad y virtualidad",
    "percepcion_innovacion": "Innovación y modernidad",
    "percepcion_costo_beneficio": "Accesibilidad / costo-beneficio",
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
    "Sin info": "#64748b",
}

# ============================================================
# 3. ESTILO VISUAL
# ============================================================

ESTILO_PBI = """
<style>

@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Montserrat', sans-serif !important;
}

.stApp {
    background-color: #eef2f6;
    color: #1e293b;
}

.block-container {
    padding: 1.5rem 2rem 3rem !important;
    max-width: 100% !important;
}

.titulo-pagina {
    color: #0f2c4c;
    font-size: 1.65rem;
    font-weight: 900;
    margin-bottom: 0.25rem;
}

.subtitulo-pagina {
    color: #64748b;
    font-size: 0.88rem;
    margin-bottom: 1.4rem;
}

.pbi-card {
    background: #ffffff;
    border: 1px solid #dbe3ec;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 4px 15px rgba(15, 44, 76, 0.07);
    margin-bottom: 1rem;
    transition: all 0.25s ease;
}

.pbi-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 25px rgba(15, 44, 76, 0.14);
    border-color: #94a3b8;
}

.pbi-head {
    background: linear-gradient(110deg, #0f2c4c, #17456c);
    color: #ffffff;
    font-weight: 800;
    font-size: 0.84rem;
    padding: 0.85rem 1rem;
    text-align: center;
    letter-spacing: 0.02em;
}

.pbi-head-cruce {
    background: linear-gradient(110deg, #056734, #16834b);
}

.pbi-body {
    padding: 0.85rem 0.75rem 0.5rem;
}

.pbi-meta {
    font-size: 0.73rem;
    color: #64748b;
    margin: 0.3rem 0 0.5rem;
    font-weight: 600;
}

.kpi-card {
    background: #ffffff;
    border: 1px solid #dbe3ec;
    border-radius: 14px;
    padding: 1rem 1.1rem;
    box-shadow: 0 3px 12px rgba(15, 44, 76, 0.06);
    transition: all 0.2s ease;
}

.kpi-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 20px rgba(15, 44, 76, 0.12);
}

.kpi-label {
    color: #64748b;
    font-size: 0.7rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.kpi-value {
    color: #0f2c4c;
    font-size: 1.65rem;
    font-weight: 900;
    margin-top: 0.2rem;
}

.kpi-description {
    color: #94a3b8;
    font-size: 0.68rem;
    margin-top: 0.1rem;
}

.seccion-titulo {
    color: #0f2c4c;
    font-weight: 900;
    font-size: 1.12rem;
    margin: 1.3rem 0 0.25rem;
}

.seccion-descripcion {
    color: #64748b;
    font-size: 0.76rem;
    margin-bottom: 0.8rem;
}

div[data-testid="stPlotlyChart"] {
    border-radius: 10px;
    overflow: hidden;
}

@media (max-width: 700px) {
    .block-container {
        padding: 1rem !important;
    }
}

</style>
"""

st.markdown(ESTILO_PBI, unsafe_allow_html=True)

# ============================================================
# 4. FUNCIONES DE APOYO
# ============================================================


def _normalizar_texto(valor: str) -> str:
    s = (
        unicodedata.normalize("NFKD", str(valor))
        .encode("ascii", "ignore")
        .decode("utf-8")
    )
    return re.sub(r"\s+", " ", s.strip().lower())


def _localizar_excel() -> Path | None:
    candidatas = [
        RAIZ / NOMBRE_EXCEL,
        RAIZ / "data" / NOMBRE_EXCEL,
        RAIZ.parent / NOMBRE_EXCEL,
        RAIZ.parent / "data" / NOMBRE_EXCEL,
    ]
    for ruta in candidatas:
        if ruta.exists():
            return ruta
    return None


@st.cache_data(show_spinner="Cargando hojas del consolidado...")
def cargar_hojas_excel(ruta_str: str) -> dict[str, pd.DataFrame]:
    excel_file = pd.ExcelFile(ruta_str)
    return {hoja: excel_file.parse(hoja) for hoja in excel_file.sheet_names}


def _filtrar_por_ciudad(
    hojas: dict[str, pd.DataFrame],
    ciudad_sel: str,
) -> dict[str, pd.DataFrame]:
    if not ciudad_sel or _normalizar_texto(ciudad_sel) == "todos":
        return hojas

    objetivo = _normalizar_texto(ciudad_sel)
    filtradas: dict[str, pd.DataFrame] = {}

    for nombre, df in hojas.items():
        if not isinstance(df, pd.DataFrame) or df.empty:
            filtradas[nombre] = df
            continue

        col_ciudad = next(
            (
                c
                for c in (
                    "ciudad_norm",
                    "ciudad",
                    "En_qué_ciudad_vive_actualmente",
                )
                if c in df.columns
            ),
            None,
        )

        if col_ciudad is None:
            filtradas[nombre] = df
        else:
            mask = df[col_ciudad].apply(_normalizar_texto) == objetivo
            filtradas[nombre] = df.loc[mask].copy()

    return filtradas


# ============================================================
# 5. DETECCIÓN DE COLUMNAS DE LA ENCUESTA NUEVA
# ============================================================


def _buscar_cols_atributos_nueva(df: pd.DataFrame) -> dict[str, str | None]:
    cols_norm = {col: re.sub(r"\s+", "_", _normalizar_texto(col)) for col in df.columns}
    candidatas_segun = [
        col
        for col, cn in cols_norm.items()
        if (
            "aspectos_segun" in cn
            or cn.endswith("_segun")
            or re.search(r"_segun_\d+$", cn)
        )
    ]
    candidatas_segun.sort(
        key=lambda c: (0 if cols_norm[c].endswith("_segun") else 1, cols_norm[c])
    )

    orden_claves = [
        "percepcion_calidad_academica",
        "percepcion_flexibilidad",
        "percepcion_innovacion",
        "percepcion_costo_beneficio",
    ]
    encontradas: dict[str, str | None] = {k: None for k in orden_claves}

    for clave in orden_claves:
        col_exp = MAPA_NUEVA_DEFAULT.get(CLAVES_A_ATRIBUTO[clave], "")
        if col_exp in df.columns:
            encontradas[clave] = col_exp

    usadas = {v for v in encontradas.values() if v is not None}
    restantes = [c for c in candidatas_segun if c not in usadas]

    for clave, col in zip(orden_claves, restantes):
        if encontradas[clave] is None:
            encontradas[clave] = col

    return encontradas


def resolver_mapa_nueva(df_nueva: pd.DataFrame | None) -> dict[str, str]:
    mapa = dict(MAPA_NUEVA_DEFAULT)
    if not isinstance(df_nueva, pd.DataFrame) or df_nueva.empty:
        return mapa

    detectadas = _buscar_cols_atributos_nueva(df_nueva)
    for clave_interna, atributo in CLAVES_A_ATRIBUTO.items():
        col_actual = mapa.get(atributo, "")
        if col_actual not in df_nueva.columns and detectadas.get(clave_interna):
            mapa[atributo] = detectadas[clave_interna]
    return mapa


# ============================================================
# 6. PREPARACIÓN DE DATOS
# ============================================================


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


def preparar_comparativa_atributos(
    df_vieja: pd.DataFrame | None,
    df_nueva: pd.DataFrame | None,
    mapa_nueva: dict[str, str] | None = None,
) -> pd.DataFrame:
    mapa_n = mapa_nueva or resolver_mapa_nueva(df_nueva)
    filas = []

    for atributo, col_v in COLS_VIEJA_4.items():
        col_n = mapa_n.get(atributo, "")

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
            nr_v_pct = round(float((sv_low == "no sabe").mean() * 100), 1)
            media_v = round(float(s_v.mean()), 2) if n_v else None
            mediana_v = round(float(s_v.median()), 2) if n_v else None
            mm_v = round(float(s_v_mm.mean()), 1) if s_v_mm.notna().any() else None
            col_v_ok = True
        else:
            n_v, nr_v_pct, media_v, mediana_v, mm_v, col_v_ok = (
                0,
                None,
                None,
                None,
                None,
                False,
            )

        if (
            isinstance(df_nueva, pd.DataFrame)
            and not df_nueva.empty
            and col_n in df_nueva.columns
        ):
            sn_raw = df_nueva[col_n]
            s_n = pd.to_numeric(sn_raw, errors="coerce")
            s_n = s_n.where(s_n.between(1, 5))
            n_n = int(s_n.notna().sum())
            nr_n_pct = round(float(s_n.isna().mean() * 100), 1)
            media_n = round(float(s_n.mean()), 2) if n_n else None
            mediana_n = round(float(s_n.median()), 2) if n_n else None
            mm_n = round(float(((s_n - 1) / 4 * 100).mean()), 1) if n_n else None
            col_n_ok = True
        else:
            n_n, nr_n_pct, media_n, mediana_n, mm_n, col_n_ok = (
                0,
                None,
                None,
                None,
                None,
                False,
            )

        delta_mm = (
            round(mm_n - mm_v, 1) if (mm_n is not None and mm_v is not None) else None
        )

        filas.append(
            {
                "atributo": atributo,
                "col_vieja_ok": col_v_ok,
                "n_antigua": n_v,
                "nr_ant_pct": nr_v_pct,
                "media_antigua_1_4": media_v,
                "mediana_antigua": mediana_v,
                "mm_ant_0_100": mm_v,
                "col_nueva_ok": col_n_ok,
                "col_nueva_usada": col_n,
                "n_nueva": n_n,
                "nr_nue_pct": nr_n_pct,
                "media_nueva_1_5": media_n,
                "mediana_nueva": mediana_n,
                "mm_nue_0_100": mm_n,
                "delta_mm_pp": delta_mm,
            }
        )

    return pd.DataFrame(filas)


# ============================================================
# 7. ALFA DE CRONBACH
# ============================================================


def _cronbach_alpha(df_items: pd.DataFrame) -> float | None:
    clean = df_items.dropna()
    k = clean.shape[1]
    if k < 2 or len(clean) < 10:
        return None
    var_items = clean.var(axis=0, ddof=1).sum()
    var_total = clean.sum(axis=1).var(ddof=1)
    if var_total == 0 or np.isnan(var_total):
        return None
    return round(float((k / (k - 1)) * (1 - var_items / var_total)), 3)


# ============================================================
# 8. CONFIGURACIÓN COMÚN DE GRÁFICAS
# ============================================================


def _configurar_grafica(fig: go.Figure, altura: int = 260) -> go.Figure:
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
            "font": {"family": "Montserrat", "size": 12, "color": "#ffffff"},
        },
        transition={"duration": 350, "easing": "cubic-in-out"},
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    fig.update_yaxes(showgrid=False, zeroline=False, showline=False, fixedrange=True)
    return fig


# ============================================================
# 9. GRÁFICA ENCUESTA ANTIGUA
# ============================================================


def _fig_antigua_barras(serie: pd.Series, titulo: str) -> go.Figure:
    valores = serie.astype(str).str.strip().str.lower()
    orden = [
        ("Muy buena", "muy buena"),
        ("Buena", "buena"),
        ("Regular", "regular"),
        ("Mala", "mala"),
        ("No sabe", "no sabe"),
    ]
    numerica = pd.to_numeric(serie, errors="coerce")
    if numerica.notna().any():
        equivalencias = {1: "mala", 2: "regular", 3: "buena", 4: "muy buena"}
        valores = numerica.map(equivalencias)

    labels = [lbl for lbl, _ in orden]
    counts = [int((valores == key).sum()) for _, key in orden]
    total = max(sum(counts), 1)
    pcts = [round(c / total * 100, 1) for c in counts]
    colors = [COLORES_ANTIGUA[lbl] for lbl in labels]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=labels[::-1],
            x=counts[::-1],
            orientation="h",
            marker={"color": colors[::-1], "line": {"color": "#ffffff", "width": 1.5}},
            text=[f"{c} ({p}%)" for c, p in zip(counts[::-1], pcts[::-1])],
            textposition="outside",
            cliponaxis=False,
            customdata=[[c, p] for c, p in zip(counts[::-1], pcts[::-1])],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Respuestas: %{customdata[0]:,}<br>"
                "Participación: %{customdata[1]:.1f}%"
                "<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        title=None,
        xaxis={"visible": False, "range": [0, max(counts + [1]) * 1.3]},
        yaxis={"tickfont": {"size": 10, "color": "#475569"}},
    )
    return _configurar_grafica(fig, 255)


# ============================================================
# 10. GRÁFICA ENCUESTA NUEVA
# ============================================================


def _fig_nueva_barras(serie: pd.Series, titulo: str) -> go.Figure:
    num = pd.to_numeric(serie, errors="coerce")
    num = num.where(num.between(1, 5))
    orden = [("5", 5), ("4", 4), ("3", 3), ("2", 2), ("1", 1)]

    labels = [lbl for lbl, _ in orden]
    counts = [int((num == val).sum()) for _, val in orden]
    nr_cnt = int(num.isna().sum())
    labels.append("Sin info")
    counts.append(nr_cnt)

    total = max(sum(counts), 1)
    pcts = [round(c / total * 100, 1) for c in counts]
    colors = [COLORES_NUEVA[lbl] for lbl in labels]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=labels[::-1],
            x=counts[::-1],
            orientation="h",
            marker={"color": colors[::-1], "line": {"color": "#ffffff", "width": 1.5}},
            text=[f"{c} ({p}%)" for c, p in zip(counts[::-1], pcts[::-1])],
            textposition="outside",
            cliponaxis=False,
            customdata=[[c, p] for c, p in zip(counts[::-1], pcts[::-1])],
            hovertemplate=(
                "<b>Valor %{y}</b><br>"
                "Respuestas: %{customdata[0]:,}<br>"
                "Participación: %{customdata[1]:.1f}%"
                "<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        title=None,
        xaxis={"visible": False, "range": [0, max(counts + [1]) * 1.3]},
        yaxis={"tickfont": {"size": 10, "color": "#475569"}},
    )
    return _configurar_grafica(fig, 255)


# ============================================================
# 11. GRÁFICA COMPARATIVA 0-100
# ============================================================


def _fig_cruce_0_100(
    mm_ant: float | None,
    mm_nue: float | None,
    delta: float | None,
) -> go.Figure:
    categorias = ["Encuesta antigua", "Encuesta nueva"]
    valores = [mm_ant, mm_nue]
    colores = ["#0f2c4c", "#056734"]

    fig = go.Figure()
    for categoria, valor, color in zip(categorias, valores, colores):
        if valor is None or pd.isna(valor):
            continue
        fig.add_trace(
            go.Bar(
                x=[categoria],
                y=[valor],
                name=categoria,
                marker={"color": color, "line": {"color": "#ffffff", "width": 2}},
                width=0.48,
                text=[f"{valor:.1f}"],
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    f"<b>{categoria}</b><br>"
                    "Resultado normalizado: %{y:.1f}/100"
                    "<extra></extra>"
                ),
            )
        )

    sub_delta = (
        f"Diferencia: {delta:+.1f} puntos" if delta is not None else "Diferencia: N/D"
    )
    fig.update_layout(
        title=None,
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
                "text": sub_delta,
                "xref": "paper",
                "yref": "paper",
                "x": 0.5,
                "y": 1.08,
                "showarrow": False,
                "font": {"family": "Montserrat", "size": 10, "color": "#056734"},
            }
        ],
    )
    return _configurar_grafica(fig, 255)


# ============================================================
# 12. TARJETAS: TRES GRÁFICAS POR ATRIBUTO
# ============================================================


def render_tarjetas_por_atributo(
    tabla: pd.DataFrame,
    df_vieja: pd.DataFrame | None,
    df_nueva: pd.DataFrame | None,
    mapa_nueva: dict[str, str],
) -> None:
    for _, row in tabla.iterrows():
        attr = str(row["atributo"])
        col_v = COLS_VIEJA_4.get(attr, "")
        col_n = mapa_nueva.get(attr, "")

        st.markdown(
            f"""
            <div class="seccion-titulo">{attr}</div>
            <div class="seccion-descripcion">
                Distribución de respuestas y comparación descriptiva entre los dos instrumentos.
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2, c3 = st.columns([1, 1, 1], gap="medium")

        with c1:
            st.markdown(
                """
                <div class="pbi-card">
                    <div class="pbi-head">ENCUESTA ANTIGUA · 4 CATEGORÍAS</div>
                    <div class="pbi-body">
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div class="pbi-meta">
                    n = {int(row['n_antigua']):,} · No sabe: {row['nr_ant_pct']}%
                </div>
                """,
                unsafe_allow_html=True,
            )
            if isinstance(df_vieja, pd.DataFrame) and col_v in df_vieja.columns:
                fig_v = _fig_antigua_barras(df_vieja[col_v], "")
                st.plotly_chart(
                    fig_v,
                    use_container_width=True,
                    key=f"v_{attr}",
                    config={"displayModeBar": False, "responsive": True},
                )
            else:
                st.warning("No se encontró la columna en v_conoce_no_est.")
            st.markdown("</div></div>", unsafe_allow_html=True)

        with c2:
            st.markdown(
                """
                <div class="pbi-card">
                    <div class="pbi-head">ENCUESTA NUEVA · 5 CATEGORÍAS</div>
                    <div class="pbi-body">
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div class="pbi-meta">
                    n = {int(row['n_nueva']):,} · Sin información: {row['nr_nue_pct']}%
                </div>
                """,
                unsafe_allow_html=True,
            )
            if isinstance(df_nueva, pd.DataFrame) and col_n in df_nueva.columns:
                fig_n = _fig_nueva_barras(df_nueva[col_n], "")
                st.plotly_chart(
                    fig_n,
                    use_container_width=True,
                    key=f"n_{attr}",
                    config={"displayModeBar": False, "responsive": True},
                )
            else:
                st.warning("No se encontró la columna en n_conoce_no_est.")
            st.markdown("</div></div>", unsafe_allow_html=True)

        with c3:
            st.markdown(
                """
                <div class="pbi-card">
                    <div class="pbi-head pbi-head-cruce">COMPARATIVO · ESCALA NORMALIZADA</div>
                    <div class="pbi-body">
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                """
                <div class="pbi-meta">Resultados expresados en escala de 0 a 100</div>
                """,
                unsafe_allow_html=True,
            )
            fig_c = _fig_cruce_0_100(
                row["mm_ant_0_100"],
                row["mm_nue_0_100"],
                row["delta_mm_pp"],
            )
            st.plotly_chart(
                fig_c,
                use_container_width=True,
                key=f"c_{attr}",
                config={"displayModeBar": False, "responsive": True},
            )
            st.markdown("</div></div>", unsafe_allow_html=True)


# ============================================================
# 13. EXPLICACIÓN METODOLÓGICA
# ============================================================


def render_metodologia() -> None:
    with st.expander("¿Cómo se construyó el comparativo?", expanded=False):
        st.subheader("¿Cómo se comparan las dos encuestas?")
        st.write(
            "Las dos encuestas evalúan los mismos cuatro atributos de percepción de marca, "
            "pero utilizan escalas de respuesta diferentes. Para facilitar la comparación, "
            "las respuestas se convierten a una escala común de 0 a 100."
        )

        st.markdown("**1. Encuesta antigua**")
        st.write(
            "Las cuatro categorías de respuesta se convierten a los siguientes valores:"
        )
        st.code(
            "Mala = 0\nRegular = 33,33\nBuena = 66,67\nMuy buena = 100",
            language="text",
        )

        st.markdown("**2. Encuesta nueva**")
        st.write(
            "Las respuestas originales van de 1 a 5. Se convierten a la escala de 0 a 100 "
            "mediante la siguiente fórmula:"
        )
        st.latex(r"\text{Valor normalizado} = \frac{\text{Respuesta}-1}{4}\times 100")

        st.markdown("**3. ¿Qué se compara?**")
        st.write(
            "Para cada atributo se calcula el promedio de las respuestas después de "
            "convertirlas a la escala de 0 a 100. Luego se calcula la diferencia entre "
            "el promedio de la encuesta nueva y el de la antigua."
        )

        st.markdown("**4. Alcance de la comparación**")
        st.info(
            "Los resultados deben interpretarse como una referencia descriptiva. "
            "No demuestran por sí solos un cambio estadísticamente significativo "
            "en la percepción de marca."
        )


# ============================================================
# 14. LECTURA EJECUTIVA Y JUSTIFICACIÓN DE ELIMINADOS
# ============================================================


def analisis(tabla: pd.DataFrame, ciudad_sel: str) -> None:
    st.markdown(
        '<div class="seccion-titulo">Lectura de resultados</div>',
        unsafe_allow_html=True,
    )

    if not isinstance(tabla, pd.DataFrame) or tabla.empty:
        st.info("No hay resultados disponibles para analizar.")
        return

    validas = tabla.dropna(subset=["delta_mm_pp"])
    if validas.empty:
        st.info("No hay suficientes resultados para construir la lectura comparativa.")
        return

    peor = validas.sort_values("delta_mm_pp").iloc[0]
    mejor = validas.sort_values("delta_mm_pp", ascending=False).iloc[0]

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Menor diferencia observada</div>
                <div class="kpi-value">{peor['delta_mm_pp']:+.1f}</div>
                <div class="kpi-description">{peor['atributo']} · {ciudad_sel}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Mayor diferencia observada</div>
                <div class="kpi-value">{mejor['delta_mm_pp']:+.1f}</div>
                <div class="kpi-description">{mejor['atributo']} · {ciudad_sel}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def justifica_eliminado() -> None:
    """Explica la exclusión de prestigio y empleabilidad con componentes nativos."""
    with st.expander(
        "Justificación · Exclusión de prestigio y empleabilidad",
        expanded=False,
    ):
        st.write(
            "Prestigio y empleabilidad se excluyeron del comparativo pareado por solicitud "
            "del área de mercadeo para acortar la encuesta y mantener la paridad con los "
            "4 atributos graficados."
        )

        col_p, col_e = st.columns(2)

        with col_p:
            st.write("**PRESTIGIO** (top-2 Pearson en encuesta antigua)")
            st.write("- Calidad académica: r = 0.730")
            st.write("- Innovación y modernidad: r = 0.659")
            m1, m2 = st.columns(2)
            m1.metric("Calidad académica", "0.730")
            m2.metric("Innovación", "0.659")

        with col_e:
            st.write("**EMPLEABILIDAD** (top-2 Pearson en encuesta antigua)")
            st.write("- Innovación y modernidad: r = 0.704")
            st.write("- Calidad académica: r = 0.679")
            m3, m4 = st.columns(2)
            m3.metric("Innovación", "0.704")
            m4.metric("Calidad académica", "0.679")

        st.info(
            "Nota — ¿Qué es el coeficiente de Pearson? Es un número entre -1 y 1 que mide "
            "qué tanto se mueven juntos dos puntajes en línea recta. En palabras sencillas: "
            "si alguien califica alto aquí, es muy probable que califique alto en el otro lado. "
            "No implica causalidad ni demuestra que los ítems sean prescindibles."
        )


# ============================================================
# 15. MAIN
# ============================================================


def main() -> None:
    st.markdown(
        '<div class="titulo-pagina">Comparativo · Percepción de Marca CUN</div>'
        '<div class="subtitulo-pagina">Segmento Conocedores · Encuesta antigua vs. encuesta nueva</div>',
        unsafe_allow_html=True,
    )

    ruta_excel = _localizar_excel()
    if ruta_excel is None:
        st.error(f"No se encontró el archivo {NOMBRE_EXCEL}.")
        return

    hojas = cargar_hojas_excel(str(ruta_excel))
    ciudad_sel, hojas_filtradas = render_sidebar()

    if isinstance(hojas_filtradas, dict) and hojas_filtradas:
        hojas_filt = hojas_filtradas
    else:
        hojas_filt = _filtrar_por_ciudad(hojas, ciudad_sel)

    df_vieja = hojas_filt.get("v_conoce_no_est")
    df_nueva = hojas_filt.get("n_conoce_no_est")

    mapa_nueva = resolver_mapa_nueva(df_nueva)
    tabla = preparar_comparativa_atributos(df_vieja, df_nueva, mapa_nueva)

    render_tarjetas_por_atributo(tabla, df_vieja, df_nueva, mapa_nueva)
    analisis(tabla, ciudad_sel)
    justifica_eliminado()
    render_metodologia()


if __name__ == "__main__":
    main()
