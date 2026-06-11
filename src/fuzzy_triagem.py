"""
=============================================================================
SISTEMA FUZZY DE TRIAGEM E PRIORIZAÇÃO DE ATENDIMENTO EM UPA
=============================================================================
Disciplina : Inteligência Artificial e Computacional (0700M8)
Professor  : Daniel Leal Souza | Semestre: 01/2026
Modalidade : Opção B — Aplicação/Produto de Mercado (Mamdani)
=============================================================================

Equipe:
    Andrey Lourival Andrade Garcia
    Everton de Oliveira da Silva
    Filipe César Maciel Sucupira
    Igor Cecim Vilhena

Descrição:
    Sistema de controle fuzzy Mamdani para triagem automatizada de pacientes
    em Unidades de Pronto Atendimento (UPA). O sistema classifica a prioridade
    de atendimento com base em três sinais vitais do paciente:
        - Frequência Cardíaca (bpm)
        - Nível de Dor autorrelatada (escala 0–10)
        - Saturação de Oxigênio SpO₂ (%)

    A saída é um índice de prioridade (0–100) mapeado para cinco níveis
    compatíveis com o Protocolo Manchester adaptado ao contexto brasileiro.

    Base de regras: 18 regras (15 regras clínicas originais + 3 regras de
    cobertura para combinações de Taquicardia Grave com SpO₂ Normal).

Dependências:
    pip install scikit-fuzzy numpy matplotlib

Execução:
    python fuzzy_triagem.py
=============================================================================
"""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib
matplotlib.use('Agg')           # renderiza sem janela gráfica
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os, sys

# ---------------------------------------------------------------------------
# 0. CONFIGURAÇÃO DE SAÍDA
# ---------------------------------------------------------------------------
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "results")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. UNIVERSOS DE DISCURSO
# ---------------------------------------------------------------------------
# Frequência Cardíaca: 30 a 200 bpm  (adultos; taquicardia >100, bradicardia <60)
# Dor autorrelatada : 0 a 10          (Escala Numérica de Dor – END)
# Saturação SpO₂    : 70 a 100 %     (hipoxemia severa <85 %, grave 85-90 %)
# Prioridade saída  : 0 a 100        (índice contínuo; defuzzificado por centroide)

fc   = ctrl.Antecedent(np.linspace(30,  200, 1000), 'freq_cardiaca')
dor  = ctrl.Antecedent(np.linspace( 0,   10, 1000), 'dor')
spo2 = ctrl.Antecedent(np.linspace(70,  100, 1000), 'spo2')
prio = ctrl.Consequent(np.linspace( 0,  100, 1000), 'prioridade', defuzzify_method='centroid')

# ---------------------------------------------------------------------------
# 2. FUNÇÕES DE PERTINÊNCIA — VARIÁVEL: Frequência Cardíaca
# ---------------------------------------------------------------------------
# Termos: Bradicardia, Normal, Taquicardia_Leve, Taquicardia_Grave
#
#   Bradicardia       : trapz [30, 30, 45, 60]
#   Normal            : tri  [50, 75, 100]
#   Taquicardia_Leve  : tri  [90, 115, 140]
#   Taquicardia_Grave : trapz [130, 155, 200, 200]
#
# Justificativa clínica:
#   - Bradicardia definida clinicamente como FC < 60 bpm
#   - Taquicardia inicia-se acima de 100 bpm; acima de 150 bpm é grave

fc['bradicardia']       = fuzz.trapmf(fc.universe, [30,  30,  45,  60])
fc['normal']            = fuzz.trimf( fc.universe, [50,  75, 100])
fc['taquicardia_leve']  = fuzz.trimf( fc.universe, [90, 115, 140])
fc['taquicardia_grave'] = fuzz.trapmf(fc.universe, [130, 155, 200, 200])

