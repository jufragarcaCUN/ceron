# pages/resultados.py

# pyrefly: ignore[missing-import]
import streamlit as st
import pandas as pd
import re
import unicodedata

# pyrefly: ignore[missing-import]
from components.sidebar import render_sidebar, HOJAS

# ============================================================
# 1. CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(
    page_title="Resultados · Percepción de Marca CUN",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# 2. ESTILOS CSS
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

    .vbar-wrap {
        display: flex;
        align-items: flex-end;
        justify-content: space-around;
        gap: 0.8rem;
        height: 240px;
        padding: 1rem 0.5rem 0 0.5rem;
        border-bottom: 2px solid #e2e8f0;
    }

    .vbar-col {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: flex-end;
        flex: 1;
        height: 100%;
    }

    .vbar-total {
        font-size: 0.78rem;
        font-weight: 900;
        color: #0f2c4c;
        margin-bottom: 4px;
    }

    .vbar-stack {
        width: 75%;
        max-width: 58px;
        display: flex;
        flex-direction: column-reverse;
        border-radius: 6px 6px 0 0;
        overflow: hidden;
        animation: growVBar 1s ease forwards;
        height: 0%;
    }

    .seg-mujer {
        background: #056734;
    }

    .seg-hombre {
        background: #94bd0d;
    }

    .seg-otra {
        background: #38bdf8;
    }

    .seg-prefiere {
        background: #94a3b8;
    }

    .vbar-label {
        font-size: 0.68rem;
        color: #64748b;
        font-weight: 700;
        margin-top: 6px;
        text-align: center;
        white-space: nowrap;
    }

    .leyenda {
        display: flex;
        gap: 1rem;
        flex-wrap: wrap;
        margin-top: 0.7rem;
        font-size: 0.7rem;
        color: #475569;
        font-weight: 600;
    }

    .leyenda span {
        display: inline-flex;
        align-items: center;
        gap: 4px;
    }

    .leyenda i {
        width: 10px;
        height: 10px;
        border-radius: 2px;
        display: inline-block;
    }

    @keyframes growVBar {
        from {
            height: 0%;
        }
        to {
            height: var(--h);
        }
    }

    .heat-wrap {
        overflow-x: auto;
        padding-bottom: 4px;
    }

    table.heatmap {
        border-collapse: separate;
        border-spacing: 4px;
        width: 100%;
        min-width: 480px;
    }

    table.heatmap th {
        font-size: 0.68rem;
        font-weight: 800;
        color: #475569;
        text-align: center;
        padding: 4px 6px;
        white-space: nowrap;
    }

    table.heatmap th.rowlabel {
        text-align: left;
        color: #0f2c4c;
        font-size: 0.74rem;
        white-space: nowrap;
        padding-right: 8px;
    }

    table.heatmap td {
        text-align: center;
        font-size: 0.78rem;
        font-weight: 800;
        border-radius: 8px;
        padding: 8px 6px;
        min-width: 46px;
    }

    table.heatmap td.vacia {
        background: #eef2f6;
        color: #94a3b8;
        font-weight: 600;
    }

    table.heatmap td.total-col {
        background: #0f2c4c;
        color: #ffffff;
    }
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# 3. FUNCIONES DE DETECCIÓN Y NORMALIZACIÓN
# ============================================================


def _buscar_col_edad(df):
    if df.empty:
        return None

    for c in df.columns:
        if "edad" in str(c).lower():
            return c

    return None


def _buscar_col_genero(df):
    if df.empty:
        return None

    for c in df.columns:
        cl = str(c).lower()

        if "sexo" in cl or "género" in cl or "genero" in cl or "identidad" in cl:
            return c

    return None


def _buscar_col_estrato(df):
    if df.empty:
        return None

    for c in df.columns:
        cl = str(c).lower()

        if "estrato" in cl or "socioeconom" in cl:
            return c

    return None


def _buscar_col_nivel_educativo(df):
    if df.empty:
        return None

    for c in df.columns:
        cl = str(c).lower()

        if "nivel" in cl and "educ" in cl:
            return c

    return None


def _norm_genero(v):
    s = str(v).strip().lower()

    if "mujer" in s:
        return "Mujer"

    if "hombre" in s:
        return "Hombre"

    if "otra" in s or "otro" in s or "no binario" in s:
        return "Otra identidad"

    if "prefiere" in s or "no responde" in s:
        return "Prefiere no responder"

    return "Sin respuesta"


def _norm_estrato(v):
    if pd.isna(v):
        return "No responde"

    s = str(v).strip()

    if not s or s.lower() in [
        "no sabe",
        "no responde",
        "no sabe / no responde",
        "nan",
    ]:
        return "No responde"

    try:
        num = int(float(s))

        if 1 <= num <= 6:
            return f"Estrato {num}"

    except (ValueError, TypeError):
        pass

    return s


def _detectar_cols_ocupacion(df):
    encontradas = []

    for c in df.columns:
        cl = str(c).strip().lower()

        if cl.startswith("ocup_"):
            encontradas.append(c)

    orden = [
        "ocup_estudia",
        "ocup_trabaja",
        "ocup_ambos",
        "ocup_desempleado",
        "ocup_hogar",
        "ocup_pensionado",
    ]

    encontradas.sort(
        key=lambda x: (
            orden.index(x.strip().lower()) if x.strip().lower() in orden else 99
        )
    )

    return encontradas


def _etiqueta_ocup(col):
    mapa = {
        "ocup_estudia": "Estudia",
        "ocup_trabaja": "Trabaja",
        "ocup_ambos": "Ambos (estudia y trabaja)",
        "ocup_desempleado": "Desempleado",
        "ocup_hogar": "Hogar",
        "ocup_pensionado": "Pensionado",
    }

    return mapa.get(
        str(col).strip().lower(),
        str(col),
    )


def _es_verdadero(v):
    if pd.isna(v):
        return False

    if isinstance(v, bool):
        return v

    if type(v).__name__ == "bool_":
        return bool(v)

    if isinstance(v, (int, float)):
        try:
            return float(v) == 1.0
        except (ValueError, TypeError):
            return False

    s = str(v).strip().lower()

    return s in (
        "1",
        "1.0",
        "true",
        "verdadero",
        "sí",
        "si",
        "yes",
    )


