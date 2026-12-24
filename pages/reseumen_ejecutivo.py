# pages/resumen_ejecutivo.py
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
        page_title="Resumen Ejecutivo · Percepción de Marca CUN",
        page_icon="📋",
        layout="wide",
    )
except st.errors.StreamlitAPIException:
    pass

# ============================================================
# COLUMNAS
# ============================================================

COL_TOM_V = "cuando_piensa_en_universidades_en_colombia_cual_es_la_primera_que_se_le_viene_a_la_mente"
COL_TOM_N = "tom_norm"
COLS_EVOC_V = ["evoc_1_norm", "evoc_2_norm", "evoc_3_norm"]
COLS_EVOC_N = ["evoc_1_norm", "evoc_2_norm", "evoc_3_norm"]
COL_IES_V = "ies_seleccion_raw_norm"
COL_IES_N = "ies_seleccion_norm"
COL_CONOC_V = "que_tanto_conoce_la_cun"
COL_CONOC_N = (
    "Qué_tanto_conoce_la_CUN_Corporación_Unificada_Nacional_de_Educación_Superior"
)

ATRIBUTOS = {
    "Calidad": (
        "calidad_academica",
        "Sin_estar_matriculadoa_cómo_calificas_a_la_CUN_en_cada_uno_de_los_siguientes_aspectos_según",
    ),
    "Flexibilidad": (
        "flexibilidad_horarios_virtualidad",
        "Sin_estar_matriculadoa_cómo_calificas_a_la_CUN_en_cada_uno_de_los_siguientes_aspectos_según_1",
    ),
    "Innovación": (
        "innovacion_modernidad",
        "Sin_estar_matriculadoa_cómo_calificas_a_la_CUN_en_cada_uno_de_los_siguientes_aspectos_según_2",
    ),
    "Precio": (
        "accesibilidad_precio",
        "Sin_estar_matriculadoa_cómo_calificas_a_la_CUN_en_cada_uno_de_los_siguientes_aspectos_según_3",
    ),
}

COL_CONF_V = "que_nivel_de_confianza_le_genera_la_cun"
COL_CONF_N = (
    "En_una_escala_de_1_a_5_cómo_calificarías_la_imagen_general_de_la_CUN_en_tu_entorno"
)
COL_NPS_N = "Qué_tan_probable_es_que_recomiendes_la_CUN_a_un_amigo_familiar_o_compañero_que_busque_univers"
COL_BARRERA_V = "cual_seria_la_principal_razon_para_no_estudiar_en_la_cun"
COL_BARRERA_N = "Cuál_considera_que_es_el_principal_motivo_por_el_cual_NO_estudia_o_NO_se_ha_matriculado_en_la_CUN"

PODS = {
    "Empleabilidad": "Qué_crees_que_hace_diferente_a_la_CUN_de_otras_universidades_de_tu_ciudad__Su_enfoque_en_emp",
    "Tecnología": "Qué_crees_que_hace_diferente_a_la_CUN_de_otras_universidades_de_tu_ciudad__Su_tecnología_e_i",
    "Modelo": "Qué_crees_que_hace_diferente_a_la_CUN_de_otras_universidades_de_tu_ciudad__Su_modelo_educativo",
    "Horarios": "Qué_crees_que_hace_diferente_a_la_CUN_de_otras_universidades_de_tu_ciudad__Sus_horarios_flex",
    "Precios": "Qué_crees_que_hace_diferente_a_la_CUN_de_otras_universidades_de_tu_ciudad__Sus_precios_acces",
}

COL_ASOC_N = (
    "Únicamente_por_el_nombre_con_qué_tipo_de_institución_la_asocia_principalmente"
)
COL_NOMBRE_TIPO_V = "por_el_nombre_que_tipo_de_institucion_cree_que_es"
COL_NOMBRE_TIPO_N = "Por_el_nombre_CUN_qué_tipo_de_institución_cree_que_es"
COL_DIF_V = "que_cree_que_diferencia_a_la_cun_de_otras_universidades"
COL_ASOC_V = "con_cual_de_estas_ideas_asocia_mas_a_la_cun"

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
# ESTILO CUN
# ============================================================

