# 🏥 FuzzyTriage UPA — Roteiro de Slides para Defesa Oral
**Disciplina:** Inteligência Artificial e Computacional (0700M8) | **Tempo estimado:** 15–20 min

---

## SLIDE 1 — Capa

**FuzzyTriage UPA**  
*Sistema de Controle Fuzzy Mamdani para Priorização de Atendimento em UPA*

- Integrantes: Andrey Garcia · Everton Silva · Filipe Sucupira · Igor Vilhena
- Modalidade: **Opção B — Produto de Mercado**
- Turma: CC5MA — Semestre 01/2026
- Prof. Daniel Leal Souza

> *Visual sugerido: foto de UPA com overlay vermelho-laranja-amarelo-verde-azul (cores Manchester)*

---

## SLIDE 2 — O Problema

### ⚠️ Triagem Manual tem Limitações

- Mais de **40 % dos atendimentos em UPAs** são casos não urgentes
- Pacientes graves aguardam triagem em filas compartilhadas
- **Variabilidade inter-profissional:** dois triagistas, dois resultados diferentes
- Casos **fronteiriços** são os mais problemáticos

> *Visual: foto de fila de UPA + gráfico de distribuição de urgência*

---

## SLIDE 3 — Por que Lógica Fuzzy?

### 🧠 O Raciocínio Clínico é Fuzzy por Natureza

| Expressão Clínica | Natureza |
|---|---|
| "Dor intensa" | Imprecisa — onde começa "intensa"? |
| "Taquicardia leve" | Gradual — 101 vs. 99 bpm |
| "Saturação baixa" | Linguística — não binária |

**Fuzzy resolve:** funções de pertinência com sobreposição gradual imitam o julgamento humano sem limiares artificiais rígidos.

> *Mostrar: comparação "limiar rígido" vs "pertinência gradual" para FC*

---

## SLIDE 4 — Variáveis e Universos de Discurso

### 📊 3 Entradas → 1 Saída (Mamdani)

| Variável | Intervalo | Termos |
|---|---|---|
| FC | 30–200 bpm | Bradicardia · Normal · TaqLeve · TaqGrave |
| Dor (END) | 0–10 | Ausente · Leve · Moderada · Intensa · Insuportável |
| SpO₂ | 70–100 % | Hipox.Severa · Hipox.Grave · Hipox.Leve · Normal |
| **Prioridade** | **0–100** | **5 níveis Manchester** |

> *Mostrar: imagem `pertinencias.png` gerada pelo sistema*

---

## SLIDE 5 — Funções de Pertinência

### 📈 Representação Visual

> *Inserir imagem `results/pertinencias.png`*

**Pontos-chave a destacar:**
- SpO₂ tem direção **inversa**: valores altos = bom
- Bradicardia e Taquicardia Grave usam trapezoidais (platôs)
- Sobreposição entre termos adjacentes garante transições suaves

---

## SLIDE 6 — Base de Regras (18 regras)

### 📋 Grupos de Regras

| Grupo | Regras | Exemplo |
|---|---|---|
| Emergência | R1–R3 | SE SpO₂ é Hipoxemia Severa → Emergência |
| Muito Urgente | R4–R7 | SE FC é Bradicardia E SpO₂ é Hip.Leve → Muito Urgente |
| Urgente | R8–R11 | SE Dor é Insuportável E SpO₂ é Normal → Urgente ⚡ |
| Pouco Urgente | R12–R13 | SE FC Normal E Dor Moderada E SpO₂ Normal → Pouco Urgente |
| Não Urgente | R14–R15 | SE FC Normal E Dor Leve E SpO₂ Normal → Não Urgente |

⚡ = **Regra de conflito**: dor máxima com SpO₂ normal → Urgente (não Emergência)

---

## SLIDE 7 — Mecanismo de Inferência

### ⚙️ Pipeline Mamdani

