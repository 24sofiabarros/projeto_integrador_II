# Projeto Integrador II (SITRIB) - Sistema de Inteligência Tributária

Repositório oficial de desenvolvimento do **SITRIB (Sistema de Inteligência Tributária da Secretaria Municipal de Finanças de Palmas-TO)**, desenvolvido pela equipe acadêmica no âmbito do Projeto Integrador II — Bacharelado Interdisciplinar em Inteligência Artificial (UFT / BIINAR).

> **Status do Projeto (Fechamento Sprint 5 — Governança e Ética):** Portfólio revisado, Model Card ([`docs/MODEL_CARD.md`](./docs/MODEL_CARD.md)), Relatório de Impacto Algorítmico ([`docs/RIA.md`](./docs/RIA.md)), proteção formal do IPTU Social e auditoria de fairness implementados sobre dados sintéticos calibrados. **Não validado em produção real.**

---

## 1. Visão Geral Executiva do Produto (Portfólio Revisado — Sprint 5)

### 1.1. Descrição e Objetivo do Produto
O **SITRIB** é um protótipo de sistema de inteligência tributária voltado ao apoio à priorização administrativa da cobrança da **Dívida Ativa do Município de Palmas-TO** (IPTU, ISSQN, ITBI, Taxas e Multas). O sistema combina coleta/ETL de dados públicos, banco relacional em 3ª Forma Normal (3FN), estruturas de dados clássicas (Grafo BFS, Tabela Hash e Heap Máximo), modelos supervisionados de classificação e um motor de **Scoring de Recuperabilidade** com **exclusão formal dos beneficiários do IPTU Social**.

### 1.2. Arquitetura do Sistema
1. **Camada de Ingestão e ETL:** [`src/coleta/coleta_api.py`](./src/coleta/coleta_api.py) (cliente REST com Bearer Token, paginação, rate-limit >= 1,0s e anonimização LGPD) e [`src/etl/etl_sefin.py`](./src/etl/etl_sefin.py) (limpeza, mascaramento de CPF/CNPJ, engenharia de atributos e enriquecimento IBGE).
2. **Camada de Persistência e Estruturas:** DDL 3FN PostgreSQL em [`src/banco/schema_3fn.sql`](./src/banco/schema_3fn.sql) e estruturas em memória em [`src/estruturas/arquitetura_dados.py`](./src/estruturas/arquitetura_dados.py).
3. **Camada Preditiva (`/models`):** Pipeline `scikit-learn` (`StandardScaler` + `OneHotEncoder` + `RandomForestClassifier` campeão, além de `XGBClassifier`, `LogisticRegression` e `DecisionTreeClassifier`), treinados com split temporal anti-leakage (`models/train_models.py`).
4. **Camada de Scoring e Proteção Social:** [`src/scoring/protecao_social.py`](./src/scoring/protecao_social.py) e [`src/scoring/recuperabilidade.py`](./src/scoring/recuperabilidade.py) — convertem probabilidades em score ($0$ a $100$) e impõem trava *fail-closed* para **idosos, aposentados, pensionistas, pessoas com deficiência de baixa renda** e casos com elegibilidade indeterminada.
5. **Camada de Orquestração e Auditoria:** [`src/pipeline/carregamento_inferencia.py`](./src/pipeline/carregamento_inferencia.py) (cache SHA-256, inferência, fila Heap e exportação segura) e [`src/auditoria/fairness_explicabilidade.py`](./src/auditoria/fairness_explicabilidade.py) (Paridade Demográfica, Igualdade de Oportunidade e explicabilidade global/local).
6. **Camada de Apresentação (MVP e CLI):** [`app.py`](./app.py) (Streamlit interativo com 4 módulos) e [`src/main.py`](./src/main.py).

### 1.3. Tecnologias Utilizadas
- **Linguagem:** Python 3.12+ (ambiente atual validado em Python 3.14)
- **Ciência de Dados e ML:** `pandas`, `numpy`, `scikit-learn`, `xgboost`, `joblib`
- **Visualização e MVP Web:** `streamlit`, `plotly`, `pydeck`, Leaflet.js (mapa estático EDA)
- **Ingestão e Configuração:** `requests`, `python-dotenv`
- **Persistência (DDL/SQL):** PostgreSQL (scripts DDL/DML em `src/banco/`)
- **Testes:** `unittest` (biblioteca padrão Python)

### 1.4. Estrutura de Diretórios
```text
projeto_integrador_II/
├── app.py                              # Painel MVP interativo em Streamlit
├── main / src/main.py                  # Ponto de entrada CLI e inicializador do painel
├── requirements.txt                    # Dependências Python do projeto
├── .env.example                        # Modelo seguro de variáveis de ambiente
├── data/
│   ├── generate_synthetic_data.py      # Gerador sintético anonimizado (Palmas-TO)
│   ├── divida_ativa_palmas.csv         # Base sintética (2.500 registros) usada no ML/MVP
│   ├── bruto/ibge_setores_palmas.csv   # Indicadores socioeconômicos IBGE por setor
│   ├── limpo/base_limpa.csv            # Saída intermediária higienizada (ETL)
│   └── pronto/base_pronta.csv          # Saída final enriquecida (ETL)
├── docs/
│   ├── MODEL_CARD.md                   # Model Card completo (Sprint 5 - E1)
│   ├── RIA.md                          # Relatório de Impacto Algorítmico (Sprint 5 - E2)
│   ├── BACKLOG_PO_SPRINT5.md           # Matriz de rastreabilidade e backlog do PO
│   ├── RELATORIO_EXECUCAO_SPRINT5.md   # Relatório técnico de execução da Sprint 5
│   ├── auditoria_fairness_resultados.json # Métricas reprodutíveis de fairness/explicação
│   └── ...                             # Diagramas UML/ER, EDA e relatórios Sprints 1–4
├── models/
│   ├── train_models.py                 # Treinamento com split temporal e serialização
│   ├── model_metrics.json              # Métricas comparativas no teste temporal 2024
│   └── *.joblib                        # Modelos serializados (RF campeão, XGB, Baselines)
├── notebooks/
│   └── eda_inadimplencia.ipynb         # Análise Exploratória de Dados (Sprint 3)
├── src/
│   ├── auditoria/                      # Fairness e explicabilidade global/local (Sprint 5)
│   ├── banco/                          # Scripts DDL 3FN, seed piloto e queries SQL
│   ├── coleta/                         # Coletor REST SEFIN + anonimização LGPD + mock
│   ├── estruturas/                     # Grafo BFS, Heap Máximo e Tabela Hash
│   ├── etl/                            # Pipeline ETL e enriquecimento IBGE
│   ├── pipeline/                       # Carregamento, inferência, fila e exportação segura
│   └── scoring/                        # Scoring de recuperabilidade e proteção IPTU Social
└── tests/                              # Suítes automatizadas unittest
