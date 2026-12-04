# UNIVERSIDADE FEDERAL DO TOCANTINS (UFT)
**Bacharelado Interdisciplinar em Inteligência Artificial — BIINAR**  
**Eixo II — Projeto Integrador II: Inteligência Tributária (SEFIN Palmas-TO) | Período 2026/2**

# DOCUMENTAÇÃO FINAL E PORTFÓLIO CONSOLIDADO — SITRIB (SPRINTS 1 A 5)
**Sistema de Inteligência Tributária para Priorização Administrativa da Dívida Ativa de Palmas-TO (Opção D)**

> **Portfólio Interativo Online (MVP Streamlit Cloud):** [`https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/`](https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/)  
> **Repositório Oficial do Portfólio (GitHub — Ludmylla Teixeira):** [`https://github.com/ludmyllateixeira-dot/projeto_integrador_II`](https://github.com/ludmyllateixeira-dot/projeto_integrador_II)  
> **Declaração de Escopo e Transparência:** Protótipo acadêmico avaliado sobre base sintética anonimizada (`data/divida_ativa_palmas.csv`, $n = 2.500$) e dados públicos de transparência/IBGE (`data/pronto/base_pronta.csv`, `58.557` registros mascarados), com **52/52 testes automatizados aprovados**. **Não validado em produção real da SEFIN Palmas-TO.**

---

## Ficha Institucional e Links Oficiais do Portfólio

| Item | Detalhamento Oficial |
|---|---|
| **Sistema / Produto** | **SITRIB** — Sistema de Inteligência Tributária (Priorização da Cobrança da Dívida Ativa de Palmas-TO — Opção D) |
| **Instituição / Curso** | Universidade Federal do Tocantins (UFT) — Bacharelado Interdisciplinar em Inteligência Artificial (BIINAR), Eixo II (2026/2) |
| **Coordenação Acadêmica** | Prof. Dr. David Nadler Prata |
| **Órgão Destinatário (Acadêmico)** | Secretaria Municipal de Finanças de Palmas-TO (SEFIN Palmas) |
| **Aplicação Web / Site Portfólio** | [`https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/`](https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/) |
| **Repositório Oficial (Ludmylla)** | [`https://github.com/ludmyllateixeira-dot/projeto_integrador_II`](https://github.com/ludmyllateixeira-dot/projeto_integrador_II) *(espelhado e sincronizado com [`24sofiabarros/projeto_integrador_II`](https://github.com/24sofiabarros/projeto_integrador_II))* |
| **Equipe Executora (5 Integrantes)** | • **Hyago Queiroz** (`2026111524`) — Product Owner (PO)<br>• **Vitória Alves** (`2026110968`) — Scrum Master (SM)<br>• **Sofia Barros** (`2026111954`) — Equipe Técnica<br>• **Ludmylla Teixeira** (`2026111870`) — Equipe Técnica<br>• **Maiara Ktidi Xerente** (`2026111868`) — Equipe Técnica |
| **Estado Atual do Portfólio** | Sprints 1 a 5 concluídas, testadas (`52/52` testes `unittest`) e publicadas no repositório Git e no Streamlit Cloud |

---

## 1. Guia Rápido de Acesso e Demonstração no Site Online (Portfólio Interativo)

O MVP interativo do **SITRIB** está publicado para avaliação ao vivo pela banca e pelo público no endereço:  
👉 **[https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/](https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/)**

### 1.1. Tela de Entrada, Privacidade (LGPD) e Credenciais Simuladas (`RF01`)
Ao acessar o site, o avaliador visualizará:
1. **Aviso de Cookies & Privacidade (LGPD — Lei nº 13.709/2018):** Banner inicial e modais interativos de preferências granulares (`sitrib_lgpd_consent`, separando *Estritamente necessários*, *Preferências* opt-in e *Estatísticas anônimas* opt-in) e **Termos de Uso (`v1.0`, atualizado em `01/12/2026`)** com 8 cláusulas de uso responsável e transparência. Nenhum cookie armazena CPF, nome ou dado pessoal de contribuinte.
2. **Acesso Simulado (`RF01` — RBAC + MFA mockado):** É possível entrar com **1 clique** pelos botões de acesso rápido (*🏛️ Gestor Fazendário*, *🕵️ Auditor Fiscal*, *👤 Cidadão*) ou informar uma das credenciais de demonstração (com bloqueio simulado após 3 tentativas inválidas):

| Perfil Simulado (`RF01`) | E-mail de Demonstração | Senha | Token MFA |
|---|---|---|---|
| **Gestor Fazendário** | `gestor.sefin@palmas.to.gov.br` | `sefin2026` | `123456` |
| **Auditor Fiscal** | `auditor.sefin@palmas.to.gov.br` | `sefin2026` | `123456` |
| **Cidadão / Contribuinte** | `cidadao@palmas.to.gov.br` | `palmas2026` | `123456` |

### 1.2. Roteiro das 5 Abas Funcionais no Painel Online (`app.py`)
Na barra lateral esquerda, o sistema carrega automaticamente o modelo campeão (`random_forest_debt_model.joblib`) e a base sintética calibrada (`data/divida_ativa_palmas.csv`), oferecendo filtros por tributo, região de Palmas-TO, tipo de pessoa, faixa de valor, tempo em dívida e situação de execução fiscal, além de gerenciador de Cookies e Termos de Uso. No corpo principal, exibem-se **5 KPIs executivos** e **5 abas integradas**:

1. **📋 Módulo 1: Ranking de Devedores**
   * Exibe o alerta de salvaguarda social *fail-closed* (indicando quantos registros estão elegíveis, protegidos pelo IPTU Social ou aguardando verificação cadastral).
   * Permite ordenar pelo **Score de Recuperabilidade** ou pela **Fila Priorizada Heap Máximo SEFIN ($O(\log n)$)** e filtrar por escopo de governança.
   * **Exportação Segura CSV:** O botão de download exporta exclusivamente registros confirmados como elegíveis, bloqueando protegidos e indeterminados via `exportar_ranking_cobranca_csv`.
   * **Raio-X Detalhado e Simulador Individual:** Exibe decomposição em barras dos 5 componentes do score, explicação local em linguagem acessível do modelo (`explicar_predicao_local_rf`, Art. 20 da LGPD) e simulador em tempo real com checkboxes para as **4 categorias do IPTU Social** (*Idoso*, *Aposentado*, *Pensionista*, *PCD Baixa Renda*) e *Elegibilidade Indeterminada*.
2. **🗺️ Módulo 2: Mapa de Calor de Inadimplência**
   * Renderização geoespacial em **PyDeck** com 3 modos (*Heatmap Density*, *Agrupamento Hexagonal 3D* e *ScatterplotLayer* por faixa de risco) sobre as macrorregiões de Palmas-TO, acompanhada de gráficos Plotly por macrorregião e Top 7 bairros/setores.
3. **💰 Módulo 3: Projeção de Arrecadação**
   * Simulador financeiro interativo do **Programa REFIS Palmas**, calculando cenários **Conservador (-20%)**, **Realista (Alvo)** e **Otimista (+25%)**, renúncia fiscal estimada, gráfico comparativo por faixa, curva de sensibilidade ao desconto e exportação CSV (`RF09`).
4. **🛡️ Governança, Fairness & Auditoria (Sprint 5)**
   * Apresenta a partição temporal *anti-data leakage* (`<= 2022`, `2023`, `2024`), tabela comparativa e matrizes de confusão dos 4 modelos (`models/model_metrics.json`), formulação matemática do Score, tabelas de **Fairness** (Paridade Demográfica e Igualdade de Oportunidade por renda e região de `docs/auditoria_fairness_resultados.json`), Top 10 *Permutation Importance*, diretrizes de proteção do IPTU Social e painel completo de **Política de Cookies LGPD e Termos de Uso (`v1.0`)**.
5. **🚧 Protótipos Complementares (`RF03`–`RF10`)**
   * Demonstra, sobre dados simulados em sessão, os fluxos complementares previstos na Sprint 1: **Cruzamento & Alertas (`RF03`/`RF04`)**, **Minuta de Notificação Fiscal (`RF07`)** com bloqueio *fail-closed* para protegidos/pendentes, **Portal do Cidadão (`RF08`)** com Guia DAM/PIX ilustrativa e abertura de protocolo, e **Trilha de Auditoria LGPD (`RF10`)** com registro ISO-8601 das ações da sessão.

---

## 2. Arquitetura Geral e Consolidação Técnica (Sprints 1 a 5)

### 2.1. Sprint 1 — Setup Ágil e Engenharia de Requisitos
* **Escopo:** Definição dos papéis ágeis (PO Hyago Queiroz e SM Vitória Alves), matriz de priorização MoSCoW, **10 Requisitos Funcionais (`RF01`–`RF10`)**, **5 Requisitos Não Funcionais (`RNF01`–`RNF05`)** e modelagem inicial em UML ([`docs/diagrama_casos_uso.png`](./diagrama_casos_uso.png), [`docs/diagrama_classes.md`](./diagrama_classes.md) e [`docs/Diagrama SITRIB.png`](./Diagrama%20SITRIB.png)).

### 2.2. Sprint 2 — Banco de Dados 3FN, Estruturas de Dados e Integração de APIs
* **Persistência Relacional 3FN ([`src/banco/schema_3fn.sql`](../src/banco/schema_3fn.sql)):** Modelagem PostgreSQL normalizada com integridade referencial (`ON DELETE RESTRICT ON UPDATE CASCADE`) nas tabelas `contribuinte` (incluindo `isencao_iptu_social`), `imovel` e `divida_ativa` (`CHECK` para `IPTU`, `ISS`, `ITBI`, `TAXAS` e `score_recuperabilidade` entre `0` e `100`), acompanhada de [`seed_piloto.sql`](../src/banco/seed_piloto.sql), [`consultas_validacao.sql`](../src/banco/consultas_validacao.sql) e [`docs/diagrama_er.png`](./diagrama_er.png).
* **Estruturas de Dados em Memória ([`src/estruturas/arquitetura_dados.py`](../src/estruturas/arquitetura_dados.py) e [`docs/arquitetura_dados.md`](./arquitetura_dados.md)):**
  * `GrafoRelacoesTributarias`: Busca em Largura (BFS) em $O(V + E)$ para mapeamento de grupos econômicos e vínculos entre contribuintes e imóveis.
  * `FilaCobrancaHeap`: Max-Heap binário via `heapq` em $O(\log N)$ com exclusão obrigatória de protegidos do IPTU Social e casos indeterminados (*fail-closed*).
  * `TabelaHashInscricoes`: Encadeamento direto (*Separate Chaining*) para indexação e busca em $O(1)$ médio por inscrição imobiliária.
* **Arquitetura de Integração ([`docs/integracao_api.md`](./integracao_api.md)):** Especificação de fluxos com Bearer Token, segredos isolados em `.env` ([`.env.example`](../.env.example)), TLS 1.3 e tratamento de HTTP `401`/`403`.

### 2.3. Sprint 3 — Coleta Automatizada, Pipeline ETL e Análise Exploratória (EDA)
* **Coleta REST e Anonimização ([`src/coleta/coleta_api.py`](../src/coleta/coleta_api.py)):** Classe `ColetorAPISefin` com Bearer Token, paginação automática, *rate-limit* mínimo de `1,0s`, servidor mock local e anonimização LGPD em memória antes da gravação em disco (expurgo de `telefone`, `celular`, `whatsapp` e `email`, e mascaramento de CPF/CNPJ), validada por `11` testes em [`tests/test_coleta.py`](../tests/test_coleta.py).
* **Pipeline ETL + IBGE ([`src/etl/etl_sefin.py`](../src/etl/etl_sefin.py) e [`src/etl/enriquecimento_ibge.py`](../src/etl/enriquecimento_ibge.py)):** Fluxo `extrair → transformar → enriquecer → engenharia_atributos → carregar_postgres`, gerando `data/limpo/base_limpa.csv` e `data/pronto/base_pronta.csv` (**58.557 registros**) enriquecidos com [`data/bruto/ibge_setores_palmas.csv`](../data/bruto/ibge_setores_palmas.csv) e protegidos pela função `_mascarar_cpf_cnpj_lgpd`.
* **EDA Geoespacial:** Notebook [`notebooks/eda_inadimplencia.ipynb`](../notebooks/eda_inadimplencia.ipynb), relatório [`docs/relatorio_eda_inadimplencia.md`](./relatorio_eda_inadimplencia.md) / [`.html`](./relatorio_eda_inadimplencia.html) e mapa interativo Leaflet em [`docs/mapa_inadimplencia_palmas.html`](./mapa_inadimplencia_palmas.html).

### 2.4. Sprint 4 — Modelos Preditivos, Scoring e Pipeline de Inferência
* **Base de Treino e Partição Temporal *Anti-Data Leakage* ([`models/train_models.py`](../models/train_models.py) e [`notebooks/sprint4_modelos_ia_scoring.ipynb`](../notebooks/sprint4_modelos_ia_scoring.ipynb)):**
  * Base sintética anonimizada [`data/divida_ativa_palmas.csv`](../data/divida_ativa_palmas.csv) (`2.500` registros sintéticos de `2019` a `2024`; `13` features de entrada: `6` numéricas e `7` categóricas; alvo `target_recuperavel = 1` se `score_recuperabilidade >= 50.0`).
  * **Treino (`ano_inscricao <= 2022`):** `1.631` registros (`872` positivos / `759` negativos).
  * **Validação Temporal (`ano_inscricao == 2023`):** `510` registros (`414` positivos / `96` negativos) — reservada para validação sem busca automatizada adicional de hiperparâmetros.
  * **Teste Temporal (`ano_inscricao >= 2024`):** `359` registros (`335` positivos [93,31%] / `24` negativos [6,69%]).
* **Desempenho Verificado no Teste Temporal `2024` (`models/model_metrics.json`):**

| Modelo Serializado em `/models` | Acurácia | Precisão | Recall | F1-Score | ROC-AUC | Matriz de Confusão `[[VN, FP], [FN, VP]]` |
|---|---:|---:|---:|---:|---:|---|
| Regressão Logística (Baseline) | `93,87%` | `95,10%` | `98,51%` | `96,77%` | `0,9077` | `[[7, 17], [5, 330]]` |
| Árvore de Decisão (Baseline) | `81,06%` | `99,63%` | `80,00%` | `88,74%` | `0,8894` | `[[23, 1], [67, 268]]` |
| **Random Forest (Campeão no Pipeline)** | **`85,52%`** | **`98,96%`** | **`85,37%`** | **`91,67%`** | **`0,9154`** | **`[[21, 3], [49, 286]]`** |
| XGBoost (Gradient Boosting) | `89,42%` | `97,14%` | `91,34%` | `94,15%` | `0,8948` | `[[15, 9], [29, 306]]` |

* **Motor de Scoring (`src/scoring/recuperabilidade.py`) e Orquestração (`src/pipeline/carregamento_inferencia.py`):**
  * Converte $P(\text{recuperação}) = 1 - P(\text{inadimplência})$ e atributos materiais ($I_{\text{material}}$: antiguidade, faixa de valor, garantias/contato e renda setorial IBGE) em $S = 0.50 \times (100 \times P_{\text{recup}}) + 0.50 \times I_{\text{material}} \in [0, 100]$, classificando em **Alta** ($S \ge 68,0$), **Média** ($42,0 \le S < 68,0$) e **Baixa** ($S < 42,0$).
  * `GerenciadorModelos` valida integridade dos modelos via hash **SHA-256** (`random_forest_debt_model.joblib`, `815,5 KB`, prefixo `a1f6da3599ec`), e `PipelineInferencia` executa saneamento, predição, filtragem social e ordenação Heap.

### 2.5. Sprint 5 — Governança, Ética, Fairness, LGPD e Proteção do IPTU Social
* **E1 — Model Card ([`docs/MODEL_CARD.md`](./MODEL_CARD.md)):** 17 seções no formato Mitchell et al. (2019), detalhando finalidade, 3 aplicações permitidas, 5 usos proibidos, importância global das 13 features, sub-representações (ex.: apenas `24` negativos no teste 2024; `0` negativos em `Acima de 10 SM`; `n=20` em `Setor Taquari`), vieses e procedimento de contestação (Art. 20 LGPD).
* **E2 — Relatório de Impacto Algorítmico ([`docs/RIA.md`](./RIA.md) e [`src/auditoria/fairness_explicabilidade.py`](../src/auditoria/fairness_explicabilidade.py)):**
  * *Seção 1 (LGPD):* Inventário das 3 camadas de dados, classificação de `pcd_baixa_renda` como **Dado Pessoal Sensível** (Art. 5º, II e Art. 11 da LGPD), mascaramento estendido ao ETL (`_mascarar_cpf_cnpj_lgpd`), Cookies LGPD e Termos de Uso `v1.0` no Streamlit, e transparência sobre controlador/DPO, base legal PGM/SEFIN e prazos de retenção marcados como `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`.
  * *Seção 2 (Fairness):* Auditoria reprodutível ([`docs/auditoria_fairness_resultados.json`](./auditoria_fairness_resultados.json)) sobre `random_forest_debt_model.joblib`:
    * Por **`faixa_renda`** (Teste 2024, $n=359$): Paridade Demográfica varia de `97,22%` (`Acima de 10 SM`) a `61,73%` (`Até 2 SM`) — disparidade de **35,49 p.p.** (razão `0,6350`); Igualdade de Oportunidade (TPR) varia de `97,22%` a `75,81%` — disparidade de **21,41 p.p.** (razão `0,7798`). Na sensibilidade `2023–2024` ($n=869$), a disparidade persiste (`36,81 p.p.` em DP e `26,66 p.p.` em TPR). Causa raiz: `faixa_renda` possui a maior *Permutation Importance* (`0,0957`) e foi penalizada/bonificada explicitamente no gerador sintético (`generate_synthetic_data.py`).
    * Por **`regiao`** (Teste 2024): DP varia de `85,96%` (`Região Sul (Taquaralto)`) a `70,00%` (`Setor Taquari`, $n=20$) — disparidade de **15,96 p.p.**; TPR varia de `89,09%` a `73,68%` — **15,41 p.p.**
    * *Subgrupos sem denominador válido* (como `Acima de 10 SM` com `0` negativos para FPR/ROC-AUC) são marcados como `Não Avaliáveis` (`null`), nunca convertidos em zero.
  * *Seção 3 (Direito à Explicação — Art. 20 LGPD):* Decomposição local exata nos caminhos das 150 árvores (*Tree Path / Saabas*, erro de reconstrução `0,0`) via `explicar_predicao_local_rf`, validada nos casos sintéticos `SEFIN-PMW-100801` ($P = 99,64\%$, `classe_predita = 1`, `target_real = 1`) e `SEFIN-PMW-101456` ($P = 17,85\%$, falso negativo frente a `target_real = 1`), e exibida ao vivo no Streamlit.
  * *Seção 4 (Impactos Sociais):* Declaração explícita de que o score não constitui prova de fraude ou má-fé, exigência de revisão humana (*human-in-the-loop*) e recomendação de auditoria trimestral + extraordinária.
* **E3 — Proteção Formal do IPTU Social ([`src/scoring/protecao_social.py`](../src/scoring/protecao_social.py) e [`tests/test_iptu_social.py`](../tests/test_iptu_social.py)):** Exclusão formal de **idosos, aposentados, pensionistas e pessoas com deficiência de baixa renda** e trava *fail-closed* (`PENDENTE_VERIFICACAO` para dados ausentes ou indeterminados) aplicada no scoring, `FilaCobrancaHeap`, `PipelineInferencia`, exportação CSV, CLI (`src/main.py`) e Streamlit (`app.py`), comprovada por **10 testes dedicados**.

---

## 3. Qualidade, Testes Automatizados e Transparência de Limitações

### 3.1. Suíte de Testes Automatizados (`52/52` Aprovados)
Executada com `python -m unittest discover -s tests -v`:

| Arquivo de Teste | Quantidade | Escopo Validado |
|---|---:|---|
| [`tests/test_coleta.py`](../tests/test_coleta.py) | 11 | Autenticação HTTP 401/403/200, paginação, *rate-limit*, servidor mock e anonimização/expurgo LGPD |
| [`tests/test_scoring.py`](../tests/test_scoring.py) | 11 | Diferenciação $P(\text{inadimplência}) + P(\text{recuperação}) = 1$, faixas, proteção social e resiliência a `NaN` |
| [`tests/test_pipeline_inferencia.py`](../tests/test_pipeline_inferencia.py) | 10 | Cache SHA-256, singleton, saneamento de schema, inferência RF/XGB e fila `FilaCobrancaHeap` |
| [`tests/test_iptu_social.py`](../tests/test_iptu_social.py) | 10 | Exclusão de Idoso, Aposentado, Pensionista, PCD baixa renda, múltiplas categorias, *fail-closed*, ranking e exportação CSV |
| [`tests/test_integracao_mvp.py`](../tests/test_integracao_mvp.py) | 5 | Integração completa pipeline + Heap + CSV + mascaramento LGPD de `base_pronta.csv` |
| [`tests/test_fairness_explicabilidade.py`](../tests/test_fairness_explicabilidade.py) | 5 | Paridade Demográfica, Igualdade de Oportunidade, subgrupos não avaliáveis (`None`), importância global e reconstrução local exata |
| **Total** | **52** | **100% aprovados em execução reprodutível** |

### 3.2. Escopo Real vs. Protótipo Simulado (Honestidade Técnica)
* **Funcional sobre base sintética calibrada:** Ingestão mock/REST e ETL (`src/coleta`, `src/etl`), treinamento e comparação dos 4 modelos (`models/`), Scoring de Recuperabilidade, proteção *fail-closed* do IPTU Social, fila Heap $O(\log n)$, auditoria de fairness/explicabilidade e módulos analíticos do Streamlit (`Módulo 1`, `Módulo 2`, `Módulo 3` e aba `Governança, Fairness & Auditoria`).
* **Protótipos simulados em sessão no MVP (`app.py`):** Login RBAC/MFA (`RF01`), Cruzamento e Alertas (`RF03`/`RF04`), Minuta de Notificação em texto (`RF07`), Portal do Cidadão (`RF08`) e Trilha de Auditoria em `st.session_state` (`RF10`).
* **Pendências para adoção em produção real pela SEFIN Palmas-TO:** Validação e retreinamento com dados históricos reais da SEFIN (avaliando remoção de `faixa_renda` e proxies territoriais diretos), confirmação institucional de regras jurídicas do IPTU Social, definição oficial de Controlador/DPO, base legal formal (PGM/SEFIN) e prazos de retenção LGPD (`PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`), além de autenticação Gov.br/AD, conexão com PostgreSQL real e emissão oficial de PDF/DAM bancário.

---

## 4. Índice de Artefatos e Execução Local

### 4.1. Principais Documentos do Portfólio (`/docs` e Raiz)
* **Visão Geral e Guia Completo do Repositório:** [`README.md`](../README.md)
* **Documentação Final e Portfólio Consolidado (este arquivo):** [`docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md`](./DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md) | [`docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.pdf`](./DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.pdf)
* **Documento Consolidado da Sprint 5:** [`docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md`](./ENTREGA_SPRINT5_GOVERNANCA_ETICA.md) | [`docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.pdf`](./ENTREGA_SPRINT5_GOVERNANCA_ETICA.pdf)
* **Model Card (Sprint 5 — E1):** [`docs/MODEL_CARD.md`](./MODEL_CARD.md)
* **Relatório de Impacto Algorítmico — RIA (Sprint 5 — E2):** [`docs/RIA.md`](./RIA.md)
* **Evidências Numéricas de Fairness e Explicabilidade:** [`docs/auditoria_fairness_resultados.json`](./auditoria_fairness_resultados.json)
* **Auditoria de Product Owner e Relatório de Execução:** [`docs/BACKLOG_PO_SPRINT5.md`](./BACKLOG_PO_SPRINT5.md) | [`docs/RELATORIO_EXECUCAO_SPRINT5.md`](./RELATORIO_EXECUCAO_SPRINT5.md) | [`docs/diario_de_bordo_sprint5.md`](./diario_de_bordo_sprint5.md)
* **Sprints 2 a 4:** [`docs/resumo_entregas_sprint2.md`](./resumo_entregas_sprint2.md), [`docs/arquitetura_dados.md`](./arquitetura_dados.md), [`docs/integracao_api.md`](./integracao_api.md), [`docs/relatorio_eda_inadimplencia.md`](./relatorio_eda_inadimplencia.md) e [`docs/relatorio_sprint4_modelos_mvp.md`](./relatorio_sprint4_modelos_mvp.md)

### 4.2. Comandos para Reprodução Local
```powershell
# 1. Instalar dependências em ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Executar toda a suíte de testes automatizados (52 testes)
python -m unittest discover -s tests -v

# 3. Reproduzir auditoria de fairness e explicabilidade local
python -m src.auditoria.fairness_explicabilidade

# 4. Executar o painel MVP Streamlit localmente (também publicado no Streamlit Cloud)
streamlit run app.py
```