```
Entradas crisp
     │
     ▼
[FUZZIFICAÇÃO]  → μ(FC), μ(Dor), μ(SpO₂)
     │
     ▼
[ATIVAÇÃO]  → α_k = min(μ_1, μ_2, μ_3)  [AND = mínimo]
     │
     ▼
[IMPLICAÇÃO]  → Recorte do conjunto de saída no nível α_k
     │
     ▼
[AGREGAÇÃO]  → máximo de todos os conjuntos recortados
     │
     ▼
[DEFUZZIFICAÇÃO]  → Centroide → score [0–100]
```

---

## SLIDE 8 — Resultados: Cenários de Teste

### 🧪 6 Cenários Validados

> *Inserir imagem `results/cenarios_teste.png`*

| ID | Situação | Score | Resultado |
|---|---|---|---|
| T1 | Sinais totalmente normais | 11,69 | 🔵 Não Urgente ✅ |
| T4 | Colapso cardiovascular | 84,38 | 🔴 Emergência ✅ |
| T5 | Bradicardia + hipoxemia leve | 68,72 | 🟠 Muito Urgente ✅ |
| T6 | Dor 9,5 + SpO₂ 99 % | 50,00 | 🟡 Urgente (conflito) ✅ |
| T7 | SpO₂ 72 % + FC e dor normais | 90,37 | 🔴 Emergência (R1 pura) ✅ |
| T8 | FC 160 + SpO₂ normal + dor leve | 50,00 | 🟡 Urgente (cobertura R17) ✅ |

---

## SLIDE 9 — Superfície de Controle

### 🌐 Visualização 3D (SpO₂ = 96 % fixado)

> *Inserir imagem `results/superficie_controle.png`*

**O que mostrar:**
- Superfície suave, sem "saltos" abruptos
- Gradiente monôtono: maior FC + maior Dor = maior Prioridade
- **Nota:** SpO₂ = 96 % (saudável) está fixado. Por isso o máximo visível não chega a Emergência — as regras de Emergência que dependem de SpO₂ baixa (R1, R2, R3) não são ativadas com SpO₂ normal. Para ver Emergência, é necessário fixar SpO₂ ≈ 87 %, o que eleva toda a superfície ao nível vermelho.

---

## SLIDE 10 — Demonstração ao Vivo

### 💻 Executando o Sistema

```bash
python src/fuzzy_triagem.py
```

**Inserir paciente T4 ao vivo:**
```
Frequência Cardíaca: 158
Nível de Dor: 8.5
Saturação SpO₂: 88
→ Score: 84.38 — EMERGÊNCIA 🔴
```

---

## SLIDE 11 — Análise Crítica e Limitações

### 🔍 O Sistema Funciona Bem Quando...
- Múltiplas variáveis indicam o mesmo nível de gravidade
- Casos fronteiriços — score contínuo evita decisões binárias abruptas

### ⚠️ Limitações Identificadas
1. Sem pressão arterial e temperatura corporal
2. Calibrado apenas para adultos
3. Base de regras não validada formalmente com especialistas
4. Não cobre saturação em altitude elevada

---

## SLIDE 12 — Conclusão e Próximos Passos

### ✅ O que foi entregue
- Sistema fuzzy Mamdani funcional com 3 entradas, **18 regras**, 5 termos de saída
- 8 cenários de teste com resultados clinicamente coerentes (incl. casos extremos)
- Código 100 % reprodutível, visualizações geradas automaticamente
- **Dashboard Streamlit interativo** (`dashboard.py`) — Opção B completa:
  ```bash
  pip install streamlit plotly pandas
  streamlit run dashboard.py
  ```

### 🚀 Trabalhos Futuros
- Validação com enfermeiros triagistas reais
- Inclusão de pressão arterial e temperatura
- Comparação Mamdani × TSK
- Interface web aprimorada com histórico de pacientes

---

*FuzzyTriage UPA | CC5MA | CESUPA 01/2026*
*Andrey Garcia · Everton Silva · Filipe Sucupira · Igor Vilhena*
