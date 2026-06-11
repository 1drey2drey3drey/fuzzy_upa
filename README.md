# 🏥 FuzzyTriage UPA

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![scikit-fuzzy](https://img.shields.io/badge/scikit--fuzzy-0.4.2-orange)](https://pythonhosted.org/scikit-fuzzy/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Funcional-brightgreen)](.)
[![CESUPA](https://img.shields.io/badge/CESUPA-CC5MA%2001%2F2026-navy)](https://www.cesupa.br)

> **Sistema de Controle Fuzzy Mamdani para Triagem e Priorização de Atendimento em UPA**  
> Disciplina: Inteligência Artificial e Computacional (0700M8) — Prof. Daniel Leal Souza

---

## 📋 Sobre o Projeto

O **FuzzyTriage UPA** é um sistema de apoio à decisão clínica baseado em lógica fuzzy Mamdani que automatiza a triagem de pacientes em Unidades de Pronto Atendimento (UPA). Dado que a triagem clínica envolve julgamentos linguísticos imprecisos ("dor intensa", "taquicardia leve"), a lógica fuzzy é a abordagem tecnicamente adequada para modelar esse domínio.

### 🎯 Entradas e Saída

| Variável | Tipo | Intervalo | Termos Linguísticos |
|---|---|---|---|
| Frequência Cardíaca | Entrada | 30–200 bpm | Bradicardia · Normal · Taquicardia Leve · Taquicardia Grave |
| Nível de Dor (END) | Entrada | 0–10 | Ausente · Leve · Moderada · Intensa · Insuportável |
| Saturação SpO₂ | Entrada | 70–100 % | Hipoxemia Severa · Hipoxemia Grave · Hipoxemia Leve · Normal |
| **Prioridade** | **Saída** | **0–100** | **Não Urgente · Pouco Urgente · Urgente · Muito Urgente · Emergência** |

### 🔴🟠🟡🟢🔵 Classificação Manchester

| Score | Classificação | Cor |
|---|---|---|
| ≥ 75 | EMERGÊNCIA | 🔴 Vermelho |
| 55–74 | MUITO URGENTE | 🟠 Laranja |
| 35–54 | URGENTE | 🟡 Amarelo |
| 15–34 | POUCO URGENTE | 🟢 Verde |
| 0–14 | NÃO URGENTE | 🔵 Azul |

---

## 🚀 Instalação e Execução

### Pré-requisitos

- Python 3.9 ou superior
- pip (gerenciador de pacotes)

### Passo a Passo

```bash
# 1. Clone o repositório (substitua pelo link real após criar no GitHub)
git clone https://github.com/SEU_USUARIO/fuzzy-triagem-upa.git
cd fuzzy-triagem-upa

# 2. (Recomendado) Crie um ambiente virtual
python -m venv venv
source venv/bin/activate      # Linux/macOS
# venv\Scripts\activate       # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute o sistema
python src/fuzzy_triagem.py
```

### Execução Rápida (sem ambiente virtual)

```bash
pip install scikit-fuzzy numpy matplotlib
python src/fuzzy_triagem.py
```

### 🖥️ Dashboard Interativo (Opção B — diferencial)

```bash
# Instale as dependências extras
pip install streamlit plotly pandas

# Execute o dashboard
streamlit run dashboard.py
```

O dashboard abre no navegador com:
- **Gauge** de prioridade em tempo real
- **Sliders** para ajustar FC, Dor e SpO₂
- **Graus de pertinência** ativos para cada variável
- **Superfície de controle 3D** interativa (Plotly)
- **Base de regras** com destaque das regras ativadas
- Carregamento rápido dos **8 cenários de teste**

---

## 📁 Estrutura do Repositório

```
fuzzy-triagem-upa/
│
├── 📂 src/
│   └── fuzzy_triagem.py          # ← Código-fonte completo e executável
│
├── 📄 dashboard.py               # ← Dashboard interativo Streamlit (Opção B)
│
├── 📂 results/                    # Gerados automaticamente ao executar
│   ├── pertinencias.png           # Gráfico das funções de pertinência
│   ├── superficie_controle.png    # Superfície 3D de controle
│   └── cenarios_teste.png         # Comparativo visual dos testes
│
├── 📂 docs/
│   ├── relatorio_parte1_4.md      # Partes 1–4 do relatório técnico
│   └── relatorio_parte5_7.md      # Partes 5–7 do relatório técnico
│
├── 📂 slides/
│   └── slides_defesa.md           # Roteiro de slides para defesa oral
│
├── requirements.txt               # Dependências Python
└── README.md                      # Este arquivo
```

---

## 🧪 Cenários de Teste (Resultados Validados)

| ID | FC (bpm) | Dor | SpO₂ (%) | Score | Classificação |
|---|---|---|---|---|---|
| T1 | 78 | 1,0 | 98 | **11,69** | 🔵 NÃO URGENTE |
| T2 | 85 | 5,0 | 97 | **29,97** | 🟢 POUCO URGENTE |
| T3 | 112 | 7,0 | 92 | **50,04** | 🟡 URGENTE |
| T4 | 158 | 8,5 | 88 | **84,38** | 🔴 EMERGÊNCIA |
| T5 | 45 | 4,0 | 91 | **68,72** | 🟠 MUITO URGENTE |
| T6 | 100 | 9,5 | 99 | **50,00** | 🟡 URGENTE (conflito) |
| T7 | 75 | 0,0 | 72 | **90,37** | 🔴 EMERGÊNCIA (SpO₂ severa pura) |
| T8 | 160 | 1,0 | 97 | **50,00** | 🟡 URGENTE (taquicardia grave isolada) |

---

## 🏗️ Tecnologias Utilizadas

| Tecnologia | Versão | Uso |
|---|---|---|
| ![Python](https://img.shields.io/badge/-Python-3776AB?logo=python&logoColor=white) | 3.9+ | Linguagem principal |
| `scikit-fuzzy` | 0.4.2 | Motor de inferência fuzzy Mamdani |
| `numpy` | 1.21+ | Vetorização numérica |
| `matplotlib` | 3.4+ | Visualização 2D e 3D |

---

## 📚 Informações Acadêmicas

| Campo | Valor |
|---|---|
| **Instituição** | CESUPA — Centro Universitário do Estado do Pará |
| **Escola** | Escola de Negócios, Tecnologia e Inovação |
| **Disciplina** | Inteligência Artificial e Computacional (0700M8) |
| **Professor** | Daniel Leal Souza |
| **Semestre** | 01/2026 — Turma CC5MA |
| **Modalidade** | Opção B — Produto de Mercado (Mamdani) |
| **Entrega** | 11/06/2026 |

---

## 📄 Licença

Este projeto está licenciado sob a [MIT License](LICENSE).

---

*Sistema desenvolvido para fins acadêmicos. Não substitui avaliação clínica profissional.*
