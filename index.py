import streamlit as st

# ============================================================
# CONFIGURACIÓN
# ============================================================
st.set_page_config(
    page_title="Percepción de Marca CUN",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# CSS (replica tu portada + oculta sidebar + animaciones)
# ============================================================
st.markdown(
    """
<style>
    [data-testid="stSidebar"] { display: none !important; }
    [data-testid="stSidebarNav"] { display: none !important; }
    [data-testid="stHeader"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }

    .stApp { background-color: #0f172a; color: #ffffff; }
    .block-container { padding: 2rem 3rem 4rem !important; max-width: 100% !important; }

    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(35px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-18px); }
        100% { transform: translateY(0px); }
    }
    @keyframes pulse {
        0% { transform: scale(1); opacity: 0.6; }
        50% { transform: scale(1.06); opacity: 1; }
        100% { transform: scale(1); opacity: 0.6; }
    }
    @keyframes gradientMove {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    .animate-fadeUp { animation: fadeInUp 0.8s ease forwards; }
    .animate-float { animation: float 3.5s ease-in-out infinite; }
    .animate-pulse { animation: pulse 2.2s ease-in-out infinite; }
    .delay-1 { animation-delay: 0.15s; opacity: 0; }
    .delay-2 { animation-delay: 0.30s; opacity: 0; }
    .delay-3 { animation-delay: 0.45s; opacity: 0; }
    .delay-4 { animation-delay: 0.60s; opacity: 0; }

    .hero {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 3rem;
        padding: 2.5rem 0 2rem;
        min-height: 70vh;
    }
    .hero-text { flex: 1.2; }
    .hero-text .badge {
        display: inline-block;
        background: rgba(34, 197, 94, 0.12);
        color: #22c55e;
        padding: 0.45rem 1.4rem;
        border-radius: 30px;
        font-size: 0.85rem;
        font-weight: 700;
        border: 1px solid rgba(34, 197, 94, 0.25);
        margin-bottom: 1.5rem;
        letter-spacing: 1.2px;
        text-transform: uppercase;
    }
    .hero-text h1 {
        font-size: 4rem;
        font-weight: 900;
        line-height: 1.1;
        margin-bottom: 1.2rem;
        letter-spacing: -1px;
        color: #ffffff;
    }
    .hero-text h1 .highlight {
        background: linear-gradient(135deg, #22c55e, #166534, #22c55e);
        background-size: 200% 200%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        animation: gradientMove 4s ease infinite;
    }
    .hero-text p {
        font-size: 1.18rem;
        color: #94a3b8;
        line-height: 1.8;
        max-width: 620px;
        margin-bottom: 2.2rem;
    }

    .hero-visual {
        flex: 0.8;
        display: flex;
        justify-content: center;
        align-items: center;
        position: relative;
        min-height: 360px;
    }
    .hero-shapes {
        position: relative;
        width: 340px;
        height: 340px;
    }
    .hero-shapes .box {
        width: 130px; height: 130px;
        background: linear-gradient(135deg, #22c55e, #166534);
        border-radius: 24px;
        position: absolute;
        top: 20px; left: 30px;
        transform: rotate(15deg);
        box-shadow: 0 20px 50px rgba(34, 197, 94, 0.25);
    }
    .hero-shapes .circle {
        width: 110px; height: 110px;
        background: linear-gradient(135deg, #166534, #0f172a);
        border: 2px solid #22c55e;
        border-radius: 50%;
        position: absolute;
        bottom: 30px; right: 20px;
        box-shadow: 0 20px 50px rgba(34, 197, 94, 0.15);
    }
    .hero-shapes .triangle {
        width: 90px; height: 90px;
        background: linear-gradient(135deg, #38bdf8, #0284c7);
        clip-path: polygon(50% 0%, 0% 100%, 100% 100%);
        position: absolute;
        top: 60px; right: 20px;
        opacity: 0.85;
    }
    .hero-shapes .leaf {
        width: 80px; height: 80px;
        background: linear-gradient(135deg, #4ade80, #16a34a);
        border-radius: 0 50% 0 50%;
        position: absolute;
        bottom: 20px; left: 20px;
        transform: rotate(-20deg);
        opacity: 0.85;
    }
    .hero-shapes .heart {
        width: 60px; height: 60px;
        background: #22c55e;
        border-radius: 50%;
        position: absolute;
        top: 120px; left: 120px;
        opacity: 0.7;
    }
    .hero-shapes .moon {
        width: 70px; height: 70px;
        background: #facc15;
        border-radius: 50%;
        position: absolute;
        top: 10px; right: 90px;
        opacity: 0.85;
        box-shadow: inset -18px -10px 0 0 #0f172a;
    }

    .stats {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1.8rem;
        padding: 2.2rem 0;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        margin-top: 1rem;
    }
    .stat-item {
        text-align: center;
        background: rgba(255, 255, 255, 0.02);
        padding: 1.6rem 1rem;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        transition: all 0.3s ease;
    }
    .stat-item:hover {
        transform: translateY(-5px);
        background: rgba(255, 255, 255, 0.04);
        border-color: rgba(34, 197, 94, 0.25);
    }
    .stat-item .number {
        font-size: 2.8rem;
        font-weight: 900;
        color: #22c55e;
        line-height: 1;
    }
    .stat-item .label {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-top: 0.6rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .pilar-card {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem;
        transition: all 0.3s ease;
        height: 100%;
    }
    .pilar-card:hover {
        transform: translateY(-6px);
        border-color: rgba(34, 197, 94, 0.3);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }
    .pilar-card h3 {
        color: #f8fafc;
        font-size: 1.1rem;
        font-weight: 800;
        margin: 0.4rem 0 0.5rem;
    }
    .pilar-card p {
        color: #94a3b8;
        font-size: 0.9rem;
        line-height: 1.5;
        margin: 0;
    }

    .about-card {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 2rem;
        margin-top: 2rem;
    }
    .about-card h3 {
        color: #22c55e;
        font-size: 1.35rem;
        font-weight: 800;
        margin-bottom: 0.8rem;
    }
    .about-card p {
        color: #94a3b8;
        font-size: 1rem;
        line-height: 1.65;
        margin: 0;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ============================================================
# HERO
# ============================================================
st.markdown(
    """
<section class="hero">
    <div class="hero-text animate-fadeUp delay-1">
        <span class="badge">📈 Estudio 2026</span>
        <h1>Percepción de<br><span class="highlight">Marca CUN</span></h1>
        <p>Investigación profunda sobre cómo las personas perciben la Corporación Unificada Nacional de Educación Superior en las 14 ciudades priorizadas.</p>
    </div>
    <div class="hero-visual animate-fadeUp delay-2">
        <div class="hero-shapes">
            <div class="box animate-float"></div>
            <div class="circle animate-float"></div>
            <div class="triangle animate-float"></div>
            <div class="leaf animate-float"></div>
            <div class="heart animate-pulse"></div>
            <div class="moon animate-float"></div>
        </div>
    </div>
</section>
""",
    unsafe_allow_html=True,
)

# Botón verde centrado que redirige a pages/resultados.py
_, btn_col, _ = st.columns([1, 1.2, 1])
with btn_col:
    st.markdown(
        """
    <style>
        div[data-testid="stButton"] button[kind="primary"] {
            background: linear-gradient(135deg, #22c55e, #166534) !important;
            color: #ffffff !important;
            border: none !important;
            font-weight: 800 !important;
            border-radius: 30px !important;
            padding: 1rem 2rem !important;
            font-size: 1rem !important;
            box-shadow: 0 6px 25px rgba(34, 197, 94, 0.3) !important;
            transition: all 0.3s ease !important;
            width: 100%;
        }
        div[data-testid="stButton"] button[kind="primary"]:hover {
            transform: translateY(-3px) !important;
            box-shadow: 0 10px 35px rgba(34, 197, 94, 0.5) !important;
        }
    </style>
    """,
        unsafe_allow_html=True,
    )
    if st.button("📊 Ver Resultados", type="primary", use_container_width=True):
        st.switch_page("pages/resultados.py")

# ============================================================
# STATS (fijas, sin Excel)
# ============================================================
st.markdown(
    """
<div class="stats animate-fadeUp delay-3">
    <div class="stat-item">
        <div class="number">14</div>
        <div class="label">Ciudades Priorizadas</div>
    </div>
    <div class="stat-item">
        <div class="number">5.600</div>
        <div class="label">Encuestas Aplicadas</div>
    </div>
    <div class="stat-item">
        <div class="number">4</div>
        <div class="label">Pilares de Marca</div>
    </div>
    <div class="stat-item">
        <div class="number">2</div>
        <div class="label">Versiones Encuesta</div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

# ============================================================
# SOBRE EL ESTUDIO
# ============================================================
st.markdown(
    """
<div class="about-card animate-fadeUp delay-4">
    <h3>💡 ¿Qué mide este estudio?</h3>
    <p>El <strong style="color:#ffffff;">capital de marca (Brand Equity)</strong> de la CUN a partir de la percepción de estudiantes, conocedores y no conocedores, siguiendo el modelo de <strong style="color:#ffffff;">Aaker (1991)</strong>. El tablero compara la <strong style="color:#ffffff;">encuesta vieja (V)</strong> y la <strong style="color:#ffffff;">encuesta nueva (N)</strong> por ciudad, en cuatro pilares: Notoriedad, Percepción de Atributos, Reputación y Conversión, y Posicionamiento.</p>
</div>
""",
    unsafe_allow_html=True,
)

# ============================================================
# LOS 4 PILARES
# ============================================================
st.markdown(
    "<h2 style='color:#ffffff; font-weight:800; margin-top:2.5rem;'>Los 4 pilares del estudio</h2>",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div style="display:grid; grid-template-columns:1fr 1fr; gap:1.5rem; margin-top:1rem;">
    <div class="pilar-card" style="border-top:4px solid #22c55e;">
        <span style="color:#4ade80; font-weight:800; font-size:0.72rem; text-transform:uppercase; letter-spacing:1.5px;">Pilar 1</span>
        <h3>Notoriedad y Recordación</h3>
        <p>Keller (1993) — Top of Mind y reconocimiento de marca.</p>
    </div>
    <div class="pilar-card" style="border-top:4px solid #38bdf8;">
        <span style="color:#38bdf8; font-weight:800; font-size:0.72rem; text-transform:uppercase; letter-spacing:1.5px;">Pilar 2</span>
        <h3>Percepción de Atributos</h3>
        <p>Zeithaml (1988) — Calidad, precio, flexibilidad e innovación.</p>
    </div>
    <div class="pilar-card" style="border-top:4px solid #f59318;">
        <span style="color:#ffb547; font-weight:800; font-size:0.72rem; text-transform:uppercase; letter-spacing:1.5px;">Pilar 3</span>
        <h3>Reputación y Conversión</h3>
        <p>Reichheld (2003) — NPS y lealtad.</p>
    </div>
    <div class="pilar-card" style="border-top:4px solid #eab308;">
        <span style="color:#fde047; font-weight:800; font-size:0.72rem; text-transform:uppercase; letter-spacing:1.5px;">Pilar 4</span>
        <h3>Posicionamiento y Diferenciación</h3>
        <p>Kotler &amp; Keller (2012) — Ventajas competitivas.</p>
    </div>
</div>
""",
    unsafe_allow_html=True,
)
