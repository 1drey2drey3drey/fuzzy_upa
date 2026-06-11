"""
=============================================================================
FUZZYTRIAGE UPA — DASHBOARD INTERATIVO
=============================================================================
Disciplina : Inteligência Artificial e Computacional (0700M8)
Professor  : Daniel Leal Souza | Semestre: 01/2026
Modalidade : Opção B — Produto de Mercado (Mamdani)
=============================================================================
Execução:
    streamlit run dashboard.py
=============================================================================
"""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="FuzzyTriage UPA",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# CSS CUSTOMIZADO
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@300;400;500;600;700&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background-color: #0A0E1A;
    color: #E2E8F0;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background-color: #0F1423 !important;
    border-right: 1px solid #1E2D40;
}
[data-testid="stSidebar"] * {
    color: #CBD5E1 !important;
}
[data-testid="stSidebar"] .stSlider > label {
    font-weight: 600;
    font-size: 0.85rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94A3B8 !important;
}

/* ── Títulos ── */
h1 { font-family: 'DM Serif Display', serif !important; color: #F1F5F9 !important; }
h2 { font-family: 'Inter', sans-serif !important; font-weight: 600 !important; color: #CBD5E1 !important; letter-spacing: -0.01em; }
h3 { font-family: 'Inter', sans-serif !important; font-weight: 500 !important; color: #94A3B8 !important; }

/* ── Cards de métrica ── */
.metric-card {
    background: #111827;
    border: 1px solid #1E2D40;
    border-radius: 12px;
    padding: 20px 24px;
    text-align: center;
}
.metric-label {
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #64748B;
    margin-bottom: 6px;
}
.metric-value {
    font-size: 2rem;
    font-weight: 700;
    line-height: 1;
    color: #F1F5F9;
}
.metric-unit {
    font-size: 0.8rem;
    color: #64748B;
    margin-top: 4px;
}

/* ── Card de resultado ── */
.result-card {
    background: #111827;
    border-radius: 16px;
    padding: 32px;
    text-align: center;
    border: 1px solid #1E2D40;
}
.result-score {
    font-family: 'DM Serif Display', serif;
    font-size: 5rem;
    line-height: 1;
    margin: 8px 0;
}
.result-label {
    font-size: 1.4rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    margin-top: 8px;
}
.result-sublabel {
    font-size: 0.8rem;
    color: #64748B;
    margin-top: 6px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

/* ── Badge de pertinência ── */
.mf-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    margin: 2px;
}

/* ── Tabs ── */
[data-testid="stTabs"] button {
    color: #64748B !important;
    font-size: 0.85rem;
    font-weight: 500;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #E2E8F0 !important;
    border-bottom-color: #3B82F6 !important;
}

/* ── Header bar ── */
.top-bar {
    background: linear-gradient(90deg, #0F1423 0%, #111827 100%);
    border-bottom: 1px solid #1E2D40;
    padding: 16px 0 12px 0;
    margin-bottom: 24px;
}

/* ── Divider ── */
hr { border-color: #1E2D40 !important; }

/* ── Info box ── */
.info-box {
    background: #0F1E32;
    border-left: 3px solid #3B82F6;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    font-size: 0.82rem;
    color: #94A3B8;
    margin: 8px 0;
}

/* ── Regras ativadas ── */
.rule-row {
    background: #111827;
    border: 1px solid #1E2D40;
    border-radius: 8px;
    padding: 10px 14px;
    margin: 4px 0;
    font-size: 0.78rem;
    color: #CBD5E1;
    font-family: 'Inter', monospace;
}
.rule-active {
    border-left: 3px solid #3B82F6;
    background: #0F1E32;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# MOTOR FUZZY (cache para não recomputar a cada slider)
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_resource
def build_fuzzy_system():
    fc   = ctrl.Antecedent(np.linspace(30,  200, 1000), 'freq_cardiaca')
    dor  = ctrl.Antecedent(np.linspace( 0,   10, 1000), 'dor')
    spo2 = ctrl.Antecedent(np.linspace(70,  100, 1000), 'spo2')
    prio = ctrl.Consequent(np.linspace( 0,  100, 1000), 'prioridade',
                           defuzzify_method='centroid')

    # Frequência Cardíaca
    fc['bradicardia']       = fuzz.trapmf(fc.universe, [30,  30,  45,  60])
    fc['normal']            = fuzz.trimf( fc.universe, [50,  75, 100])
    fc['taquicardia_leve']  = fuzz.trimf( fc.universe, [90, 115, 140])
    fc['taquicardia_grave'] = fuzz.trapmf(fc.universe, [130, 155, 200, 200])

    # Dor
    dor['ausente']      = fuzz.trapmf(dor.universe, [0, 0, 1,  2])
    dor['leve']         = fuzz.trimf( dor.universe, [1, 3,  5])
    dor['moderada']     = fuzz.trimf( dor.universe, [4, 5,  7])
    dor['intensa']      = fuzz.trimf( dor.universe, [6, 7,  9])
    dor['insuportavel'] = fuzz.trapmf(dor.universe, [8, 9, 10, 10])

    # SpO₂
    spo2['hipoxemia_severa'] = fuzz.trapmf(spo2.universe, [70, 70, 80, 85])
    spo2['hipoxemia_grave']  = fuzz.trimf( spo2.universe, [82, 87, 92])
    spo2['hipoxemia_leve']   = fuzz.trimf( spo2.universe, [89, 93, 96])
    spo2['normal']           = fuzz.trapmf(spo2.universe, [94, 97, 100, 100])

    # Prioridade
    prio['nao_urgente']   = fuzz.trimf( prio.universe, [ 0, 10, 25])
    prio['pouco_urgente'] = fuzz.trimf( prio.universe, [15, 30, 45])
    prio['urgente']       = fuzz.trimf( prio.universe, [35, 50, 65])
    prio['muito_urgente'] = fuzz.trimf( prio.universe, [55, 70, 82])
    prio['emergencia']    = fuzz.trapmf(prio.universe, [75, 88, 100, 100])

    regras = [
        ctrl.Rule(spo2['hipoxemia_severa'],                                       prio['emergencia']),
        ctrl.Rule(spo2['hipoxemia_grave']  & dor['insuportavel'],                 prio['emergencia']),
        ctrl.Rule(spo2['hipoxemia_grave']  & fc['taquicardia_grave'],             prio['emergencia']),
        ctrl.Rule(spo2['hipoxemia_grave']  & dor['intensa'],                      prio['muito_urgente']),
        ctrl.Rule(fc['taquicardia_grave']  & dor['intensa'],                      prio['muito_urgente']),
        ctrl.Rule(fc['bradicardia']        & spo2['hipoxemia_leve'],              prio['muito_urgente']),
        ctrl.Rule(fc['taquicardia_grave']  & spo2['hipoxemia_leve'],              prio['muito_urgente']),
        ctrl.Rule(spo2['hipoxemia_leve']   & dor['moderada'],                     prio['urgente']),
        ctrl.Rule(fc['taquicardia_leve']   & dor['intensa'],                      prio['urgente']),
        ctrl.Rule(fc['bradicardia']        & dor['moderada'],                     prio['urgente']),
        ctrl.Rule(dor['insuportavel']      & spo2['normal'],                      prio['urgente']),
        ctrl.Rule(fc['normal']             & dor['moderada']  & spo2['normal'],   prio['pouco_urgente']),
        ctrl.Rule(fc['taquicardia_leve']   & dor['leve']      & spo2['normal'],   prio['pouco_urgente']),
        ctrl.Rule(fc['normal']             & dor['leve']       & spo2['normal'],  prio['nao_urgente']),
        ctrl.Rule(fc['normal']             & dor['ausente']    & spo2['normal'],  prio['nao_urgente']),
        ctrl.Rule(fc['taquicardia_grave']  & dor['ausente']   & spo2['normal'],  prio['urgente']),
        ctrl.Rule(fc['taquicardia_grave']  & dor['leve']      & spo2['normal'],  prio['urgente']),
        ctrl.Rule(fc['taquicardia_grave']  & dor['moderada']  & spo2['normal'],  prio['muito_urgente']),   
    ]

    sistema = ctrl.ControlSystem(regras)
    sim     = ctrl.ControlSystemSimulation(sistema)
    return fc, dor, spo2, prio, sim


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
MANCHESTER = {
    "EMERGÊNCIA":     {"cor": "#DC2626", "emoji": "🔴", "tempo": "Imediato"},
    "MUITO URGENTE":  {"cor": "#EA580C", "emoji": "🟠", "tempo": "≤ 10 min"},
    "URGENTE":        {"cor": "#CA8A04", "emoji": "🟡", "tempo": "≤ 30 min"},
    "POUCO URGENTE":  {"cor": "#16A34A", "emoji": "🟢", "tempo": "≤ 120 min"},
    "NÃO URGENTE":    {"cor": "#0369A1", "emoji": "🔵", "tempo": "≤ 240 min"},
}

REGRAS_TEXTO = [
    ("R1",  "SpO₂ é Hipoxemia Severa",                                               "Emergência"),
    ("R2",  "SpO₂ é Hipoxemia Grave  E  Dor é Insuportável",                         "Emergência"),
    ("R3",  "SpO₂ é Hipoxemia Grave  E  FC é Taquicardia Grave",                     "Emergência"),
    ("R4",  "SpO₂ é Hipoxemia Grave  E  Dor é Intensa",                              "Muito Urgente"),
    ("R5",  "FC é Taquicardia Grave  E  Dor é Intensa",                              "Muito Urgente"),
    ("R6",  "FC é Bradicardia  E  SpO₂ é Hipoxemia Leve",                            "Muito Urgente"),
    ("R7",  "FC é Taquicardia Grave  E  SpO₂ é Hipoxemia Leve",                      "Muito Urgente"),
    ("R8",  "SpO₂ é Hipoxemia Leve  E  Dor é Moderada",                              "Urgente"),
    ("R9",  "FC é Taquicardia Leve  E  Dor é Intensa",                               "Urgente"),
    ("R10", "FC é Bradicardia  E  Dor é Moderada",                                   "Urgente"),
    ("R11", "Dor é Insuportável  E  SpO₂ é Normal",                                  "Urgente"),
    ("R12", "FC é Normal  E  Dor é Moderada  E  SpO₂ é Normal",                      "Pouco Urgente"),
    ("R13", "FC é Taquicardia Leve  E  Dor é Leve  E  SpO₂ é Normal",               "Pouco Urgente"),
    ("R14", "FC é Normal  E  Dor é Leve  E  SpO₂ é Normal",                          "Não Urgente"),
    ("R15", "FC é Normal  E  Dor é Ausente  E  SpO₂ é Normal",                       "Não Urgente"),
    ("R16", "FC é Taquicardia Grave  E  Dor é Ausente  E  SpO₂ é Normal",            "Urgente"),
    ("R17", "FC é Taquicardia Grave  E  Dor é Leve  E  SpO₂ é Normal",               "Urgente"),
    ("R18", "FC é Taquicardia Grave  E  Dor é Moderada  E  SpO₂ é Normal",           "Muito Urgente"),
]
CENARIOS = [
    {"id": "T1", "fc":  78, "dor": 1.0, "spo2": 98, "desc": "Cefaleia leve — sinais normais"},
    {"id": "T2", "fc":  85, "dor": 5.0, "spo2": 97, "desc": "Dor moderada, FC normal"},
    {"id": "T3", "fc": 112, "dor": 7.0, "spo2": 92, "desc": "Taquicardia leve + hipoxemia leve"},
    {"id": "T4", "fc": 158, "dor": 8.5, "spo2": 88, "desc": "Colapso cardiovascular"},
    {"id": "T5", "fc":  45, "dor": 4.0, "spo2": 91, "desc": "Bradicardia + hipoxemia (fronteiriço)"},
    {"id": "T6", "fc": 100, "dor": 9.5, "spo2": 99, "desc": "Dor insuportável isolada (conflito)"},
]


def classificar(score: float):
    if   score >= 75: return "EMERGÊNCIA"
    elif score >= 55: return "MUITO URGENTE"
    elif score >= 35: return "URGENTE"
    elif score >= 15: return "POUCO URGENTE"
    else:             return "NÃO URGENTE"


def inferir(sim, fc_val, dor_val, spo2_val):
    try:
        sim.input['freq_cardiaca'] = np.clip(fc_val,   30,  200)
        sim.input['dor']           = np.clip(dor_val,   0,   10)
        sim.input['spo2']          = np.clip(spo2_val, 70,  100)
        sim.compute()
        return float(sim.output['prioridade'])
    except (ValueError, KeyError):
        # Fallback: estimativa baseada nos inputs quando nenhuma regra ativa
        score = 0.0
        if fc_val > 140:
            score = max(score, 55.0)
        if fc_val < 50:
            score = max(score, 55.0)
        if spo2_val < 85:
            score = max(score, 85.0)
        elif spo2_val < 90:
            score = max(score, 65.0)
        if dor_val >= 8:
            score = max(score, 65.0)
        return score if score > 0 else 20.0


def grau_pertinencia(universo, mf, valor):
    return float(fuzz.interp_membership(universo, mf, valor))


# ─────────────────────────────────────────────────────────────────────────────
# GAUGE SVG
# ─────────────────────────────────────────────────────────────────────────────
def gauge_svg(score: float, cor: str) -> str:
    angle = -180 + (score / 100) * 180
    r = 80
    cx, cy = 110, 105

    def arc_path(start_deg, end_deg, r_val=r, cx_val=cx, cy_val=cy):
        s = np.radians(start_deg)
        e = np.radians(end_deg)
        x1 = cx_val + r_val * np.cos(s)
        y1 = cy_val + r_val * np.sin(s)
        x2 = cx_val + r_val * np.cos(e)
        y2 = cy_val + r_val * np.sin(e)
        laf = 1 if abs(end_deg - start_deg) > 180 else 0
        return f"M {x1:.1f} {y1:.1f} A {r_val} {r_val} 0 {laf} 1 {x2:.1f} {y2:.1f}"

    segs = [
        (0,   15,  "#0369A1"),
        (15,  35,  "#16A34A"),
        (35,  55,  "#CA8A04"),
        (55,  75,  "#EA580C"),
        (75, 100,  "#DC2626"),
    ]

    paths = ""
    for s_start, s_end, s_cor in segs:
        a_start = -180 + (s_start / 100) * 180
        a_end   = -180 + (s_end   / 100) * 180
        paths += f'<path d="{arc_path(a_start, a_end)}" stroke="{s_cor}" stroke-width="14" fill="none" stroke-linecap="butt" opacity="0.8"/>\n'

    needle_angle = np.radians(angle)
    nx = cx + (r - 6) * np.cos(needle_angle)
    ny = cy + (r - 6) * np.sin(needle_angle)

    track  = arc_path(-180, 0)
    cx_s   = str(cx)
    cy_s   = str(cy)
    nx_s   = f"{nx:.1f}"
    ny_s   = f"{ny:.1f}"
    score_s = f"{score:.1f}"

    svg = (
        '<svg viewBox="0 0 220 120" xmlns="http://www.w3.org/2000/svg" '
        'style="width:100%;max-width:320px;margin:auto;display:block;">'
        f'<path d="{track}" stroke="#1E2D40" stroke-width="16" fill="none" stroke-linecap="butt"/>'
        + paths +
        f'<line x1="{cx_s}" y1="{cy_s}" x2="{nx_s}" y2="{ny_s}" '
        f'stroke="{cor}" stroke-width="3" stroke-linecap="round"/>'
        f'<circle cx="{cx_s}" cy="{cy_s}" r="5" fill="{cor}"/>'
        f'<circle cx="{cx_s}" cy="{cy_s}" r="2.5" fill="#0A0E1A"/>'
        f'<text x="{cx_s}" y="85" text-anchor="middle" '
        f'font-family="DM Serif Display, serif" font-size="26" fill="{cor}" font-weight="bold">'
        f'{score_s}</text>'
        f'<text x="{cx_s}" y="99" text-anchor="middle" '
        'font-family="Inter, sans-serif" font-size="7" fill="#64748B" letter-spacing="1">'
        'ÍNDICE DE PRIORIDADE</text>'
        f'<text x="14" y="115" font-family="Inter,sans-serif" font-size="7" fill="#0369A1">0</text>'
        f'<text x="195" y="115" font-family="Inter,sans-serif" font-size="7" fill="#DC2626">100</text>'
        '</svg>'
    )
    return svg


# ─────────────────────────────────────────────────────────────────────────────
# PLOTLY: Funções de Pertinência
# ─────────────────────────────────────────────────────────────────────────────
def fig_pertinencias(fc_obj, dor_obj, spo2_obj, prio_obj, fc_val, dor_val, spo2_val):
    BG   = "#111827"
    GRID = "#1E2D40"

    paletas = {
        "fc":   ["#60A5FA","#34D399","#FBBF24","#F87171"],
        "dor":  ["#94A3B8","#60A5FA","#FBBF24","#F97316","#EF4444"],
        "spo2": ["#EF4444","#F97316","#FBBF24","#34D399"],
        "prio": ["#0369A1","#16A34A","#CA8A04","#EA580C","#DC2626"],
    }

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=["Frequência Cardíaca (bpm)", "Nível de Dor (END 0–10)",
                        "Saturação SpO₂ (%)",         "Prioridade — Saída"],
        vertical_spacing=0.16, horizontal_spacing=0.1,
    )

    configs = [
        (fc_obj,   ["bradicardia","normal","taquicardia_leve","taquicardia_grave"], "fc",   fc_val,   1, 1),
        (dor_obj,  ["ausente","leve","moderada","intensa","insuportavel"],          "dor",  dor_val,  1, 2),
        (spo2_obj, ["hipoxemia_severa","hipoxemia_grave","hipoxemia_leve","normal"],"spo2", spo2_val, 2, 1),
        (prio_obj, ["nao_urgente","pouco_urgente","urgente","muito_urgente","emergencia"], "prio", None, 2, 2),
    ]

    for var_obj, termos, key, val, row, col in configs:
        pal = paletas[key]
        for i, termo in enumerate(termos):
            mf = var_obj[termo].mf
            fig.add_trace(go.Scatter(
                x=var_obj.universe, y=mf,
                mode='lines', name=termo.replace("_"," ").title(),
                line=dict(color=pal[i % len(pal)], width=2),
                fill='tozeroy', fillcolor=f"rgba({int(pal[i % len(pal)][1:3], 16)}, {int(pal[i % len(pal)][3:5], 16)}, {int(pal[i % len(pal)][5:7], 16)}, 0.08)",
                legendgroup=key, showlegend=False,
                hovertemplate=f"<b>{termo.replace('_',' ').title()}</b><br>x=%{{x:.1f}}<br>μ=%{{y:.3f}}<extra></extra>",
            ), row=row, col=col)
        # Linha vertical do valor atual
        if val is not None:
            fig.add_vline(x=val, line_color="#F1F5F9", line_width=1.5, line_dash="dash",
                          row=row, col=col)

    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor=BG,
        font=dict(family="Inter", color="#CBD5E1", size=11),
        margin=dict(t=50, b=20, l=20, r=20),
        height=420,
    )
    for ann in fig.layout.annotations:
        ann.font.color = "#94A3B8"
        ann.font.size  = 11

    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, tickfont=dict(size=9))
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, tickfont=dict(size=9),
                     range=[-0.05, 1.12])
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# PLOTLY: Superfície de Controle
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_data
def compute_surface(_sim):
    fc_r  = np.linspace(30,  200, 30)
    dor_r = np.linspace( 0,   10, 30)
    Z = np.zeros((len(dor_r), len(fc_r)))
    for i, d in enumerate(dor_r):
        for j, f in enumerate(fc_r):
            try:
                _sim.input['freq_cardiaca'] = f
                _sim.input['dor']           = d
                _sim.input['spo2']          = 96.0
                _sim.compute()
                Z[i, j] = float(_sim.output['prioridade'])
            except Exception:
                Z[i, j] = np.nan
    return fc_r, dor_r, Z


def fig_superficie(sim):
    fc_r, dor_r, Z = compute_surface(sim)
    fig = go.Figure(go.Surface(
        z=Z, x=fc_r, y=dor_r,
        colorscale=[
            [0.00, "#0369A1"], [0.15, "#16A34A"],
            [0.35, "#CA8A04"], [0.55, "#EA580C"],
            [0.75, "#DC2626"], [1.00, "#7F1D1D"],
        ],
        opacity=0.92,
        contours=dict(
            z=dict(show=True, usecolormap=True, highlightcolor="#F1F5F9", project_z=False),
        ),
        hovertemplate="FC: %{x:.0f} bpm<br>Dor: %{y:.1f}<br>Prioridade: %{z:.1f}<extra></extra>",
    ))
    fig.update_layout(
        scene=dict(
            xaxis=dict(title=dict(text="FC (bpm)",  font=dict(size=11, color="#94A3B8")),
                    backgroundcolor="#0A0E1A", gridcolor="#1E2D40", tickfont=dict(size=9)),
            yaxis=dict(title=dict(text="Dor (END)", font=dict(size=11, color="#94A3B8")),
                    backgroundcolor="#0A0E1A", gridcolor="#1E2D40", tickfont=dict(size=9)),
            zaxis=dict(title=dict(text="Prioridade",font=dict(size=11, color="#94A3B8")),
                    backgroundcolor="#0A0E1A", gridcolor="#1E2D40", tickfont=dict(size=9)),
            bgcolor="#0A0E1A",
            camera=dict(eye=dict(x=1.6, y=-1.6, z=1.1)),
        ),
        paper_bgcolor="#111827",
        font=dict(family="Inter", color="#CBD5E1"),
        margin=dict(t=30, b=0, l=0, r=0),
        height=460,
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# PLOTLY: Cenários de Teste
# ─────────────────────────────────────────────────────────────────────────────
def fig_cenarios(resultados):
    ids    = [r["id"]    for r in resultados]
    scores = [r["score"] for r in resultados]
    cores  = [MANCHESTER[r["classe"]]["cor"] for r in resultados]
    labels = [r["classe"] for r in resultados]

    fig = go.Figure()

    # Faixas horizontais de fundo
    faixas = [
        (0,  15,  "#0369A1", "Não Urgente"),
        (15, 35,  "#16A34A", "Pouco Urgente"),
        (35, 55,  "#CA8A04", "Urgente"),
        (55, 75,  "#EA580C", "Muito Urgente"),
        (75, 100, "#DC2626", "Emergência"),
    ]
    for y0, y1, cor, nome in faixas:
        fig.add_hrect(y0=y0, y1=y1, fillcolor=cor, opacity=0.06, line_width=0)
        fig.add_hline(y=y0, line_color=cor, line_width=0.6, opacity=0.3,
                      annotation_text=nome if y0 > 0 else "",
                      annotation_position="left",
                      annotation_font=dict(size=8, color=cor))

    fig.add_trace(go.Bar(
        x=ids, y=scores,
        marker=dict(color=cores, line=dict(width=0)),
        text=[f"{s:.1f}<br><span style='font-size:9px'>{l}</span>" for s, l in zip(scores, labels)],
        textposition="outside",
        textfont=dict(color="#E2E8F0", size=10),
        hovertemplate="<b>%{x}</b><br>Score: %{y:.2f}<extra></extra>",
        width=0.5,
    ))

    fig.update_layout(
        paper_bgcolor="#111827", plot_bgcolor="#111827",
        font=dict(family="Inter", color="#CBD5E1"),
        xaxis=dict(title="Cenário", gridcolor="#1E2D40", tickfont=dict(size=10)),
        yaxis=dict(title="Índice de Prioridade", range=[0, 112],
                   gridcolor="#1E2D40", tickfont=dict(size=10)),
        margin=dict(t=20, b=40, l=50, r=30),
        height=360,
        showlegend=False,
    )
    return fig


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 20px 0 12px 0;'>
        <div style='font-size:2.2rem;'>🏥</div>
        <div style='font-family:"DM Serif Display",serif; font-size:1.2rem;
                    color:#F1F5F9; margin-top:4px;'>FuzzyTriage UPA</div>
        <div style='font-size:0.7rem; color:#475569; margin-top:2px;
                    text-transform:uppercase; letter-spacing:0.08em;'>
            Sistema Fuzzy Mamdani
        </div>
    </div>
    <hr style='border-color:#1E2D40; margin:0 0 20px 0;'/>
    """, unsafe_allow_html=True)

    st.markdown("**SINAIS VITAIS DO PACIENTE**")
    st.markdown("<div style='margin-bottom:4px'></div>", unsafe_allow_html=True)

    fc_val   = st.slider("❤️  Frequência Cardíaca",  min_value=30,  max_value=200, value=78,  step=1,    format="%d bpm")
    dor_val  = st.slider("😣  Nível de Dor (END)",    min_value=0,   max_value=10,   value=2,   step=1,   format="%d")
    spo2_val = st.slider("🫁  Saturação SpO₂",        min_value=70,  max_value=100, value=97,  step=1,    format="%d%%")

    st.markdown("<hr style='border-color:#1E2D40; margin:20px 0;'/>", unsafe_allow_html=True)

    st.markdown("**CARREGAR CENÁRIO DE TESTE**")
    cenario_sel = st.selectbox(
        "Selecione", ["— manual —"] + [f"{c['id']} — {c['desc']}" for c in CENARIOS],
        label_visibility="collapsed"
    )
    if cenario_sel != "— manual —":
        idx = int(cenario_sel[1]) - 1
        c   = CENARIOS[idx]
        fc_val   = c["fc"]
        dor_val  = c["dor"]
        spo2_val = c["spo2"]
        st.info(f"Carregado: **{c['id']}**")

    st.markdown("<hr style='border-color:#1E2D40; margin:20px 0;'/>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-size:0.68rem; color:#334155; text-align:center; line-height:1.7;'>
        CESUPA · CC5MA · 01/2026<br>
        IA e Computacional · Prof. Daniel Leal Souza<br>
        <span style='color:#1E3A5F'>Opção B — Produto Mamdani</span>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# MOTOR FUZZY — EXECUTA
# ─────────────────────────────────────────────────────────────────────────────
fc_obj, dor_obj, spo2_obj, prio_obj, sim = build_fuzzy_system()
score  = inferir(sim, fc_val, dor_val, spo2_val)
classe = classificar(score)
info   = MANCHESTER[classe]


# ─────────────────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="top-bar">
    <h1 style='margin:0; font-size:1.7rem; text-align:center; letter-spacing:-0.02em;'>
        FuzzyTriage <span style='color:{info["cor"]};'>UPA</span>
    </h1>
    <p style='text-align:center; color:#475569; font-size:0.78rem; margin:4px 0 0 0;
              text-transform:uppercase; letter-spacing:0.06em;'>
        Sistema de Controle Fuzzy Mamdani · Priorização de Atendimento
    </p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# LINHA 1 — MÉTRICAS DE ENTRADA + RESULTADO
# ─────────────────────────────────────────────────────────────────────────────
col_inputs, col_result = st.columns([2, 1], gap="large")

with col_inputs:
    # Métricas de entrada
    m1, m2, m3 = st.columns(3)

    # Determina cor da FC
    if fc_val < 60:
        fc_cor, fc_status = "#60A5FA", "Bradicardia"
    elif fc_val <= 100:
        fc_cor, fc_status = "#34D399", "Normal"
    elif fc_val <= 140:
        fc_cor, fc_status = "#FBBF24", "Taquicardia Leve"
    else:
        fc_cor, fc_status = "#F87171", "Taquicardia Grave"

    dor_cor = ["#94A3B8","#60A5FA","#FBBF24","#F97316","#EF4444"][min(int(dor_val / 2.5), 3)]

    if spo2_val < 85:
        spo2_cor, spo2_status = "#EF4444", "Hipox. Severa"
    elif spo2_val < 90:
        spo2_cor, spo2_status = "#F97316", "Hipox. Grave"
    elif spo2_val < 94:
        spo2_cor, spo2_status = "#FBBF24", "Hipox. Leve"
    else:
        spo2_cor, spo2_status = "#34D399", "Normal"

    with m1:
        st.markdown(f"""
        <div class="metric-card" style="border-top: 3px solid {fc_cor};">
            <div class="metric-label">Frequência Cardíaca</div>
            <div class="metric-value" style="color:{fc_cor};">{fc_val}</div>
            <div class="metric-unit">bpm · {fc_status}</div>
        </div>""", unsafe_allow_html=True)

    with m2:
        st.markdown(f"""
        <div class="metric-card" style="border-top: 3px solid {dor_cor};">
            <div class="metric-label">Nível de Dor (END)</div>
            <div class="metric-value" style="color:{dor_cor};">{dor_val}</div>
            <div class="metric-unit">escala 0 – 10</div>
        </div>""", unsafe_allow_html=True)

    with m3:
        st.markdown(f"""
        <div class="metric-card" style="border-top: 3px solid {spo2_cor};">
            <div class="metric-label">Saturação SpO₂</div>
            <div class="metric-value" style="color:{spo2_cor};">{spo2_val}</div>
            <div class="metric-unit">% · {spo2_status}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # Graus de pertinência por variável
    st.markdown("<div style='font-size:0.72rem; font-weight:600; text-transform:uppercase; letter-spacing:0.08em; color:#475569; margin-bottom:10px;'>Graus de Pertinência Ativos</div>", unsafe_allow_html=True)

    mf_data = {
        "FC": [
            ("Bradicardia",      grau_pertinencia(fc_obj.universe,   fc_obj['bradicardia'].mf,       fc_val),  "#60A5FA"),
            ("Normal",           grau_pertinencia(fc_obj.universe,   fc_obj['normal'].mf,            fc_val),  "#34D399"),
            ("Taq. Leve",        grau_pertinencia(fc_obj.universe,   fc_obj['taquicardia_leve'].mf,  fc_val),  "#FBBF24"),
            ("Taq. Grave",       grau_pertinencia(fc_obj.universe,   fc_obj['taquicardia_grave'].mf, fc_val),  "#F87171"),
        ],
        "Dor": [
            ("Ausente",          grau_pertinencia(dor_obj.universe,  dor_obj['ausente'].mf,       dor_val),  "#94A3B8"),
            ("Leve",             grau_pertinencia(dor_obj.universe,  dor_obj['leve'].mf,          dor_val),  "#60A5FA"),
            ("Moderada",         grau_pertinencia(dor_obj.universe,  dor_obj['moderada'].mf,      dor_val),  "#FBBF24"),
            ("Intensa",          grau_pertinencia(dor_obj.universe,  dor_obj['intensa'].mf,       dor_val),  "#F97316"),
            ("Insuportável",     grau_pertinencia(dor_obj.universe,  dor_obj['insuportavel'].mf,  dor_val),  "#EF4444"),
        ],
        "SpO₂": [
            ("Hip. Severa",      grau_pertinencia(spo2_obj.universe, spo2_obj['hipoxemia_severa'].mf, spo2_val), "#EF4444"),
            ("Hip. Grave",       grau_pertinencia(spo2_obj.universe, spo2_obj['hipoxemia_grave'].mf,  spo2_val), "#F97316"),
            ("Hip. Leve",        grau_pertinencia(spo2_obj.universe, spo2_obj['hipoxemia_leve'].mf,   spo2_val), "#FBBF24"),
            ("Normal",           grau_pertinencia(spo2_obj.universe, spo2_obj['normal'].mf,           spo2_val), "#34D399"),
        ],
    }

    pcols = st.columns(3)
    for idx_v, (var_name, termos) in enumerate(mf_data.items()):
        with pcols[idx_v]:
            st.markdown(f"<div style='font-size:0.7rem; color:#64748B; margin-bottom:6px;'>{var_name}</div>", unsafe_allow_html=True)
            for nome, grau, cor in termos:
                opacity = max(0.3, grau)
                bg = cor + "22" if grau > 0.01 else "#1E2D4044"
                border = cor if grau > 0.01 else "#1E2D40"
                st.markdown(f"""
                <div style='display:flex; justify-content:space-between; align-items:center;
                            background:{bg}; border:1px solid {border}; border-radius:6px;
                            padding:4px 8px; margin:2px 0; opacity:{opacity};'>
                    <span style='font-size:0.7rem; color:#CBD5E1;'>{nome}</span>
                    <span style='font-size:0.7rem; font-weight:700; color:{cor};'>{grau:.3f}</span>
                </div>""", unsafe_allow_html=True)


with col_result:
    gauge_html = gauge_svg(score, info["cor"])
    resultado_html = f"""
    <div class="result-card" style="border-top: 4px solid {info['cor']};">
        <div style='font-size:0.7rem; color:#475569; text-transform:uppercase;
                    letter-spacing:0.1em; margin-bottom:8px;'>Resultado da Triagem</div>
        GAUGE_PLACEHOLDER
        <div class="result-label" style="color:{info['cor']};">
            {info['emoji']} {classe}
        </div>
        <div style='font-size:0.75rem; color:#64748B; margin-top:8px;'>
            Tempo alvo de atendimento
        </div>
        <div style='font-size:1.1rem; font-weight:700; color:#E2E8F0; margin-top:2px;'>
            {info['tempo']}
        </div>
        <div style='font-size:0.68rem; color:#1E3A5F; margin-top:16px; line-height:1.6;
                    background:#0F1E32; border-radius:8px; padding:10px;'>
            ⚠️ Ferramenta de apoio à decisão.<br>
            Não substitui avaliação clínica.
        </div>
    </div>
    """
    st.markdown(resultado_html.replace("GAUGE_PLACEHOLDER", gauge_html), unsafe_allow_html=True)



# ─────────────────────────────────────────────────────────────────────────────
# LINHA 2 — TABS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "📈  Funções de Pertinência",
    "🌐  Superfície de Controle",
    "🧪  Cenários de Teste",
    "📋  Base de Regras",
])

with tab1:
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.markdown("""
    <div class="info-box">
        A linha tracejada branca indica o valor atual de cada entrada.
        Os graus de pertinência calculados são mostrados na tabela acima.
    </div>""", unsafe_allow_html=True)
    st.plotly_chart(
        fig_pertinencias(fc_obj, dor_obj, spo2_obj, prio_obj, fc_val, dor_val, spo2_val),
        use_container_width=True, config={"displayModeBar": False}
    )

with tab2:
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.markdown("""
    <div class="info-box">
        Superfície de controle com <b>SpO₂ = 96 %</b> (normal) fixado. O eixo Z mostra
        como a prioridade varia com Frequência Cardíaca e Nível de Dor.
        Arraste para rotacionar. O gradiente de cor segue o Protocolo Manchester.
    </div>""", unsafe_allow_html=True)
    st.plotly_chart(fig_superficie(sim), use_container_width=True,
                    config={"displayModeBar": True})

with tab3:
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # Computar resultados
    resultados = []
    for c in CENARIOS:
        s = inferir(sim, c["fc"], c["dor"], c["spo2"])
        cl = classificar(s)
        resultados.append({**c, "score": s, "classe": cl})

    st.plotly_chart(fig_cenarios(resultados), use_container_width=True,
                    config={"displayModeBar": False})

    # Tabela detalhada
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    rows = []
    for r in resultados:
        cor  = MANCHESTER[r["classe"]]["cor"]
        emj  = MANCHESTER[r["classe"]]["emoji"]
        rows.append({
            "ID": r["id"],
            "FC (bpm)": r["fc"],
            "Dor": r["dor"],
            "SpO₂ (%)": r["spo2"],
            "Score": f"{r['score']:.2f}",
            "Classificação": f"{emj} {r['classe']}",
            "Descrição": r["desc"],
        })

    df = pd.DataFrame(rows)
    st.dataframe(
        df, use_container_width=True, hide_index=True,
        column_config={
            "Score": st.column_config.NumberColumn(format="%.2f"),
        }
    )

with tab4:
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # Calcula grau de ativação de cada regra com os valores atuais
    def grau_regra(rid, fc_v, dor_v, spo2_v):
        """Calcula α_k = min dos graus dos antecedentes."""
        mfs_fc   = {t: grau_pertinencia(fc_obj.universe,   fc_obj[t].mf,   fc_v)  for t in ['bradicardia','normal','taquicardia_leve','taquicardia_grave']}
        mfs_dor  = {t: grau_pertinencia(dor_obj.universe,  dor_obj[t].mf,  dor_v) for t in ['ausente','leve','moderada','intensa','insuportavel']}
        mfs_spo2 = {t: grau_pertinencia(spo2_obj.universe, spo2_obj[t].mf, spo2_v) for t in ['hipoxemia_severa','hipoxemia_grave','hipoxemia_leve','normal']}

        antecedentes = {
            "R1":  [mfs_spo2['hipoxemia_severa']],
            "R2":  [mfs_spo2['hipoxemia_grave'],  mfs_dor['insuportavel']],
            "R3":  [mfs_spo2['hipoxemia_grave'],  mfs_fc['taquicardia_grave']],
            "R4":  [mfs_spo2['hipoxemia_grave'],  mfs_dor['intensa']],
            "R5":  [mfs_fc['taquicardia_grave'],  mfs_dor['intensa']],
            "R6":  [mfs_fc['bradicardia'],         mfs_spo2['hipoxemia_leve']],
            "R7":  [mfs_fc['taquicardia_grave'],  mfs_spo2['hipoxemia_leve']],
            "R8":  [mfs_spo2['hipoxemia_leve'],   mfs_dor['moderada']],
            "R9":  [mfs_fc['taquicardia_leve'],   mfs_dor['intensa']],
            "R10": [mfs_fc['bradicardia'],          mfs_dor['moderada']],
            "R11": [mfs_dor['insuportavel'],        mfs_spo2['normal']],
            "R12": [mfs_fc['normal'],  mfs_dor['moderada'],  mfs_spo2['normal']],
            "R13": [mfs_fc['taquicardia_leve'], mfs_dor['leve'], mfs_spo2['normal']],
            "R14": [mfs_fc['normal'],  mfs_dor['leve'],     mfs_spo2['normal']],
            "R15": [mfs_fc['normal'],  mfs_dor['ausente'],  mfs_spo2['normal']],
            "R16": [mfs_fc['taquicardia_grave'], mfs_dor['ausente'],  mfs_spo2['normal']],
            "R17": [mfs_fc['taquicardia_grave'], mfs_dor['leve'],     mfs_spo2['normal']],
            "R18": [mfs_fc['taquicardia_grave'], mfs_dor['moderada'], mfs_spo2['normal']],
        }
        return min(antecedentes[rid])

    st.markdown("""
    <div class="info-box">
        <b>α</b> = grau de ativação da regra para os valores atuais dos sliders
        (operador AND = mínimo de Mamdani). Regras com α > 0 influenciam a saída.
    </div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    cor_consequente = {
        "Emergência":    "#DC2626",
        "Muito Urgente": "#EA580C",
        "Urgente":       "#CA8A04",
        "Pouco Urgente": "#16A34A",
        "Não Urgente":   "#0369A1",
    }

    for rid, antecedente, consequente in REGRAS_TEXTO:
        alpha = grau_regra(rid, fc_val, dor_val, spo2_val)
        ativo = alpha > 0.001
        cor_c = cor_consequente.get(consequente, "#64748B")

        st.markdown(f"""
        <div class="rule-row {'rule-active' if ativo else ''}"
             style="{'border-left: 3px solid ' + cor_c + '; background:#0F1E32;' if ativo else ''}">
            <span style='color:#475569; font-size:0.7rem; margin-right:8px;'>{rid}</span>
            <span style='color:{"#CBD5E1" if ativo else "#334155"};'>
                SE {antecedente}
            </span>
            <span style='color:#475569; margin: 0 6px;'>→</span>
            <span style='color:{cor_c}; font-weight:600;'>{consequente}</span>
            <span style='float:right; font-weight:700; font-size:0.8rem;
                         color:{"#F1F5F9" if ativo else "#1E2D40"};'>
                α = {alpha:.3f}
            </span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    n_ativas = sum(1 for rid, _, _ in REGRAS_TEXTO if grau_regra(rid, fc_val, dor_val, spo2_val) > 0.001)
    st.markdown(f"""
    <div style='font-size:0.75rem; color:#475569; text-align:right;'>
        <b style='color:#CBD5E1;'>{n_ativas}</b> de 18 regras ativas para os valores atuais
    </div>""", unsafe_allow_html=True)