# ---------------------------------------------------------------------------
# 3. FUNÇÕES DE PERTINÊNCIA — VARIÁVEL: Dor (END 0–10)
# ---------------------------------------------------------------------------
# Termos: Ausente, Leve, Moderada, Intensa, Insuportavel
#
#   Ausente     : trapz [0,  0,  1,  2]
#   Leve        : tri   [1,  3,  5]
#   Moderada    : tri   [4,  5,  7]
#   Intensa     : tri   [6,  7,  9]
#   Insuportavel: trapz [8,  9, 10, 10]

dor['ausente']      = fuzz.trapmf(dor.universe, [0, 0, 1,  2])
dor['leve']         = fuzz.trimf( dor.universe, [1, 3,  5])
dor['moderada']     = fuzz.trimf( dor.universe, [4, 5,  7])
dor['intensa']      = fuzz.trimf( dor.universe, [6, 7,  9])
dor['insuportavel'] = fuzz.trapmf(dor.universe, [8, 9, 10, 10])

# ---------------------------------------------------------------------------
# 4. FUNÇÕES DE PERTINÊNCIA — VARIÁVEL: SpO₂ (%)
# ---------------------------------------------------------------------------
# Termos: Hipoxemia_Severa, Hipoxemia_Grave, Hipoxemia_Leve, Normal
#
#   Hipoxemia_Severa: trapz [70, 70, 80, 85]
#   Hipoxemia_Grave : tri   [82, 87, 92]
#   Hipoxemia_Leve  : tri   [89, 93, 96]
#   Normal          : trapz [94, 97, 100, 100]
#
# Justificativa: guidelines SBPT e OMS (SpO₂ < 94 % = hipoxemia leve,
#   < 90 % grave, < 85 % severa com risco de morte iminente)

spo2['hipoxemia_severa'] = fuzz.trapmf(spo2.universe, [70, 70, 80, 85])
spo2['hipoxemia_grave']  = fuzz.trimf( spo2.universe, [82, 87, 92])
spo2['hipoxemia_leve']   = fuzz.trimf( spo2.universe, [89, 93, 96])
spo2['normal']           = fuzz.trapmf(spo2.universe, [94, 97, 100, 100])

# ---------------------------------------------------------------------------
# 5. FUNÇÕES DE PERTINÊNCIA — VARIÁVEL DE SAÍDA: Prioridade
# ---------------------------------------------------------------------------
# Compatível com Protocolo Manchester (5 cores) adaptado à UPA brasileira:
#
#   Nao_Urgente (verde-azul) : tri  [ 0,  10,  25]
#   Pouco_Urgente (verde)    : tri  [15,  30,  45]
#   Urgente (amarelo)        : tri  [35,  50,  65]
#   Muito_Urgente (laranja)  : tri  [55,  70,  82]
#   Emergencia (vermelho)    : trapz[75,  88, 100, 100]

prio['nao_urgente']    = fuzz.trimf( prio.universe, [ 0,  10,  25])
prio['pouco_urgente']  = fuzz.trimf( prio.universe, [15,  30,  45])
prio['urgente']        = fuzz.trimf( prio.universe, [35,  50,  65])
prio['muito_urgente']  = fuzz.trimf( prio.universe, [55,  70,  82])
prio['emergencia']     = fuzz.trapmf(prio.universe, [75,  88, 100, 100])

# ---------------------------------------------------------------------------
# 6. BASE DE REGRAS (18 regras — operador AND mínimo de Mamdani)
# ---------------------------------------------------------------------------
# Implicação  : método de Mamdani (min)
# Agregação   : máximo (max)
# Defuzzificação: centroide (centro de gravidade)

