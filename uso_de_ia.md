# 🤖 Declaração de Uso de Inteligência Artificial Gerativa

Este documento cumpre as exigências acadêmicas da disciplina **Inteligência Artificial e Computacional (0700M8)** do **CESUPA** (Semestre 01/2026 - Turma CC5MA), sob orientação do **Prof. Daniel Leal Souza**, formalizando a transparência e a responsabilidade no uso de ferramentas baseadas em IA no desenvolvimento do projeto **FuzzyTriage UPA**.

---

## 📋 Tabela de Declaração Obrigatória

| Ferramenta / Modelo | Finalidade Específica | Prompt Resumido Utilizado | Revisão Crítica e Intervenção Humana Realizada |
| :--- | :--- | :--- | :--- |
| **Claude (Anthropic)** | Estruturação e geração de relatórios técnicos, esqueleto do código de inferência e redação inicial do `README.md`. | *"Atue como Engenheiro de IA especialista em Sistemas Fuzzy. Desenvolva documentação completa para projeto acadêmico sobre triagem fuzzy em UPA com 3 entradas (FC, Dor, SpO₂), 18 regras, código executável e cenários de teste."* | Todos os parâmetros gerados foram confrontados com protocolos clínicos reais (Protocolo Manchester). O código foi depurado para eliminar inconsistências de sintaxe com o `scikit-fuzzy` e a base de regras foi refinada manualmente para garantir coerência lógica de coberturas médicas. |
| **GitHub Copilot** | Autocomplemento em tempo real (`inline completion`) do código fonte (`src/fuzzy_triagem.py`) e do painel dinâmico (`dashboard.py`). | *(Sem prompt direto; sugestões geradas contextualmente durante a digitação).* | Análise linha por linha das sugestões aceitas. Nenhuma linha ou bloco lógico de código foi inserido sem validação manual prévia quanto à lógica de matrizes do `numpy` e renderização de gráficos em 3D do `Plotly` e `Matplotlib`. |

---

## 🛠️ Intervenção, Validação e Refinamento Humano

Embora as ferramentas de IA Generativa tenham acelerado o processo de estruturação de documentos e fornecido o esqueleto inicial do código, a engenharia final, a validação do modelo e a integridade clínica do sistema foram asseguradas estritamente pela equipe humana. As principais contribuições humanas incluem:

1. **Validação Clínica e Parametrizada**: Verificação das faixas e limites das funções de pertinência (Bradicardia, Taquicardia, Hipoxemia Grave, etc.) contra diretrizes médicas estabelecidas, adaptando as curvas trapezoidais e triangulares geradas pela IA para espelhar a criticidade real de um pronto-socorro.
2. **Correção da Base de Regras**: Modificação manual de regras que geravam contradições na saída e inclusão das regras de cobertura **R16 a R18**, eliminando "pontos cegos" de inferência de controle onde o motor retornava erro por falta de ativação de termos.
3. **Refinamento de Código e Fallback**: Implementação de tratamento de exceções robusto no motor de inferência Mamdani, definindo regras de fallback para o cálculo do *centroid* em cenários clínicos limítrofes ou de conflito severo (como o cenário de teste T6).
4. **Execução e Análise dos Cenários de Teste**: Execução e validação individual de cada um dos 8 cenários experimentais (T1 a T8). Os outputs numéricos calculados pelo `scikit-fuzzy` foram verificados manualmente para garantir que a classificação estivesse no intervalo correto da escala Manchester (por exemplo, assegurando que o cenário de Hipoxemia Pura T7 computasse rigorosamente como Emergência - 🔴 Vermelho).

---

## ⚖️ Compromisso Ético e Autoria

A equipe assume total responsabilidade técnica, acadêmica e ética pelo código e documentações geradas. O uso de IA generativa foi adotado como um acelerador de produtividade para design de código e formatação técnica, sendo supervisionado ativamente por engenharia reversa e validação científica humana.

---
*Belém (PA), 11 de Junho de 2026.* **Grupo de Desenvolvimento FuzzyTriage UPA — Turma CC5MA / CESUPA**