# ============================================================
# 4. FUNCIONES DE NORMALIZACIÓN DE UNIVERSIDADES
# ============================================================


def _normalizar_nombre_columna(s):
    """Normaliza nombres de columnas para facilitar su identificación."""

    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode("utf-8")

    return s.strip().lower().replace(" ", "_")


def _limpiar_texto(s):
    """Limpia textos de universidades para agrupar nombres equivalentes."""

    if pd.isna(s):
        return ""

    s = str(s).strip()

    if not s:
        return ""

    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("utf-8")

    return re.sub(r"\s+", " ", s).strip().lower()


def _norm_universidad(v):
    """Normaliza una respuesta de universidad y descarta respuestas inválidas."""

    if pd.isna(v):
        return None

    s = str(v).strip()

    if not s or s.lower() in (
        "nan",
        "(sin respuesta)",
        "test",
        "ninguna",
        "no se",
        "nose",
    ):
        return None

    s = re.sub(
        r"^universidad\s*:\s*",
        "",
        s,
        flags=re.IGNORECASE,
    ).strip()

    return s if s else None


def _es_cun(nombre):
    """Identifica menciones de la Corporación Unificada Nacional."""

    n = _limpiar_texto(nombre)

    return (
        "cun" in n or "unificada nacional" in n or "corporacion unificada nacional" in n
    )


# ============================================================
# 5. TARJETAS DE PARTICIPACIÓN
# ============================================================