regras = [
    # --- Grupo 1: Emergências (SpO₂ crítica domina)
    ctrl.Rule(spo2['hipoxemia_severa'],
              prio['emergencia']),                                          # R1

    ctrl.Rule(spo2['hipoxemia_grave'] & dor['insuportavel'],
              prio['emergencia']),                                          # R2

    ctrl.Rule(spo2['hipoxemia_grave'] & fc['taquicardia_grave'],
              prio['emergencia']),                                          # R3

    # --- Grupo 2: Muito Urgente
    ctrl.Rule(spo2['hipoxemia_grave'] & dor['intensa'],
              prio['muito_urgente']),                                       # R4

    ctrl.Rule(fc['taquicardia_grave'] & dor['intensa'],
              prio['muito_urgente']),                                       # R5

    ctrl.Rule(fc['bradicardia'] & spo2['hipoxemia_leve'],
              prio['muito_urgente']),                                       # R6

    ctrl.Rule(fc['taquicardia_grave'] & spo2['hipoxemia_leve'],
              prio['muito_urgente']),                                       # R7

    # --- Grupo 3: Urgente
    ctrl.Rule(spo2['hipoxemia_leve'] & dor['moderada'],
              prio['urgente']),                                             # R8

    ctrl.Rule(fc['taquicardia_leve'] & dor['intensa'],
              prio['urgente']),                                             # R9

    ctrl.Rule(fc['bradicardia'] & dor['moderada'],
              prio['urgente']),                                             # R10

    ctrl.Rule(dor['insuportavel'] & spo2['normal'],
              prio['urgente']),                                             # R11

    # --- Grupo 4: Pouco Urgente
    ctrl.Rule(fc['normal'] & dor['moderada'] & spo2['normal'],
              prio['pouco_urgente']),                                       # R12

    ctrl.Rule(fc['taquicardia_leve'] & dor['leve'] & spo2['normal'],
              prio['pouco_urgente']),                                       # R13

    # --- Grupo 5: Não Urgente
    ctrl.Rule(fc['normal'] & dor['leve'] & spo2['normal'],
              prio['nao_urgente']),                                         # R14

    ctrl.Rule(fc['normal'] & dor['ausente'] & spo2['normal'],
              prio['nao_urgente']),                                         # R15

    # --- Grupo 6: Regras de cobertura — Taquicardia Grave com SpO₂ Normal
    # Cobrem combinações sem regra original, evitando ValueError em execução.
    # Justificativa clínica: FC > 150 bpm isolada (sem hipoxemia) requer
    # atenção urgente mesmo sem dor, pois pode indicar arritmia ou choque.
    ctrl.Rule(fc['taquicardia_grave'] & dor['ausente'] & spo2['normal'],
              prio['urgente']),                                             # R16

    ctrl.Rule(fc['taquicardia_grave'] & dor['leve'] & spo2['normal'],
              prio['urgente']),                                             # R17

    ctrl.Rule(fc['taquicardia_grave'] & dor['moderada'] & spo2['normal'],
              prio['muito_urgente']),                                       # R18
]

# ---------------------------------------------------------------------------
# 7. CONSTRUÇÃO DO SISTEMA DE CONTROLE
# ---------------------------------------------------------------------------
sistema_ctrl = ctrl.ControlSystem(regras)
simulador    = ctrl.ControlSystemSimulation(sistema_ctrl)

# ---------------------------------------------------------------------------
# 8. FUNÇÃO DE INFERÊNCIA INDIVIDUAL
# ---------------------------------------------------------------------------