st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap');
    html, body, [class*="css"] { font-family: 'Montserrat', sans-serif !important; }
    .stApp { background-color: #eef2f6; color: #1e293b; }
    .block-container { padding: 1.4rem 2rem 3rem !important; max-width: 100% !important; }

    .pilar-banner {
        background: linear-gradient(110deg, #0f2c4c, #17456c);
        color: #ffffff; border-radius: 14px; padding: 0.85rem 1.2rem;
        margin: 1.5rem 0 0.85rem; border-left: 7px solid #056734;
        box-shadow: 0 4px 14px rgba(15,44,76,0.12);
    }
    .pilar-banner h2 { margin: 0; font-size: 1.15rem; font-weight: 900; }
    .pilar-banner p { margin: 0.15rem 0 0; font-size: 0.78rem; color: #dbeafe; }

    .chart-card {
        background: #ffffff; border-radius: 16px; padding: 1.1rem 1.2rem 0.6rem;
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.08); margin-bottom: 1rem;
    }
    .pregunta-txt { font-size: 0.98rem; font-weight: 800; color: #0f2c4c; margin: 0 0 0.25rem 0; }
    .sub-txt { font-size: 0.76rem; color: #64748b; margin-bottom: 0.45rem; }

    .badge-ver {
        display: inline-block; font-size: 0.65rem; font-weight: 800; text-transform: uppercase;
        padding: 0.2rem 0.6rem; border-radius: 999px; margin-bottom: 0.35rem;
    }
    .badge-antigua { background: #e2e8f0; color: #475569; }
    .badge-nueva { background: #dcfce7; color: #166534; }
    .badge-alerta { background: #fee2e2; color: #991b1b; }
    .num-kpi { font-size: 1.75rem; font-weight: 900; color: #0f2c4c; }
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# HELPERS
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


def _norm(v: str) -> str:
    s = unicodedata.normalize("NFKD", str(v)).encode("ascii", "ignore").decode("utf-8")
    return re.sub(r"\s+", " ", s.strip().lower())


def _datos_sidebar():
    res = render_sidebar()
    ciudad, hojas = "Todos", {}
    if isinstance(res, tuple) and len(res) == 2:
        if isinstance(res[0], str) and res[0].strip():
            ciudad = res[0].strip()
        if isinstance(res[1], dict):
            hojas = {
                str(k): v for k, v in res[1].items() if isinstance(v, pd.DataFrame)
            }
    if not hojas and isinstance(st.session_state.get("hojas_filtradas"), dict):
        hojas = {
            str(k): v
            for k, v in st.session_state["hojas_filtradas"].items()
            if isinstance(v, pd.DataFrame)
        }
    return ciudad, hojas


def _unir(hojas, nombres):
    dfs = [
        hojas[n].copy()
        for n in nombres
        if isinstance(hojas.get(n), pd.DataFrame) and not hojas[n].empty
    ]
    return pd.concat(dfs, ignore_index=True, sort=False) if dfs else pd.DataFrame()


def _res_col(df, col):
    if not isinstance(df, pd.DataFrame) or df.empty:
        return None
    if col in df.columns:
        return col
    obj = _norm(col).replace(" ", "_")
    return next((c for c in df.columns if obj in _norm(str(c)).replace(" ", "_")), None)


def _moe(n: int):
    return round(1.96 * np.sqrt(0.25 / n) * 100, 1) if n > 0 else None


def _estado(n: int):
    if n >= 100:
        return "Válida", "badge-nueva"
    if n >= 30:
        return "Tendencia", "badge-antigua"
    return "No válida", "badge-alerta"


def _norm_uni(v):
    if pd.isna(v):
        return None
    s = re.sub(
        r"^(universidad|nombre universidad)\s*:\s*", "", str(v).strip(), flags=re.I
    ).strip()
    return (
        None
        if not s or s.lower() in {"nan", "ninguna", "no se", "nose", "test", "."}
        else s
    )


def _es_cun(v) -> bool:
    n = _norm(v)
    return "cun" in n or "unificada nacional" in n


def _extraer_ies(df, col):
    rc = _res_col(df, col)
    if not rc or df.empty:
        return pd.Series(dtype=str)
    vals = [
        u
        for raw in df[rc].dropna().astype(str)
        for p in re.split(r"[;,|]", raw)
        if (u := _norm_uni(p))
    ]
    return pd.Series(vals, dtype=str)


def _extraer_menciones(df, cols):
    if df.empty:
        return pd.Series(dtype=str)
    vals = []
    for c in cols:
        rc = _res_col(df, c)
        if rc:
            vals.extend([u for x in df[rc].dropna() if (u := _norm_uni(x))])
    return pd.Series(vals, dtype=str)


def _freq(df, col, top_n=5):
    rc = _res_col(df, col)
    if not rc or df.empty:
        return pd.Series(dtype=int), 0
    s = df[rc].dropna().astype(str).str.strip()
    s = s[~s.str.lower().isin(_VACIOS)]
    if s.empty:
        return pd.Series(dtype=int), 0
    return s.value_counts().head(top_n), int(len(s))


def _barras(labels, counts, total, color, key, sufijo="pct", height=240):
    if not labels or len(labels) < 2:
        st.info("Sin suficientes categorías comparables en este corte.")
        return
    if sufijo == "pct":
        tot = max(total, 1)
        xs = [round(c / tot * 100, 1) for c in counts]
        txts = [f"{c:,} ({x:.1f}%)" for c, x in zip(counts, xs)]
        rng = [0, max(max(xs) * 1.35, 15)]
    else:
        xs = counts
        txts = [f"{x:.1f}/100" for x in xs]
        rng = [0, 125]

    fig = go.Figure(
        go.Bar(
            y=labels[::-1],
            x=xs[::-1],
            orientation="h",
            marker={"color": color},
            text=txts[::-1],
            textposition="outside",
            cliponaxis=False,
        )
    )
    fig.update_layout(
        height=height,
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        margin={"l": 10, "r": 120, "t": 8, "b": 8},
        xaxis={"range": rng, "visible": False, "fixedrange": True},
        yaxis={"tickfont": {"size": 10, "color": "#1e293b"}, "fixedrange": True},
    )
    st.plotly_chart(
        fig, use_container_width=True, key=key, config={"displayModeBar": False}
    )


def _pilar_header(titulo, sub):
    st.markdown(
        f'<div class="pilar-banner"><h2>{titulo}</h2><p>{sub}</p></div>',
        unsafe_allow_html=True,
    )


def _clase_badge(texto: str) -> str:
    if any(k in texto for k in ("Nueva", "NPS", "POD")):
        return "badge-nueva"
    return "badge-antigua"


def _pregunta_2graf(
    num_q,
    pregunta,
    sub,
    badge_l,
    color_l,
    lbl_l,
    cnt_l,
    tot_l,
    badge_r,
    color_r,
    lbl_r,
    cnt_r,
    tot_r,
    key_base,
    sufijo_l="pct",
    sufijo_r="pct",
):
    st.markdown(
        f'<div class="chart-card"><div class="pregunta-txt">{num_q}. {pregunta}</div>'
        f'<div class="sub-txt">{sub}</div>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown(
            f'<span class="badge-ver {_clase_badge(badge_l)}">{badge_l}</span>',
            unsafe_allow_html=True,
        )
        _barras(lbl_l, cnt_l, tot_l, color_l, f"{key_base}_l", sufijo=sufijo_l)
    with c2:
        st.markdown(
            f'<span class="badge-ver {_clase_badge(badge_r)}">{badge_r}</span>',
            unsafe_allow_html=True,
        )
        _barras(lbl_r, cnt_r, tot_r, color_r, f"{key_base}_r", sufijo=sufijo_r)
    st.markdown("</div>", unsafe_allow_html=True)


def _serie_con_cun(serie_uni: pd.Series, top_comp: int = 4):
    if serie_uni.empty:
        return [], [], 0
    vc = serie_uni.value_counts()
    cun_n = int(vc[vc.index.map(_es_cun)].sum())
    comp = vc[~vc.index.map(_es_cun)].head(top_comp)
    labels = ["CUN"] + comp.index.tolist()
    counts = [cun_n] + comp.values.astype(int).tolist()
    return labels, counts, int(len(serie_uni))


# ============================================================
# MAIN
# ============================================================


def main():
    ciudad, hojas = _datos_sidebar()
    limpias = {k: v for k, v in hojas.items() if "cuarentena" not in _norm(k)}

    df_v = _unir(limpias, ["v_no_conoce", "v_conoce_no_est", "v_estudiantes"])
    df_n = _unir(limpias, ["n_no_conoce", "n_conoce_no_est"])
    df_v_con = limpias.get("v_conoce_no_est", pd.DataFrame())
    df_n_con = limpias.get("n_conoce_no_est", pd.DataFrame())

    # 0. Validez por ciudad
    nv, nn = len(df_v), len(df_n)
    ev, cv = _estado(nv)
    en, cn = _estado(nn)
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown(
            f'<div class="chart-card"><span class="badge-ver {cv}">{ev}</span>'
            f'<div class="pregunta-txt">Antigua · {ciudad}</div><div class="num-kpi">{nv:,}</div>'
            f'<div class="sub-txt">MOE 95%: ±{_moe(nv) or "—"} pp</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="chart-card"><span class="badge-ver {cn}">{en}</span>'
            f'<div class="pregunta-txt">Nueva · {ciudad}</div><div class="num-kpi">{nn:,}</div>'
            f'<div class="sub-txt">MOE 95%: ±{_moe(nn) or "—"} pp</div></div>',
            unsafe_allow_html=True,
        )

    # ========================================================
    # PILAR 1: NOTORIEDAD (4 PREGUNTAS CON RESPALDO DIRECTO)
    # ========================================================
    _pilar_header(
        "Pilar 1 · Notoriedad y Universidades (Keller, 1993)",
        "4 preguntas · Columnas directas",
    )

    ies_v, ies_n = _extraer_ies(df_v, COL_IES_V), _extraer_ies(df_n, COL_IES_N)
    vcv, vcn = ies_v.value_counts().head(5), ies_n.value_counts().head(5)
    _pregunta_2graf(
        1,
        "¿Qué universidad elige más la gente para estudiar (antes vs. ahora)?",
        f"Ciudad: {ciudad}",
        "Antigua",
        "#475569",
        vcv.index.tolist(),
        vcv.values.astype(int).tolist(),
        len(ies_v),
        "Nueva",
        "#056734",
        vcn.index.tolist(),
        vcn.values.astype(int).tolist(),
        len(ies_n),
        "p1_q1",
    )

    tv, tn = _extraer_menciones(df_v, [COL_TOM_V]), _extraer_menciones(
        df_n, [COL_TOM_N]
    )
    lv_t, cv_t, tv_tot = _serie_con_cun(tv, 4)
    ln_t, cn_t, tn_tot = _serie_con_cun(tn, 4)
    _pregunta_2graf(
        2,
        "¿Cómo se ubica CUN frente a los competidores en Top of Mind?",
        f"Ciudad: {ciudad}",
        "Antigua",
        "#475569",
        lv_t,
        cv_t,
        tv_tot,
        "Nueva",
        "#056734",
        ln_t,
        cn_t,
        tn_tot,
        "p1_q2",
    )

    ev, en_s = _extraer_menciones(df_v, COLS_EVOC_V), _extraer_menciones(
        df_n, COLS_EVOC_N
    )
    lv_e, cv_e, ev_tot = _serie_con_cun(ev, 4)
    ln_e, cn_e, en_tot = _serie_con_cun(en_s, 4)
    _pregunta_2graf(
        3,
        "¿Cómo se ubica CUN frente a los competidores en Evocación 1–3?",
        f"Ciudad: {ciudad}",
        "Antigua",
        "#475569",
        lv_e,
        cv_e,
        ev_tot,
        "Nueva",
        "#056734",
        ln_e,
        cn_e,
        en_tot,
        "p1_q3",
    )

    fv, tn_c = _freq(df_v, COL_CONOC_V, 5)
    fn_c, tn_cn = _freq(df_n, COL_CONOC_N, 5)
    _pregunta_2graf(
        4,
        "¿Cómo cambió el conocimiento declarado de la CUN?",
        f"Ciudad: {ciudad}",
        "Antigua",
        "#475569",
        fv.index.tolist(),
        fv.values.astype(int).tolist(),
        tn_c,
        "Nueva",
        "#056734",
        fn_c.index.tolist(),
        fn_c.values.astype(int).tolist(),
        tn_cn,
        "p1_q4",
    )

    # ========================================================
    # PILAR 2: ATRIBUTOS (3 PREGUNTAS CON RESPALDO DIRECTO)
    # ========================================================
    _pilar_header(
        "Pilar 2 · Percepción de Atributos (Zeithaml, 1988)",
        "3 preguntas · Índice 0–100",
    )

    mapa_v = {"mala": 1, "regular": 2, "buena": 3, "muy buena": 4}
    scores_v, scores_n = {}, {}
    for k, (cv_col, cn_col) in ATRIBUTOS.items():
        rv = _res_col(df_v_con, cv_col)
        if rv and not df_v_con.empty:
            sv = df_v_con[rv].astype(str).str.strip().str.lower().map(mapa_v).dropna()
            if not sv.empty:
                scores_v[k] = round(float(((sv - 1) / 3 * 100).mean()), 1)
        rn = _res_col(df_n_con, cn_col)
        if rn and not df_n_con.empty:
            sn = pd.to_numeric(df_n_con[rn], errors="coerce")
            sn = sn.where(sn.between(1, 5)).dropna()
            if not sn.empty:
                scores_n[k] = round(float(((sn - 1) / 4 * 100).mean()), 1)

    keys_atr = list(ATRIBUTOS.keys())
    _pregunta_2graf(
        1,
        "¿Cómo rinden los 4 atributos antes vs. ahora (0–100)?",
        f"Ciudad: {ciudad}",
        "Antigua",
        "#475569",
        keys_atr,
        [scores_v.get(k, 0.0) for k in keys_atr],
        100,
        "Nueva",
        "#056734",
        keys_atr,
        [scores_n.get(k, 0.0) for k in keys_atr],
        100,
        "p2_q1",
        "idx",
        "idx",
    )

    _pregunta_2graf(
        2,
        "Calidad vs. Innovación (0–100)",
        f"Ciudad: {ciudad}",
        "Antigua",
        "#475569",
        ["Calidad", "Innovación"],
        [scores_v.get("Calidad", 0.0), scores_v.get("Innovación", 0.0)],
        100,
        "Nueva",
        "#056734",
        ["Calidad", "Innovación"],
        [scores_n.get("Calidad", 0.0), scores_n.get("Innovación", 0.0)],
        100,
        "p2_q2",
        "idx",
        "idx",
    )

    _pregunta_2graf(
        3,
        "Flexibilidad vs. Precio (0–100)",
        f"Ciudad: {ciudad}",
        "Antigua",
        "#475569",
        ["Flexibilidad", "Precio"],
        [scores_v.get("Flexibilidad", 0.0), scores_v.get("Precio", 0.0)],
        100,
        "Nueva",
        "#056734",
        ["Flexibilidad", "Precio"],
        [scores_n.get("Flexibilidad", 0.0), scores_n.get("Precio", 0.0)],
        100,
        "p2_q3",
        "idx",
        "idx",
    )

    # ========================================================
    # PILAR 3: REPUTACIÓN (4 PREGUNTAS CON RESPALDO DIRECTO)
    # ========================================================
    _pilar_header(
        "Pilar 3 · Reputación y Conversión (Reichheld, 2003)",
        "4 preguntas · NPS solo en Nueva",
    )

    rc_nps = _res_col(df_n_con, COL_NPS_N)
    s_nps = (
        pd.to_numeric(df_n_con[rc_nps], errors="coerce").dropna()
        if (rc_nps and not df_n_con.empty)
        else pd.Series(dtype=float)
    )
    s_nps = s_nps[s_nps.between(0, 10)]
    tot_nps = int(len(s_nps))
    prom = int((s_nps >= 9).sum())
    pas = int(s_nps.isin([7, 8]).sum())
    det = int((s_nps <= 6).sum())
    nps_pct = round((prom - det) / tot_nps * 100, 1) if tot_nps > 0 else 0.0

    rc_cn = _res_col(df_n_con, COL_CONF_N)
    sc_n = pd.Series(dtype=float)
    if rc_cn and not df_n_con.empty:
        num = pd.to_numeric(df_n_con[rc_cn], errors="coerce")
        mapped = (
            df_n_con[rc_cn]
            .astype(str)
            .map(
                lambda x: MAPA_IMAGEN_1_5.get(
                    re.sub(r"\s+", " ", _norm(x).split("*")[0].strip())
                )
            )
        )
        sc_n = num.where(
            num.between(1, 5), pd.to_numeric(mapped, errors="coerce")
        ).dropna()
    tot_cn = int(len(sc_n))
    vc_cn = sc_n.value_counts().reindex([1, 2, 3, 4, 5], fill_value=0)

    _pregunta_2graf(
        1,
        f"NPS actual ({nps_pct:+.1f}) · Solo Nueva (Antigua no medía NPS)",
        f"Ciudad: {ciudad} · n={tot_nps:,}",
        "NPS Nueva",
        "#0f2c4c",
        ["Promotores (9–10)", "Pasivos (7–8)", "Detractores (0–6)"],
        [prom, pas, det],
        tot_nps,
        "Imagen 1–5 Nueva",
        "#056734",
        ["Positiva (4–5)", "Neutral (3)", "Negativa (1–2)"],
        [
            int(vc_cn.loc[4] + vc_cn.loc[5]),
            int(vc_cn.loc[3]),
            int(vc_cn.loc[1] + vc_cn.loc[2]),
        ],
        tot_cn,
        "p3_q1",
    )

    _pregunta_2graf(
        2,
        "¿Cómo se distribuye la imagen/confianza en escala 1–5 (Nueva)?",
        f"Ciudad: {ciudad} · n={tot_cn:,}",
        "Escala 1–5",
        "#056734",
        [
            "5 · Muy positiva",
            "4 · Positiva",
            "3 · Neutral",
            "2 · Negativa",
            "1 · Muy negativa",
        ],
        [int(vc_cn.loc[i]) for i in [5, 4, 3, 2, 1]],
        tot_cn,
        "Tramos",
        "#0f2c4c",
        ["Positiva (4–5)", "Neutral (3)", "Negativa (1–2)"],
        [
            int(vc_cn.loc[4] + vc_cn.loc[5]),
            int(vc_cn.loc[3]),
            int(vc_cn.loc[1] + vc_cn.loc[2]),
        ],
        tot_cn,
        "p3_q2",
    )

    cv_f, cv_t = _freq(df_v_con, COL_CONF_V, 6)
    fav_v = int(sum(c for l, c in zip(cv_f.index, cv_f.values) if "alta" in _norm(l)))
    med_v = int(sum(c for l, c in zip(cv_f.index, cv_f.values) if "media" in _norm(l)))
    no_fav_v = int(
        sum(
            c
            for l, c in zip(cv_f.index, cv_f.values)
            if any(k in _norm(l) for k in ("baja", "ninguna"))
        )
    )
    _pregunta_2graf(
        3,
        "¿Cuál era la distribución de confianza en la Antigua?",
        f"Ciudad: {ciudad} · n={cv_t:,} (proxy, no NPS)",
        "Antigua (detalle)",
        "#475569",
        [str(x) for x in cv_f.index],
        cv_f.values.astype(int).tolist(),
        cv_t,
        "Antigua (tramos)",
        "#64748b",
        ["Alta", "Media", "Baja + Ninguna"],
        [fav_v, med_v, no_fav_v],
        cv_t,
        "p3_q3",
    )

    bv_f, bv_t = _freq(df_v_con, COL_BARRERA_V, 5)
    bn_f, bn_t = _freq(df_n_con, COL_BARRERA_N, 5)
    _pregunta_2graf(
        4,
        "¿Cuál es la barrera principal de no matrícula (antes vs. ahora)?",
        f"Ciudad: {ciudad}",
        "Antigua",
        "#475569",
        [x[:34] for x in bv_f.index],
        bv_f.values.astype(int).tolist(),
        bv_t,
        "Nueva",
        "#056734",
        [x[:34] for x in bn_f.index],
        bn_f.values.astype(int).tolist(),
        bn_t,
        "p3_q4",
    )

    # ========================================================
    # PILAR 4: POSICIONAMIENTO (4 PREGUNTAS CON RESPALDO DIRECTO)
    # ========================================================
    _pilar_header(
        "Pilar 4 · Posicionamiento y Diferenciación (Kotler & Keller, 2012)",
        "4 preguntas · Columnas directas",
    )

    pods = {}
    for k, col in PODS.items():
        rc = _res_col(df_n_con, col)
        if rc and not df_n_con.empty:
            s = pd.to_numeric(df_n_con[rc], errors="coerce")
            s = s.where(s.between(1, 5)).dropna()
            if not s.empty:
                pods[k] = round(float(((s - 1) / 4 * 100).mean()), 1)

    pods_ord = sorted(pods.items(), key=lambda x: x[1], reverse=True)
    _pregunta_2graf(
        1,
        "¿Cómo se puntúan los PODs en Nueva (0–100)?",
        f"Ciudad: {ciudad}",
        "PODs Nueva",
        "#056734",
        [k for k, _ in pods_ord],
        [v for _, v in pods_ord],
        100,
        "PODs (orden alfabético)",
        "#0f2c4c",
        list(pods.keys()),
        list(pods.values()),
        100,
        "p4_q1",
        "idx",
        "idx",
    )

    an_f, an_t = _freq(df_n, COL_ASOC_N, 5)
    tv_f, tv_t = _freq(df_v, COL_NOMBRE_TIPO_V, 5)
    tn_f, tn_t = _freq(df_n, COL_NOMBRE_TIPO_N, 5)
    _pregunta_2graf(
        2,
        "¿Qué tipo de institución creen que es por el nombre (antes vs. ahora)?",
        f"Ciudad: {ciudad}",
        "Antigua",
        "#475569",
        [x[:34] for x in tv_f.index],
        tv_f.values.astype(int).tolist(),
        tv_t,
        "Nueva",
        "#056734",
        [x[:34] for x in tn_f.index],
        tn_f.values.astype(int).tolist(),
        tn_t,
        "p4_q2",
    )

    _pregunta_2graf(
        3,
        "¿Con qué se asocia la CUN solo por el nombre (Nueva)?",
        f"Ciudad: {ciudad}",
        "Asociación Nueva",
        "#056734",
        [x[:34] for x in an_f.index],
        an_f.values.astype(int).tolist(),
        an_t,
        "Tipo por nombre Nueva",
        "#0f2c4c",
        [x[:34] for x in tn_f.index],
        tn_f.values.astype(int).tolist(),
        tn_t,
        "p4_q3",
    )

    dv_f, dv_t = _freq(df_v_con, COL_DIF_V, 5)
    av_f, av_t = _freq(df_v_con, COL_ASOC_V, 5)
    _pregunta_2graf(
        4,
        "¿Cuál era la diferenciación y asociación histórica de referencia?",
        f"Ciudad: {ciudad} · Antigua",
        "Diferenciación",
        "#475569",
        [x[:34] for x in dv_f.index],
        dv_f.values.astype(int).tolist(),
        dv_t,
        "Asociación",
        "#64748b",
        [x[:34] for x in av_f.index],
        av_f.values.astype(int).tolist(),
        av_t,
        "p4_q4",
    )


if __name__ == "__main__":
    main()