def tarjeta_participacion(df, meta):
    """Muestra el número de encuestas por versión y segmento."""

    n = len(df)

    badge = "badge-antigua" if meta["version"] == "Antigua" else "badge-nueva"

    st.markdown(
        f'<div class="chart-card" style="text-align:center;">'
        f'<span class="badge-ver {badge}">{meta["version"]}</span>'
        f'<div class="segmento">{meta["segmento"]}</div>'
        f'<div class="num">{n}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# 6. GRÁFICA DE EDAD Y GÉNERO
# ============================================================


def grafica_edad_genero(df, meta):

    col_edad = _buscar_col_edad(df)
    col_gen = _buscar_col_genero(df)

    if df.empty or not col_edad:

        st.markdown(
            f'<div class="chart-card grafica">'
            f'<h3>Edad y Género · {meta["segmento"]}</h3>'
            f'<p style="color:#94a3b8;">Sin datos</p>'
            f"</div>",
            unsafe_allow_html=True,
        )

        return

    df_temp = df.copy()

    df_temp["_edad"] = (
        df_temp[col_edad].fillna("(sin respuesta)").astype(str).str.strip()
    )

    df_temp["_gen"] = (
        df_temp[col_gen].apply(_norm_genero) if col_gen else "Sin respuesta"
    )

    orden_edad = [
        "17–20",
        "21–25",
        "26–30",
        "31–35",
        "36-45",
        "45+",
    ]

    edades = [e for e in orden_edad if e in df_temp["_edad"].unique()]

    for e in df_temp["_edad"].unique():
        if e not in edades:
            edades.append(e)

    categorias = [
        "Mujer",
        "Hombre",
        "Otra identidad",
        "Prefiere no responder",
        "Sin respuesta",
    ]

    conteos = {
        e: {
            "total": 0,
            **{cat: 0 for cat in categorias},
        }
        for e in edades
    }

    for _, row in df_temp.iterrows():

        e = row["_edad"]
        g = row["_gen"]

        if e in conteos:
            conteos[e]["total"] += 1
            conteos[e][g] = conteos[e].get(g, 0) + 1

    max_tot = max([v["total"] for v in conteos.values()] + [1])

    html = '<div class="vbar-wrap">'

    for e in edades:

        d = conteos[e]
        tot = d["total"]

        altura_total = round((tot / max_tot) * 100)

        segs = ""

        for cat, css in [
            ("Mujer", "seg-mujer"),
            ("Hombre", "seg-hombre"),
            ("Otra identidad", "seg-otra"),
            ("Prefiere no responder", "seg-prefiere"),
            ("Sin respuesta", "seg-prefiere"),
        ]:

            n = d.get(cat, 0)

            if n > 0 and tot > 0:

                pct_seg = round((n / tot) * 100)

                segs += (
                    f'<div class="{css}" '
                    f'style="height:{pct_seg}%;" '
                    f'title="{cat}: {n} ({pct_seg}%)">'
                    f"</div>"
                )

        html += (
            f'<div class="vbar-col">'
            f'<span class="vbar-total">{tot}</span>'
            f'<div class="vbar-stack" style="--h:{altura_total}%;">'
            f"{segs}"
            f"</div>"
            f'<span class="vbar-label">{e}</span>'
            f"</div>"
        )

    html += "</div>"

    html += (
        '<div class="leyenda">'
        '<span><i class="seg-mujer"></i> Mujer</span>'
        '<span><i class="seg-hombre"></i> Hombre</span>'
        '<span><i class="seg-otra"></i> Otra identidad</span>'
        '<span><i class="seg-prefiere"></i> Prefiere no resp.</span>'
        "</div>"
    )

    st.markdown(
        f'<div class="chart-card grafica">'
        f'<h3>Edad y Género · {meta["segmento"]}</h3>'
        f'<div class="subtitulo">'
        f'Versión: {meta["version"]} · Encuestas: {len(df)}'
        f"</div>"
        f"{html}"
        f"</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# 7. GRÁFICA DE ESTRATO × EDAD
# ============================================================


def grafica_estrato_edad(df, meta):

    ORDEN_EDAD = [
        "17–20",
        "21–25",
        "26–30",
        "31–35",
        "36-45",
        "45+",
    ]

    ORDEN_ESTRATO = [
        "Estrato 1",
        "Estrato 2",
        "Estrato 3",
        "Estrato 4",
        "Estrato 5",
        "Estrato 6",
        "No responde",
    ]

    col_edad = _buscar_col_edad(df)
    col_estrato = _buscar_col_estrato(df)

    if df.empty or not col_edad or not col_estrato:

        st.markdown(
            f'<div class="chart-card">'
            f'<h3>Estrato × Edad · {meta["segmento"]}</h3>'
            f'<p style="color:#94a3b8;">Sin datos</p>'
            f"</div>",
            unsafe_allow_html=True,
        )

        return

    df_temp = df.copy()

    df_temp["_edad"] = (
        df_temp[col_edad].fillna("(sin respuesta)").astype(str).str.strip()
    )

    df_temp["_estrato"] = df_temp[col_estrato].apply(_norm_estrato)

    edades = [e for e in ORDEN_EDAD if e in df_temp["_edad"].unique()]

    for e in df_temp["_edad"].unique():
        if e not in edades:
            edades.append(e)

    estratos = [s for s in ORDEN_ESTRATO if s in df_temp["_estrato"].unique()]

    for s in df_temp["_estrato"].unique():
        if s not in estratos:
            estratos.append(s)

    matriz = {}
    max_val = 1

    for est in estratos:

        sub = df_temp[df_temp["_estrato"] == est]

        fila = {}

        for ed in edades:

            n = int((sub["_edad"] == ed).sum())

            fila[ed] = n

            if n > max_val:
                max_val = n

        matriz[est] = fila

    def color_celda(n):

        if n == 0:
            return "background:#eef2f6; color:#94a3b8;"

        inten = n / max_val

        if inten >= 0.75:
            return "background:#056734; color:#ffffff;"

        if inten >= 0.5:
            return "background:#15803d; color:#ffffff;"

        if inten >= 0.25:
            return "background:#4ade80; color:#0f2c4c;"

        return "background:#bbf7d0; color:#0f2c4c;"

    html = '<div class="heat-wrap">' '<table class="heatmap">'

    html += "<tr><th class='rowlabel'>Estrato \\ Edad</th>"

    for ed in edades:
        html += f"<th>{ed}</th>"

    html += "<th>Total</th></tr>"

    for est in estratos:

        html += f"<tr><th class='rowlabel'>{est}</th>"

        tot_fila = 0

        for ed in edades:

            n = matriz[est][ed]
            tot_fila += n

            if n == 0:
                html += "<td class='vacia'>0</td>"

            else:
                html += (
                    f"<td style='{color_celda(n)}' "
                    f"title='{est} · {ed}: {n}'>"
                    f"{n}</td>"
                )

        html += f"<td class='total-col'>{tot_fila}</td>" f"</tr>"

    html += "</table></div>"

    st.markdown(
        f'<div class="chart-card">'
        f'<h3>Estrato × Edad · {meta["segmento"]}</h3>'
        f'<div class="subtitulo">'
        f'Versión: {meta["version"]} · Encuestas: {len(df)}'
        f"</div>"
        f"{html}"
        f"</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# 8. GRÁFICA DE NIVEL EDUCATIVO
# ============================================================


def grafica_nivel_educativo(df, meta):

    col_nivel = _buscar_col_nivel_educativo(df)

    if df.empty or not col_nivel:

        st.markdown(
            f'<div class="chart-card grafica">'
            f'<h3>Nivel educativo · {meta["segmento"]}</h3>'
            f'<div class="subtitulo">'
            f'Versión: {meta["version"]} · Encuestas: {len(df)}'
            f"</div>"
            f'<p style="color:#64748b; font-size:0.8rem; '
            f'font-style:italic;">'
            f"Pregunta incluida como mejora en la encuesta nueva."
            f"</p>"
            f"</div>",
            unsafe_allow_html=True,
        )

        return

    vc = df[col_nivel].fillna("(sin respuesta)").astype(str).str.strip().value_counts()

    total = len(df) or 1

    orden = [
        "Primaria",
        "Secundaria",
        "Técnico",
        "Tecnólogo",
        "Universitario",
        "Posgrado",
    ]

    items = []

    for op in orden:

        for lbl, n in vc.items():

            if op.lower() in lbl.lower():

                items.append((op, int(n)))
                break

    for lbl, n in vc.items():

        if not any(op.lower() in lbl.lower() for op in orden):
            items.append((lbl, int(n)))

    if not items:
        return

    html = '<div style="display:flex; ' 'flex-direction:column; gap:0.45rem;">'

    for lbl, n in items:

        pct = round((n / total) * 100)

        html += (
            '<div style="display:flex; align-items:center; '
            'gap:0.6rem; font-size:0.78rem;">'
            f'<span style="flex:0 0 28%; color:#334155; '
            f"font-weight:600; overflow:hidden; "
            f'text-overflow:ellipsis; white-space:nowrap;">'
            f"{lbl}</span>"
            '<span style="flex:1; background:#e2e8f0; '
            'border-radius:6px; height:16px; overflow:hidden;">'
            f'<span style="display:block; height:100%; '
            f"width:{pct}%; "
            f"background:linear-gradient(90deg,#94bd0d,#056734); "
            f'border-radius:6px;"></span>'
            "</span>"
            f'<span style="flex:0 0 75px; text-align:right; '
            f'color:#0f2c4c; font-weight:800;">'
            f"{n} ({pct}%)</span>"
            "</div>"
        )

    html += "</div>"

    st.markdown(
        f'<div class="chart-card grafica">'
        f'<h3>Nivel educativo · {meta["segmento"]}</h3>'
        f'<div class="subtitulo">'
        f'Versión: {meta["version"]} · Encuestas: {len(df)}'
        f"</div>"
        f"{html}"
        f"</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# 9. GRÁFICA DE OCUPACIÓN PRINCIPAL · ENCUESTA ANTIGUA
# Verifica y contabiliza las seis columnas de respuesta.
# ============================================================
# ============================================================
# 9. OCUPACIÓN PRINCIPAL · ENCUESTA NUEVA (CONSOLIDADA)
# ============================================================


def grafica_ocupacion_nueva(hojas):
    nombres_hojas = ["n_no_conoce", "n_conoce_no_est"]
    columnas_ocupacion = {
        "ocup_estudia": "Estudia",
        "ocup_trabaja": "Trabaja",
        "ocup_ambos": "Ambos (estudia y trabaja)",
        "ocup_desempleado": "Desempleado",
        "ocup_hogar": "Hogar",
        "ocup_pensionado": "Pensionado",
    }

    conteos_totales = {k: 0 for k in columnas_ocupacion}
    hojas_con_datos = 0

    for nombre_hoja in nombres_hojas:
        df = hojas.get(nombre_hoja, pd.DataFrame())
        if not isinstance(df, pd.DataFrame) or df.empty:
            continue
        hojas_con_datos += 1
        for nombre_columna in columnas_ocupacion:
            col_real = next(
                (
                    c
                    for c in df.columns
                    if _normalizar_nombre_columna(c) == nombre_columna
                ),
                None,
            )
            if col_real is not None:
                conteos_totales[nombre_columna] += int(
                    df[col_real].apply(_es_verdadero).sum()
                )

    total_neto = sum(conteos_totales.values())
    nota_antigua = "En la versión pasada (encuesta antigua) no se midió esta variable."

    if hojas_con_datos == 0 or total_neto == 0:
        st.markdown(
            '<div class="chart-card grafica">'
            "<h3>Ocupación principal · Encuesta Nueva</h3>"
            f'<div class="subtitulo">Encuesta Nueva · {nota_antigua}</div>'
            '<p style="color:#64748b; font-size:0.82rem;">Sin registros válidos en esta medición.</p>'
            "</div>",
            unsafe_allow_html=True,
        )
        return

    filas = []
    for nombre_columna, etiqueta in columnas_ocupacion.items():
        n = conteos_totales[nombre_columna]
        pct = round((n / total_neto) * 100, 1)
        filas.append(
            '<div style="display:flex; align-items:center; gap:0.6rem; font-size:0.78rem;">'
            f'<span style="flex:0 0 34%; color:#334155; font-weight:600; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">{etiqueta}</span>'
            '<span style="flex:1; background:#e2e8f0; border-radius:6px; height:16px; overflow:hidden;">'
            f'<span style="display:block; height:100%; width:{min(pct, 100)}%; background:linear-gradient(90deg,#94bd0d,#056734); border-radius:6px;"></span></span>'
            f'<span style="flex:0 0 90px; text-align:right; color:#0f2c4c; font-weight:800;">{n:,} ({pct}%)</span>'
            "</div>"
        )

    st.markdown(
        '<div class="chart-card grafica">'
        "<h3>Ocupación principal · Encuesta Nueva</h3>"
        f'<div class="subtitulo">Encuesta Nueva · {nota_antigua}</div>'
        f'<div style="font-size:1.8rem; font-weight:900; color:#056734; margin-bottom:0.2rem;">{total_neto:,}</div>'
        '<div class="subtitulo">Total neto de selecciones</div>'
        f'<div style="display:flex; flex-direction:column; gap:0.55rem;">{"".join(filas)}</div>'
        '<div class="subtitulo" style="margin-top:0.8rem;">Porcentaje sobre el total de selecciones (respuesta múltiple), no sobre personas.</div>'
        "</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# 10. DETECCIÓN DE LA COLUMNA TOP OF MIND
# ============================================================


def _buscar_col_tom(df):

    if df.empty:
        return None

    for nombre in (
        "tom_norm",
        "top_of_mind",
        "tom",
    ):

        for c in df.columns:

            if _normalizar_nombre_columna(c) == nombre:
                return c

    objetivo = (
        "cuando_piensa_en_universidades_en_colombia_"
        "cual_es_la_primera_que_se_le_viene_a_la_mente"
    )

    for c in df.columns:

        if objetivo in _normalizar_nombre_columna(c):
            return c

    for c in df.columns:

        cl = _normalizar_nombre_columna(c)

        if "primera" in cl and "mente" in cl:
            return c

    return None


# ============================================================
# 11. GRÁFICA TOP OF MIND
# ============================================================


def grafica_top_of_mind(hojas):

    st.markdown(
        "<h2 style='color:#0f2c4c; font-weight:900; "
        "margin-top:2rem; border-left:6px solid #056734; "
        "padding-left:12px;'>"
        "🏆 Notoriedad · Top of Mind</h2>"
        "<p style='color:#64748b; font-weight:600; "
        "margin-bottom:1rem;'>"
        "Primera universidad que se le viene a la mente "
        "(comparativa Encuesta Antigua vs Nueva)."
        "</p>",
        unsafe_allow_html=True,
    )

    hojas_v = [
        "v_no_conoce",
        "v_conoce_no_est",
        "v_estudiantes",
    ]

    hojas_n = [
        "n_no_conoce",
        "n_conoce_no_est",
    ]

    def _unir(lista):

        dfs = [
            hojas.get(h, pd.DataFrame())
            for h in lista
            if not hojas.get(h, pd.DataFrame()).empty
        ]

        return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

    df_v = _unir(hojas_v)
    df_n = _unir(hojas_n)

    def _top4_y_cun(df):

        col = _buscar_col_tom(df)

        if df.empty or not col:
            return [], 0, 0

        base = len(df)

        nombres = df[col].apply(_norm_universidad).dropna()

        mapa = {}

        for nombre in nombres:

            clave = _limpiar_texto(nombre)

            if not clave:
                continue

            if clave not in mapa:

                mapa[clave] = {
                    "nombre": nombre,
                    "n": 0,
                }

            mapa[clave]["n"] += 1

        cun_n = sum(v["n"] for k, v in mapa.items() if _es_cun(k))

        no_cun = [(v["nombre"], v["n"]) for k, v in mapa.items() if not _es_cun(k)]

        no_cun.sort(
            key=lambda x: x[1],
            reverse=True,
        )

        return no_cun[:4], cun_n, base

    top4_v, cun_v, base_v = _top4_y_cun(df_v)
    top4_n, cun_n, base_n = _top4_y_cun(df_n)

    medallas = [
        "🥇",
        "🥈",
        "🥉",
        "🏅",
    ]

    def _tarjeta_rank(uni, n, base, medalla):

        pct = round((n / base) * 100) if base else 0

        return (
            '<div style="background:#0f2c4c; color:#fff; '
            "border-radius:16px; padding:1.1rem 0.8rem; "
            'text-align:center; flex:1; min-width:150px;">'
            f'<div style="font-size:1.6rem;">{medalla}</div>'
            '<div style="font-size:0.72rem; color:#94a3b8; '
            'font-weight:700; margin-bottom:0.35rem;">'
            "MENCIONES</div>"
            f'<div style="font-size:1.6rem; font-weight:900; '
            f'color:#94bd0d;">{n}</div>'
            f'<div style="font-size:0.72rem; color:#cbd5e1; '
            f'font-weight:700;">{pct}%</div>'
            f'<div style="font-size:0.72rem; color:#cbd5e1; '
            f'margin-top:0.5rem; line-height:1.2;">'
            f"{uni}</div>"
            "</div>"
        )

    def _tarjeta_cun(cun_n, base, version):

        pct = round((cun_n / base) * 100) if base else 0

        return (
            '<div style="background:#0f2c4c; color:#fff; '
            "border-radius:12px; padding:0.7rem 1rem; "
            'text-align:center; margin-top:0.8rem;">'
            f'<span style="font-size:0.72rem; color:#94bd0d; '
            f'font-weight:800;">CUN · {version}</span>'
            f'<span style="font-size:1rem; font-weight:900; '
            f'margin-left:0.6rem;">'
            f"{cun_n} menciones ({pct}%)</span>"
            "</div>"
        )

    col_v, col_n = st.columns(2)

    with col_v:

        st.markdown(
            "<h4 style='color:#0f2c4c; font-weight:800;'>" "🟦 Encuesta Antigua</h4>",
            unsafe_allow_html=True,
        )

        if top4_v:

            html = '<div style="display:flex; gap:0.6rem; flex-wrap:wrap;">'

            for i, (uni, n) in enumerate(top4_v):

                html += _tarjeta_rank(
                    uni,
                    n,
                    base_v,
                    medallas[i],
                )

            html += "</div>"

            st.markdown(
                html,
                unsafe_allow_html=True,
            )

        else:

            st.markdown(
                "<p style='color:#94a3b8;'>Sin datos</p>",
                unsafe_allow_html=True,
            )

        st.markdown(
            _tarjeta_cun(cun_v, base_v, "Antigua"),
            unsafe_allow_html=True,
        )

    with col_n:

        st.markdown(
            "<h4 style='color:#0f2c4c; font-weight:800;'>" "🟩 Encuesta Nueva</h4>",
            unsafe_allow_html=True,
        )

        if top4_n:

            html = '<div style="display:flex; gap:0.6rem; flex-wrap:wrap;">'

            for i, (uni, n) in enumerate(top4_n):

                html += _tarjeta_rank(
                    uni,
                    n,
                    base_n,
                    medallas[i],
                )

            html += "</div>"

            st.markdown(
                html,
                unsafe_allow_html=True,
            )

        else:

            st.markdown(
                "<p style='color:#94a3b8;'>Sin datos</p>",
                unsafe_allow_html=True,
            )

        st.markdown(
            _tarjeta_cun(cun_n, base_n, "Nueva"),
            unsafe_allow_html=True,
        )


# ============================================================
# 12. DETECCIÓN DE LAS TRES COLUMNAS DE EVOCACIÓN
# ============================================================


def _buscar_cols_evocacion(df):
    """
    Identifica las tres columnas de recordación espontánea.

    Primero busca evoc_1_norm, evoc_2_norm y evoc_3_norm.
    Si no existen, busca universidad_1, universidad_2 y universidad_3.
    """

    if df.empty:
        return []

    cols = list(df.columns)

    norm_cols = []

    for i in (1, 2, 3):

        objetivo = f"evoc_{i}_norm"

        for c in cols:

            if _normalizar_nombre_columna(c) == objetivo:

                norm_cols.append(c)
                break

    if len(norm_cols) == 3:
        return norm_cols

    encontradas = []

    for i in (1, 2, 3):

        for c in cols:

            cl = _normalizar_nombre_columna(c)

            if (
                cl == f"universidad_{i}"
                or cl.endswith(f"universidad_{i}")
                or f"universidad_{i}" in cl
            ):

                encontradas.append(c)
                break

    if len(encontradas) == 3:
        return encontradas

    fallback = [
        c
        for c in cols
        if (
            "recuerda" in _normalizar_nombre_columna(c)
            and "universidad" in _normalizar_nombre_columna(c)
        )
    ]

    return fallback[:3]


# ============================================================
# 13. TARJETA DE MENCIONES CUN EN RECORDACIÓN ESPONTÁNEA
# ============================================================


def tarjeta_cun_evocacion(
    cun_n: int,
    base: int,
    total_menciones: int,
    etiqueta: str,
):
    """
    Muestra las menciones de CUN en la recordación espontánea.
    """

    pct_base = round((cun_n / base) * 100, 1) if base else 0.0

    pct_menc = round((cun_n / total_menciones) * 100, 1) if total_menciones else 0.0

    st.markdown(
        f"<div style='background:#052e16; color:#fff; "
        f"border-left:5px solid #94bd0d; "
        f"border-radius:12px; padding:0.75rem 1rem; "
        f"margin-top:0.65rem;'>"
        f"<div style='font-size:0.72rem; color:#94bd0d; "
        f"font-weight:800;'>CUN · {etiqueta}</div>"
        f"<div style='font-size:1.1rem; font-weight:900;'>"
        f"{cun_n} menciones</div>"
        f"<div style='font-size:0.74rem; color:#d1fae5;'>"
        f"{pct_base}% sobre base (n={base}) · "
        f"{pct_menc}% sobre menciones ({total_menciones})"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# 14. RECORDACIÓN ESPONTÁNEA: TRES UNIVERSIDADES
# ============================================================


def tres_universidades(hojas):

    st.markdown(
        "<h2 style='color:#0f2c4c; font-weight:900; "
        "margin-top:2rem; border-left:6px solid #056734; "
        "padding-left:12px;'>"
        "🧠 Recordación espontánea · 3 universidades adicionales"
        "</h2>"
        "<p style='color:#64748b; font-weight:600; "
        "margin-bottom:1rem;'>"
        "Universidades adicionales que el encuestado recuerda "
        "(máximo 3).</p>",
        unsafe_allow_html=True,
    )

    hojas_v = [
        "v_no_conoce",
        "v_conoce_no_est",
        "v_estudiantes",
    ]

    hojas_n = [
        "n_no_conoce",
        "n_conoce_no_est",
    ]

    def _calcular_universidades(lista_hojas):

        mapa = {}
        base = 0
        total_menciones = 0
        cun_n = 0

        for nombre_hoja in lista_hojas:

            df = hojas.get(nombre_hoja, pd.DataFrame())

            if df.empty:
                continue

            base += len(df)

            cols = _buscar_cols_evocacion(df)

            if len(cols) != 3:

                st.error(
                    f"El segmento {nombre_hoja} tiene "
                    f"{len(cols)} columnas identificadas: {cols}. "
                    "Se requieren tres para calcular correctamente."
                )

                continue

            for col in cols:

                valores = df[col].apply(_norm_universidad)

                for v in valores:

                    if pd.isna(v):
                        continue

                    clave = _limpiar_texto(v)

                    if not clave:
                        continue

                    total_menciones += 1

                    if _es_cun(clave):

                        cun_n += 1

                    else:

                        if clave not in mapa:

                            mapa[clave] = {
                                "nombre": v,
                                "n": 0,
                            }

                        mapa[clave]["n"] += 1

        ranking = [(v["nombre"], v["n"]) for v in mapa.values()]

        ranking.sort(
            key=lambda x: x[1],
            reverse=True,
        )

        suma_ranking = sum(n for _, n in ranking)

        if suma_ranking + cun_n != total_menciones:

            st.error(
                "Error en la suma de menciones: "
                "el ranking y las menciones CUN no coinciden "
                "con el total."
            )

        return (
            ranking,
            base,
            cun_n,
            total_menciones,
        )

    ranking_v, base_v, cun_v, menc_v = _calcular_universidades(hojas_v)

    ranking_n, base_n, cun_n, menc_n = _calcular_universidades(hojas_n)

    def _mostrar_ranking(ranking, base, etiqueta, total, cun_total):

        st.markdown(
            f"""
            <div style="
                background:#eaf0f6;
                border-radius:10px;
                padding:0.7rem 1rem;
                margin-bottom:0.7rem;
            ">
                <div style="font-size:0.78rem;color:#475569;">
                    TOTAL DE MENCIONES VÁLIDAS · {etiqueta}
                </div>
                <div style="
                    font-size:1.5rem;
                    font-weight:900;
                    color:#0f2c4c;
                ">
                    {total:,}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander(
            f"📊 Ver ranking completo de universidades ({len(ranking)})",
            expanded=False,
        ):

            if not ranking:

                st.info("No hay universidades para mostrar.")

            else:

                with st.container(height=430):

                    html = (
                        '<div style="display:flex; '
                        'flex-direction:column; gap:0.45rem;">'
                    )

                    for i, (uni, n) in enumerate(ranking):

                        pct = round((n / base) * 100, 1) if base else 0

                        html += (
                            '<div style="display:flex; align-items:center; '
                            "gap:0.6rem; font-size:0.78rem; "
                            "background:#0f2c4c; color:#fff; "
                            'border-radius:10px; padding:0.6rem 0.8rem;">'
                            f'<span style="font-weight:900; color:#94bd0d; '
                            f'min-width:32px;">#{i + 1}</span>'
                            f'<span style="flex:1; overflow:hidden; '
                            f'text-overflow:ellipsis; white-space:nowrap;">'
                            f"{uni}</span>"
                            f'<span style="font-weight:800; color:#94bd0d; '
                            f'min-width:55px; text-align:right;">'
                            f"{n:,}</span>"
                            f'<span style="color:#cbd5e1; font-weight:700; '
                            f'min-width:50px; text-align:right;">'
                            f"{pct}%</span>"
                            "</div>"
                        )

                    html += "</div>"

                    st.markdown(
                        html,
                        unsafe_allow_html=True,
                    )

        suma_ranking = sum(n for _, n in ranking)

        st.caption(
            f"Universidades diferentes de CUN: {suma_ranking:,} "
            f"+ CUN: {cun_total:,} "
            f"= {total:,} menciones."
        )

    col_v, col_n = st.columns(2)

    with col_v:

        st.markdown(
            "<h4 style='color:#0f2c4c; font-weight:800;'>" "🟦 Encuesta Antigua</h4>",
            unsafe_allow_html=True,
        )

        _mostrar_ranking(
            ranking_v,
            base_v,
            "ENCUESTA ANTIGUA",
            menc_v,
            cun_v,
        )

        tarjeta_cun_evocacion(
            cun_v,
            base_v,
            menc_v,
            "Encuesta Antigua",
        )

    with col_n:

        st.markdown(
            "<h4 style='color:#0f2c4c; font-weight:800;'>" "🟩 Encuesta Nueva</h4>",
            unsafe_allow_html=True,
        )

        _mostrar_ranking(
            ranking_n,
            base_n,
            "ENCUESTA NUEVA",
            menc_n,
            cun_n,
        )

        tarjeta_cun_evocacion(
            cun_n,
            base_n,
            menc_n,
            "Encuesta Nueva",
        )

    total_general = menc_v + menc_n
    total_cun = cun_v + cun_n

    st.markdown(
        f"""
        <div style="
            background:#0f2c4c;
            color:white;
            padding:1rem 1.3rem;
            border-radius:12px;
            margin-top:1rem;
        ">
            <div style="font-size:0.85rem; color:#cbd5e1;">
                TOTAL GENERAL DE MENCIONES · ANTIGUA + NUEVA
            </div>
            <div style="font-size:1.8rem; font-weight:900;">
                {total_general:,}
            </div>
            <div style="font-size:0.85rem; color:#94bd0d;">
                Menciones CUN: {total_cun:,}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def expander_universidades_opcion(hojas):

    st.markdown("### Universidades consideradas como opción de estudio")

    grupos = {
        "Encuesta Antigua": ["v_no_conoce", "v_conoce_no_est", "v_estudiantes"],
        "Encuesta Nueva": ["n_no_conoce", "n_conoce_no_est"],
    }

    columnas_por_version = {
        "Encuesta Antigua": "cuales_de_estas_universidades_consideraria_como_opcion_para_estudiar",
        "Encuesta Nueva": "Cuáles_de_estas_universidades_consideraría_como_opción_para_estudiar",
    }

    with st.expander(
        "Universidades consideradas como opción para estudiar", expanded=False
    ):

        for version, nombres_hojas in grupos.items():

            columna = columnas_por_version[version]
            resultados = []

            for nombre_hoja in nombres_hojas:

                # Verificar que la hoja exista
                if nombre_hoja not in hojas:
                    continue

                df = hojas[nombre_hoja]

                # Verificar que exista la columna exacta
                if columna not in df.columns:
                    continue

                # Obtener las respuestas de la columna
                respuestas = df[columna].dropna().astype(str).str.strip()

                # Excluir respuestas vacías
                respuestas = respuestas[respuestas.ne("")]

                # Contar las respuestas
                conteo = respuestas.value_counts()

                for universidad, cantidad in conteo.items():
                    resultados.append(
                        {"Universidad": universidad, "Menciones": cantidad}
                    )

            st.markdown(f"#### {version}")

            if resultados:

                tabla = pd.DataFrame(resultados)

                # Consolidar universidades repetidas entre segmentos
                tabla = (
                    tabla.groupby("Universidad", as_index=False)["Menciones"]
                    .sum()
                    .sort_values("Menciones", ascending=False)
                )

                total = tabla["Menciones"].sum()

                tabla["Porcentaje"] = (tabla["Menciones"] / total * 100).round(1)

                st.metric("Total de menciones", f"{total:,}")

                st.dataframe(tabla, use_container_width=True, hide_index=True)

            else:
                st.info("No hay respuestas disponibles para esta versión.")


def grafica_conocimiento_cun(hojas):

    st.markdown(
        "<h2 style='color:#0f2c4c; font-weight:900; "
        "margin-top:2rem; border-left:6px solid #056734; "
        "padding-left:12px;'>"
        "Conocimiento de marca · CUN</h2>"
        "<p style='color:#64748b; font-weight:600;'>"
        "Distribución de personas que conocen y no conocen la CUN."
        "</p>",
        unsafe_allow_html=True,
    )

    grupos = {
        "Encuesta Antigua": {
            "hojas": ["v_no_conoce", "v_conoce_no_est", "v_estudiantes"],
            "columna": "que_tanto_conoce_la_cun",
            "color": "#056734",
            "badge": "badge-antigua",
        },
        "Encuesta Nueva": {
            "hojas": ["n_no_conoce", "n_conoce_no_est"],
            "columna": "Qué_tanto_conoce_la_CUN_Corporación_Unificada_Nacional_de_Educación_Superior",
            "color": "#94bd0d",
            "badge": "badge-nueva",
        },
    }

    def normalizar(valor):

        valor = (
            unicodedata.normalize("NFKD", str(valor))
            .encode("ascii", "ignore")
            .decode("utf-8")
        )

        return re.sub(r"\s+", " ", valor).strip().lower()

    opciones_conoce = {
        "la conoce bien / ha interactuado con ella",
        "la ha escuchado, pero no sabe mucho",
    }

    resultados = {}

    for version, config in grupos.items():

        conoce = 0
        no_conoce = 0
        sin_respuesta = 0

        for nombre_hoja in config["hojas"]:

            df = hojas.get(nombre_hoja, pd.DataFrame())

            if df.empty:
                continue

            columna = config["columna"]

            if columna not in df.columns:
                continue

            respuestas = df[columna].apply(normalizar)

            conoce += int(respuestas.isin(opciones_conoce).sum())
            no_conoce += int((respuestas == "no la conoce").sum())

            sin_respuesta += int(respuestas.isin(["", "nan", "none", "null"]).sum())

        base = conoce + no_conoce
        resultados[version] = {
            "conoce": conoce,
            "no_conoce": no_conoce,
            "sin_respuesta": sin_respuesta,
            "base": base,
            "color": config["color"],
            "badge": config["badge"],
        }

    col_v, col_n = st.columns(2, gap="large")

    for columna_ui, version in [
        (col_v, "Encuesta Antigua"),
        (col_n, "Encuesta Nueva"),
    ]:

        datos = resultados[version]

        with columna_ui:

            conoce = datos["conoce"]
            no_conoce = datos["no_conoce"]
            base = datos["base"]

            pct_conoce = round(conoce / base * 100, 1) if base else 0
            pct_no_conoce = round(no_conoce / base * 100, 1) if base else 0

            html = (
                '<div class="chart-card grafica">'
                f'<span class="badge-ver {datos["badge"]}">'
                f"{version}</span>"
                "<h3>Conocimiento de la CUN</h3>"
                f'<div class="subtitulo">Base válida: {base:,} personas</div>'
                '<div style="display:flex; justify-content:space-between; '
                'align-items:end; margin:1rem 0 0.35rem;">'
                '<span style="font-size:0.82rem; font-weight:800; '
                'color:#334155;">Conoce la CUN</span>'
                f'<span style="font-size:1.05rem; font-weight:900; '
                f'color:#056734;">{conoce:,} · {pct_conoce}%</span>'
                "</div>"
                '<div style="height:19px; background:#e2e8f0; '
                'border-radius:7px; overflow:hidden;">'
                f'<div style="width:{pct_conoce}%; height:100%; '
                "background:linear-gradient(90deg,#94bd0d,#056734); "
                'border-radius:7px;"></div>'
                "</div>"
                '<div style="display:flex; justify-content:space-between; '
                'align-items:end; margin:1rem 0 0.35rem;">'
                '<span style="font-size:0.82rem; font-weight:800; '
                'color:#334155;">No conoce la CUN</span>'
                f'<span style="font-size:1.05rem; font-weight:900; '
                f'color:#0f2c4c;">{no_conoce:,} · {pct_no_conoce}%</span>'
                "</div>"
                '<div style="height:19px; background:#e2e8f0; '
                'border-radius:7px; overflow:hidden;">'
                f'<div style="width:{pct_no_conoce}%; height:100%; '
                'background:#0f2c4c; border-radius:7px;"></div>'
                "</div>"
                '<div style="display:flex; justify-content:space-between; '
                "margin-top:1.2rem; padding-top:0.8rem; "
                'border-top:1px solid #e2e8f0;">'
                '<span style="font-size:0.75rem; color:#64748b;">'
                "Sin respuesta</span>"
                f'<strong style="color:#64748b;">'
                f'{datos["sin_respuesta"]:,}</strong>'
                "</div>"
                "</div>"
            )

            st.markdown(html, unsafe_allow_html=True)


# ============================================================
# 15. FUNCIÓN PRINCIPAL
# ============================================================


def main():

    ciudad_sel, hojas = render_sidebar()

    # --------------------------------------------------------
    # ENCABEZADO
    # --------------------------------------------------------

    st.markdown(
        f"<h1 style='color:#0f2c4c; font-weight:900; "
        f"margin-bottom:0.2rem;'>"
        f"Percepción de Marca CUN</h1>"
        f"<p style='color:#64748b; font-weight:600; "
        f"margin-bottom:1.2rem;'>"
        f"Ciudad: {ciudad_sel}</p>",
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------
    # PARTICIPACIÓN POR VERSIÓN Y SEGMENTO
    # --------------------------------------------------------

    st.markdown(
        "<h3 style='color:#0f2c4c; font-weight:800;'>"
        "Participación por versión y segmento</h3>",
        unsafe_allow_html=True,
    )

    cols = st.columns(5)

    for i, (nombre, meta) in enumerate(HOJAS.items()):

        with cols[i]:

            tarjeta_participacion(
                hojas.get(nombre, pd.DataFrame()),
                meta,
            )

    # --------------------------------------------------------
    # DEMOGRÁFICO: EDAD Y GÉNERO
    # --------------------------------------------------------

    st.markdown(
        "<h2 style='color:#0f2c4c; font-weight:900; "
        "margin-top:1.5rem; border-left:6px solid #056734; "
        "padding-left:12px;'>Demográfico</h2>",
        unsafe_allow_html=True,
    )

    st.markdown("## 🟦 Encuesta Antigua")

    cols_v = st.columns(3)

    for i, h in enumerate(
        [
            "v_no_conoce",
            "v_conoce_no_est",
            "v_estudiantes",
        ]
    ):

        with cols_v[i]:

            grafica_edad_genero(
                hojas.get(h, pd.DataFrame()),
                HOJAS[h],
            )

    st.write("")

    st.markdown("## 🟩 Encuesta Nueva")

    cols_n = st.columns(2)

    for i, h in enumerate(
        [
            "n_no_conoce",
            "n_conoce_no_est",
        ]
    ):

        with cols_n[i]:

            grafica_edad_genero(
                hojas.get(h, pd.DataFrame()),
                HOJAS[h],
            )

    # --------------------------------------------------------
    # ESTRATO × EDAD
    # --------------------------------------------------------

    st.markdown(
        "<h2 style='color:#0f2c4c; font-weight:900; "
        "margin-top:1.5rem; border-left:6px solid #056734; "
        "padding-left:12px;'>Estrato × Edad</h2>",
        unsafe_allow_html=True,
    )

    st.markdown("## 🟦 Encuesta Antigua")

    cols_v2 = st.columns(3)

    for i, h in enumerate(
        [
            "v_no_conoce",
            "v_conoce_no_est",
            "v_estudiantes",
        ]
    ):

        with cols_v2[i]:

            grafica_estrato_edad(
                hojas.get(h, pd.DataFrame()),
                HOJAS[h],
            )

    st.write("")

    st.markdown("## 🟩 Encuesta Nueva")

    cols_n2 = st.columns(2)

    for i, h in enumerate(
        [
            "n_no_conoce",
            "n_conoce_no_est",
        ]
    ):

        with cols_n2[i]:

            grafica_estrato_edad(
                hojas.get(h, pd.DataFrame()),
                HOJAS[h],
            )

    # --------------------------------------------------------
    # NIVEL EDUCATIVO
    # --------------------------------------------------------

    st.markdown(
        "<h2 style='color:#0f2c4c; font-weight:900; "
        "margin-top:1.5rem; border-left:6px solid #056734; "
        "padding-left:12px;'>Nivel Educativo</h2>",
        unsafe_allow_html=True,
    )

    st.markdown("## 🟦 Encuesta Antigua")

    cols_v3 = st.columns(3)

    for i, h in enumerate(
        [
            "v_no_conoce",
            "v_conoce_no_est",
            "v_estudiantes",
        ]
    ):

        with cols_v3[i]:

            grafica_nivel_educativo(
                hojas.get(h, pd.DataFrame()),
                HOJAS[h],
            )

    st.write("")

    st.markdown("## 🟩 Encuesta Nueva")

    cols_n3 = st.columns(2)

    for i, h in enumerate(
        [
            "n_no_conoce",
            "n_conoce_no_est",
        ]
    ):

        with cols_n3[i]:

            grafica_nivel_educativo(
                hojas.get(h, pd.DataFrame()),
                HOJAS[h],
            )

    # --------------------------------------------------------
    # OCUPACIÓN PRINCIPAL
    # --------------------------------------------------------

    st.markdown(
        "<h2 style='color:#0f2c4c; font-weight:900; "
        "margin-top:1.5rem; border-left:6px solid #056734; "
        "padding-left:12px;'>Ocupación Principal</h2>",
        unsafe_allow_html=True,
    )

    # --------------------------------------------------------
    # ENCUESTA NUEVA
    # Consolida los dos DataFrames en una sola gráfica.
    # --------------------------------------------------------

    st.markdown("## 🟩 Encuesta Nueva")

    grafica_ocupacion_nueva(hojas)

    # --------------------------------------------------------
    # NOTORIEDAD: TOP OF MIND
    # --------------------------------------------------------

    grafica_top_of_mind(hojas)

    # --------------------------------------------------------
    # RECORDACIÓN ESPONTÁNEA: TRES UNIVERSIDADES
    # --------------------------------------------------------

    tres_universidades(hojas)

    expander_universidades_opcion(hojas)

    grafica_conocimiento_cun(hojas)


# ============================================================
# 16. EJECUCIÓN DEL DASHBOARD
# ============================================================

if __name__ == "__main__":
    main()