def inferir(freq_cardiaca: float, nivel_dor: float, saturacao: float) -> dict:
    """
    Executa inferência Mamdani e retorna índice de prioridade + classificação.

    Parâmetros
    ----------
    freq_cardiaca : float — FC em bpm [30, 200]
    nivel_dor     : float — Dor END  [0, 10]
    saturacao     : float — SpO₂ %  [70, 100]

    Retorno
    -------
    dict com chaves 'score', 'classe', 'cor'

    Notas
    -----
    Em caso de combinação de entrada sem nenhuma regra ativada (ValueError
    do scikit-fuzzy), aplica-se um fallback clínico conservador baseado nos
    sinais vitais individuais, garantindo que o sistema nunca trave.
    """
    # Clipa os valores para os universos definidos (robustez)
    simulador.input['freq_cardiaca'] = np.clip(freq_cardiaca, 30,  200)
    simulador.input['dor']           = np.clip(nivel_dor,      0,   10)
    simulador.input['spo2']          = np.clip(saturacao,      70, 100)

    try:
        simulador.compute()
        score = float(simulador.output['prioridade'])
    except ValueError:
        # Fallback clínico conservador: nenhuma regra foi ativada.
        # Estima prioridade pelos sinais vitais individuais (abordagem segura).
        score = 20.0  # Pouco Urgente como piso de segurança
        if saturacao < 85:
            score = max(score, 85.0)   # SpO₂ severa → Emergência
        elif saturacao < 90:
            score = max(score, 65.0)   # SpO₂ grave → Muito Urgente
        elif saturacao < 94:
            score = max(score, 45.0)   # SpO₂ leve → Urgente
        if freq_cardiaca > 150 or freq_cardiaca < 40:
            score = max(score, 55.0)   # FC extrema → Muito Urgente
        if nivel_dor >= 8:
            score = max(score, 50.0)   # Dor insuportável → Urgente

    # Mapeamento score → classificação clínica
    if   score >= 75: classe, cor = "EMERGÊNCIA",     "#CC0000"
    elif score >= 55: classe, cor = "MUITO URGENTE",  "#FF6600"
    elif score >= 35: classe, cor = "URGENTE",        "#FFCC00"
    elif score >= 15: classe, cor = "POUCO URGENTE",  "#33AA33"
    else:             classe, cor = "NÃO URGENTE",    "#007799"

    return {"score": round(score, 2), "classe": classe, "cor": cor}

# ---------------------------------------------------------------------------
# 9. CENÁRIOS DE TESTE
# ---------------------------------------------------------------------------

CENARIOS = [
    # ID  FC   Dor  SpO2  Descrição
    {"id": "T1", "fc":  78, "dor": 1.0, "spo2": 98,
     "desc": "Paciente com cefaleia leve, sinais normais — Não Urgente"},

    {"id": "T2", "fc":  85, "dor": 5.0, "spo2": 97,
     "desc": "Dor moderada, FC normal — Pouco Urgente"},

    {"id": "T3", "fc": 112, "dor": 7.0, "spo2": 92,
     "desc": "Taquicardia leve, dor intensa, hipoxemia leve — Urgente"},

    {"id": "T4", "fc": 158, "dor": 8.5, "spo2": 88,
     "desc": "Taquicardia grave, dor insuportável, hipoxemia grave — Emergência"},

    {"id": "T5", "fc":  45, "dor": 4.0, "spo2": 91,
     "desc": "Bradicardia com hipoxemia leve — Muito Urgente (fronteiriço)"},

    {"id": "T6", "fc": 100, "dor": 9.5, "spo2": 99,
     "desc": "Dor insuportável isolada, SpO₂ normal — Urgente (conflito)"},

    # Cenários extras: cobrem casos extremos e validam regras de cobertura
    {"id": "T7", "fc":  75, "dor": 0.0, "spo2": 72,
     "desc": "SpO₂ severa pura (72 %), FC e dor normais — Emergência (R1)"},

    {"id": "T8", "fc": 160, "dor": 1.0, "spo2": 97,
     "desc": "Taquicardia grave isolada, SpO₂ normal, dor leve — Urgente (R17)"},
]

def executar_testes():
    """Roda todos os cenários e imprime tabela formatada."""
    print("\n" + "="*80)
    print(" SISTEMA FUZZY DE TRIAGEM — RESULTADOS DOS CENÁRIOS DE TESTE")
    print("="*80)
    print(f"{'ID':<4} {'FC':>6} {'Dor':>5} {'SpO₂':>6} │ {'Score':>7} │ {'Classificação':<18} │ Descrição")
    print("-"*80)

    resultados = []
    for c in CENARIOS:
        r = inferir(c['fc'], c['dor'], c['spo2'])
        resultados.append({**c, **r})
        print(f"{c['id']:<4} {c['fc']:>6} {c['dor']:>5} {c['spo2']:>6} │ "
              f"{r['score']:>7.2f} │ {r['classe']:<18} │ {c['desc']}")
    print("="*80)
    return resultados

# ---------------------------------------------------------------------------
# 10. VISUALIZAÇÕES
# ---------------------------------------------------------------------------

def plotar_pertinencias():
    """Gera gráficos das funções de pertinência para as 4 variáveis."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.patch.set_facecolor('#0F1117')
    fig.suptitle('Funções de Pertinência — Sistema Fuzzy de Triagem UPA',
                 color='white', fontsize=14, fontweight='bold', y=0.98)

    paleta = ['#4FC3F7','#81C784','#FFB74D','#F06292','#CE93D8']

    configs = [
        (axes[0,0], fc,   ['bradicardia','normal','taquicardia_leve','taquicardia_grave'],
         'Frequência Cardíaca (bpm)', 'FC (bpm)'),
        (axes[0,1], dor,  ['ausente','leve','moderada','intensa','insuportavel'],
         'Nível de Dor (END 0–10)', 'Dor'),
        (axes[1,0], spo2, ['hipoxemia_severa','hipoxemia_grave','hipoxemia_leve','normal'],
         'Saturação de Oxigênio SpO₂ (%)', 'SpO₂ (%)'),
        (axes[1,1], prio, ['nao_urgente','pouco_urgente','urgente','muito_urgente','emergencia'],
         'Prioridade de Atendimento (saída)', 'Prioridade'),
    ]

    for ax, var, termos, titulo, xlabel in configs:
        ax.set_facecolor('#1E2130')
        for i, termo in enumerate(termos):
            mf = var[termo].mf
            ax.plot(var.universe, mf, color=paleta[i % len(paleta)],
                    linewidth=2, label=termo.replace('_',' ').title())
            ax.fill_between(var.universe, mf, alpha=0.12, color=paleta[i % len(paleta)])
        ax.set_title(titulo, color='white', fontsize=10, pad=8)
        ax.set_xlabel(xlabel, color='#AAAAAA', fontsize=9)
        ax.set_ylabel('μ(x)', color='#AAAAAA', fontsize=9)
        ax.tick_params(colors='#888888')
        ax.spines[:].set_color('#333344')
        ax.set_ylim(-0.05, 1.1)
        leg = ax.legend(fontsize=7.5, loc='upper right',
                        facecolor='#0F1117', labelcolor='white',
                        framealpha=0.7, edgecolor='#333344')

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'pertinencias.png')
    plt.savefig(path, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    print(f"\n[✓] Funções de pertinência salvas em: {path}")

def plotar_superficie():
    """
    Gera superfície de controle Prioridade × FC × Dor  (SpO₂ = 96 %).
    Fixa SpO₂ num valor saudável para isolar o efeito das outras duas entradas.
    """
    fc_range  = np.linspace(30,  200, 35)
    dor_range = np.linspace( 0,   10, 35)
    Z = np.zeros((len(dor_range), len(fc_range)))

    for i, d in enumerate(dor_range):
        for j, f in enumerate(fc_range):
            try:
                r = inferir(f, d, 96.0)
                Z[i, j] = r['score']
            except Exception:
                Z[i, j] = np.nan

    X, Y = np.meshgrid(fc_range, dor_range)

    fig = plt.figure(figsize=(11, 7))
    fig.patch.set_facecolor('#0F1117')
    ax  = fig.add_subplot(111, projection='3d')
    ax.set_facecolor('#0F1117')

    surf = ax.plot_surface(X, Y, Z, cmap='plasma', edgecolor='none', alpha=0.88)
    cbar = fig.colorbar(surf, ax=ax, shrink=0.5, pad=0.1)
    cbar.set_label('Índice de Prioridade', color='white', fontsize=9)
    cbar.ax.yaxis.set_tick_params(color='white')
    plt.setp(cbar.ax.yaxis.get_ticklabels(), color='white')

    ax.set_xlabel('FC (bpm)',  color='#AAAAAA', labelpad=10)
    ax.set_ylabel('Dor (END)', color='#AAAAAA', labelpad=10)
    ax.set_zlabel('Prioridade',color='#AAAAAA', labelpad=10)
    ax.set_title('Superfície de Controle — SpO₂ = 96 %\n(Prioridade × FC × Dor)',
                 color='white', fontsize=11, pad=12)
    ax.tick_params(colors='#888888')
    ax.xaxis.pane.fill = False; ax.yaxis.pane.fill = False; ax.zaxis.pane.fill = False
    ax.xaxis.pane.set_edgecolor('#222233')
    ax.yaxis.pane.set_edgecolor('#222233')
    ax.zaxis.pane.set_edgecolor('#222233')

    path = os.path.join(OUTPUT_DIR, 'superficie_controle.png')
    plt.savefig(path, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    print(f"[✓] Superfície de controle salva em: {path}")

def plotar_cenarios(resultados: list):
    """Gráfico de barras com os scores dos cenários de teste."""
    ids    = [r['id']   for r in resultados]
    scores = [r['score'] for r in resultados]
    cores  = [r['cor']   for r in resultados]

    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor('#0F1117')
    ax.set_facecolor('#1E2130')

    bars = ax.bar(ids, scores, color=cores, edgecolor='#333344', linewidth=0.8, width=0.55)

    # Faixas de classificação (linhas horizontais)
    faixas = [(15, '#007799', 'Não Urgente'), (35,'#33AA33','Pouco Urgente'),
              (55,'#FFCC00','Urgente'), (75,'#FF6600','Muito Urgente')]
    for limiar, cor, label in faixas:
        ax.axhline(limiar, color=cor, linestyle='--', linewidth=1, alpha=0.5)

    # Rótulos sobre barras
    for bar, score, r in zip(bars, scores, resultados):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1.5,
                f"{score:.1f}\n{r['classe']}", ha='center', va='bottom',
                color='white', fontsize=7.5, fontweight='bold')

    ax.set_ylim(0, 112)
    ax.set_ylabel('Índice de Prioridade', color='#AAAAAA')
    ax.set_xlabel('Cenário de Teste',     color='#AAAAAA')
    ax.set_title('Prioridade por Cenário de Teste — Sistema Fuzzy de Triagem UPA',
                 color='white', fontsize=11, pad=10)
    ax.tick_params(colors='#888888')
    ax.spines[:].set_color('#333344')

    path = os.path.join(OUTPUT_DIR, 'cenarios_teste.png')
    plt.savefig(path, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close()
    print(f"[✓] Gráfico de cenários salvo em: {path}")

# ---------------------------------------------------------------------------
# 11. PONTO DE ENTRADA
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("\n🏥  Sistema Fuzzy de Triagem UPA — Inicializando...\n")

    # Cenários de teste
    resultados = executar_testes()

    # Gráficos
    print("\n[→] Gerando visualizações...")
    plotar_pertinencias()
    plotar_superficie()
    plotar_cenarios(resultados)

    # Exemplo de uso interativo via linha de comando
    print("\n" + "="*50)
    print("  MODO INTERATIVO — Insira os dados do paciente")
    print("="*50)
    try:
        fc_in   = float(input("  Frequência Cardíaca (30–200 bpm) : "))
        dor_in  = float(input("  Nível de Dor (0–10)              : "))
        spo2_in = float(input("  Saturação SpO₂ (70–100 %)        : "))
        res = inferir(fc_in, dor_in, spo2_in)
        print(f"\n  ► Índice de Prioridade : {res['score']:.2f}")
        print(f"  ► Classificação        : {res['classe']}")
        print("="*50 + "\n")
    except (ValueError, EOFError):
        print("  [Modo não-interativo: entrada ignorada]\n")
