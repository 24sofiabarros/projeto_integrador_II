# Projeto Integrador II (SITRIB) - Sistema de Inteligência Tributária

Repositório oficial de desenvolvimento do **SITRIB (Sistema de Inteligência Tributária da Secretaria Municipal de Finanças de Palmas-TO)**, desenvolvido pela equipe acadêmica no âmbito do Projeto Integrador II — Bacharelado Interdisciplinar em Inteligência Artificial (UFT / BIINAR).

> **🌐 Portfólio & Demonstração Online (MVP Streamlit Cloud):** https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/  
> **💻 Repositório do Portfólio (Ludmylla Teixeira):** https://github.com/ludmyllateixeira-dot/projeto_integrador_II *(sincronizado com https://github.com/24sofiabarros/projeto_integrador_II)*  
> **📘 Documentação Final Consolidada (Sprints 1–5):** [`docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md`](./docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md) | [`docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.pdf`](./docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.pdf)
>
> **Status do Projeto (Fechamento Sprint 5 — Governança e Ética):** Portfólio revisado, Model Card ([`docs/MODEL_CARD.md`](./docs/MODEL_CARD.md)), Relatório de Impacto Algorítmico ([`docs/RIA.md`](./docs/RIA.md)), documento consolidado da Sprint 5 ([`docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md`](./docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md) / [PDF](./docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.pdf)), proteção formal do IPTU Social, auditoria de fairness e interface Streamlit com Política de Cookies LGPD e Termos de Uso (`v1.0`) implementados sobre dados sintéticos calibrados (**52/52 testes automatizados aprovados**). **Não validado em produção real.**

---

## 1. Visão Geral Executiva do Produto (Portfólio Revisado — Sprint 5)

### 1.1. Descrição e Objetivo do Produto
O **SITRIB** é um protótipo de sistema de inteligência tributária voltado ao apoio à priorização administrativa da cobrança da **Dívida Ativa do Município de Palmas-TO** (IPTU, ISSQN, ITBI, Taxas e Multas). O sistema combina coleta/ETL de dados públicos, banco relacional em 3ª Forma Normal (3FN), estruturas de dados clássicas (Grafo BFS, Tabela Hash e Heap Máximo), modelos supervisionados de classificação e um motor de **Scoring de Recuperabilidade** com **exclusão formal dos beneficiários do IPTU Social**.

### 1.2. Arquitetura do Sistema
1. **Camada de Ingestão e ETL:** [`src/coleta/coleta_api.py`](./src/coleta/coleta_api.py) (cliente REST com Bearer Token, paginação, rate-limit >= 1,0s e anonimização LGPD) e [`src/etl/etl_sefin.py`](./src/etl/etl_sefin.py) (limpeza, mascaramento de CPF/CNPJ via `_mascarar_cpf_cnpj_lgpd`, engenharia de atributos e enriquecimento IBGE).
2. **Camada de Persistência e Estruturas:** DDL 3FN PostgreSQL em [`src/banco/schema_3fn.sql`](./src/banco/schema_3fn.sql) e estruturas em memória em [`src/estruturas/arquitetura_dados.py`](./src/estruturas/arquitetura_dados.py).
3. **Camada Preditiva (`/models`):** Pipeline `scikit-learn` (`StandardScaler` + `OneHotEncoder` + `RandomForestClassifier` campeão, além de `XGBClassifier`, `LogisticRegression` e `DecisionTreeClassifier`), treinados com split temporal anti-leakage ([`models/train_models.py`](./models/train_models.py)).
4. **Camada de Scoring e Proteção Social:** [`src/scoring/protecao_social.py`](./src/scoring/protecao_social.py) e [`src/scoring/recuperabilidade.py`](./src/scoring/recuperabilidade.py) — convertem probabilidades em score ($0$ a $100$) e impõem trava *fail-closed* para **idosos, aposentados, pensionistas, pessoas com deficiência de baixa renda** e casos com elegibilidade indeterminada.
5. **Camada de Orquestração e Auditoria:** [`src/pipeline/carregamento_inferencia.py`](./src/pipeline/carregamento_inferencia.py) (cache SHA-256, inferência, fila Heap e exportação segura) e [`src/auditoria/fairness_explicabilidade.py`](./src/auditoria/fairness_explicabilidade.py) (Paridade Demográfica, Igualdade de Oportunidade e explicabilidade global/local).
6. **Camada de Apresentação (MVP e CLI):** [`app.py`](./app.py) (Streamlit interativo com gate de login simulado `RF01`, Política de Cookies LGPD + Termos de Uso `v1.0` e **5 abas funcionais**: Ranking de Devedores, Mapa de Calor, Projeção de Arrecadação REFIS, Governança/Fairness/Auditoria Sprint 5 e Protótipos Complementares `RF03`–`RF10`) e [`src/main.py`](./src/main.py).

### 1.3. Tecnologias Utilizadas
* **Linguagem:** Python 3.12+ (ambiente atual validado em Python 3.14)
* **Ciência de Dados e ML:** `pandas`, `numpy`, `scikit-learn`, `xgboost`, `joblib`
* **Visualização e MVP Web:** `streamlit`, `plotly`, `pydeck`, Leaflet.js (mapa estático EDA)
* **Ingestão e Configuração:** `requests`, `python-dotenv`
* **Persistência (DDL/SQL):** PostgreSQL (scripts DDL/DML em `src/banco/`)
* **Testes:** `unittest` (biblioteca padrão Python — 52 testes em 6 suítes)

### 1.4. Estrutura de Diretórios
```text
projeto_integrador_II/
├── app.py                                      # Painel MVP interativo em Streamlit (5 abas + Login RF01 + Cookies/Termos LGPD)
├── requirements.txt                            # Dependências Python do projeto
├── .env.example                                # Modelo seguro de variáveis de ambiente
├── data/
│   ├── generate_synthetic_data.py              # Gerador sintético anonimizado (Palmas-TO)
│   ├── divida_ativa_palmas.csv                 # Base sintética (2.500 registros) usada no ML/MVP
│   ├── bruto/ibge_setores_palmas.csv           # Indicadores socioeconômicos IBGE por setor
│   ├── limpo/base_limpa.csv                    # Saída intermediária higienizada e mascarada (58.557 registros)
│   └── pronto/base_pronta.csv                  # Saída final enriquecida e mascarada (58.557 registros)
├── docs/
│   ├── DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md  # Documentação Final & Portfólio Consolidado (Sprints 1–5)
│   ├── DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.pdf # Versão PDF institucional do Portfólio Final
│   ├── MODEL_CARD.md                           # Model Card completo (Sprint 5 - E1)
│   ├── RIA.md                                  # Relatório de Impacto Algorítmico (Sprint 5 - E2)
│   ├── ENTREGA_SPRINT5_GOVERNANCA_ETICA.md     # Documento consolidado de entrega da Sprint 5 (Markdown)
│   ├── ENTREGA_SPRINT5_GOVERNANCA_ETICA.pdf    # Documento consolidado de entrega da Sprint 5 (PDF institucional)
│   ├── auditoria_fairness_resultados.json      # Métricas reprodutíveis de fairness/explicação
│   ├── BACKLOG_PO_SPRINT5.md                   # Matriz de rastreabilidade e backlog do PO
│   ├── RELATORIO_EXECUCAO_SPRINT5.md           # Relatório técnico de execução da Sprint 5
│   ├── diario_de_bordo_sprint5.md              # Diário de bordo e cerimônias da Sprint 5
│   └── ...                                     # Diagramas UML/ER, EDA (HTML/MD), mapa Leaflet e relatórios Sprints 2–4
├── models/
│   ├── train_models.py                         # Treinamento com split temporal e serialização
│   ├── model_metrics.json                      # Métricas comparativas no teste temporal 2024
│   └── *.joblib                                # Modelos serializados (RF campeão, XGB, Baselines)
├── notebooks/
│   ├── eda_inadimplencia.ipynb                 # Análise Exploratória de Dados (Sprint 3)
│   └── sprint4_modelos_ia_scoring.ipynb        # Trilha de treino, avaliação e scoring (Sprint 4)
├── src/
│   ├── main.py                                 # Ponto de entrada CLI e inicializador do painel
│   ├── auditoria/                              # Fairness e explicabilidade global/local (Sprint 5)
│   ├── banco/                                  # Scripts DDL 3FN, seed piloto e queries SQL
│   ├── coleta/                                 # Coletor REST SEFIN + anonimização LGPD + mock
│   ├── estruturas/                             # Grafo BFS, Heap Máximo e Tabela Hash
│   ├── etl/                                    # Pipeline ETL e enriquecimento IBGE
│   ├── pipeline/                               # Carregamento, inferência, fila e exportação segura
│   └── scoring/                                # Scoring de recuperabilidade e proteção IPTU Social
└── tests/                                      # Suítes automatizadas unittest (52 testes)
    ├── test_coleta.py                          # 11 testes (API mock, rate-limit, anonimização LGPD)
    ├── test_scoring.py                         # 11 testes (scoring, faixas, interpretabilidade)
    ├── test_pipeline_inferencia.py             # 10 testes (cache SHA-256, inferência, fila Heap)
    ├── test_iptu_social.py                     # 10 testes (4 grupos protegidos + fail-closed + CSV)
    ├── test_integracao_mvp.py                  # 5 testes (fluxo completo MVP + mascaramento ETL)
    └── test_fairness_explicabilidade.py        # 5 testes (DP, TPR, grupos sem positivos, árvore exata)
```

### 1.5. Acesso Online, Instalação, Configuração e Execução

0. **Acesso direto ao Portfólio Online (Streamlit Cloud):**
   * Abra **https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/** e utilize os botões rápidos de perfil (*Gestor Fazendário*, *Auditor Fiscal* ou *Cidadão*) ou as credenciais demo exibidas na própria tela de login (`RF01`).
1. **Instalação do ambiente:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. **Configuração de ambiente (opcional para coleta REST):**
   ```powershell
   Copy-Item .env.example .env
   ```
3. **Execução do pipeline completo (treino, auditoria de fairness e CLI):**
   ```powershell
   python models/train_models.py
   python -m src.auditoria.fairness_explicabilidade
   python src/main.py --modelo random_forest_debt_model.joblib --dados data/divida_ativa_palmas.csv
   ```
4. **Execução do MVP em Streamlit:**
   ```powershell
   streamlit run app.py
   ```
5. **Execução dos testes automatizados (52 testes):**
   ```powershell
   python -m unittest discover -s tests -v
   ```

### 1.6. Documentação Final, Portfólio e Governança (Sprint 5)
* **Documentação Final e Portfólio Consolidado (Sprints 1–5):** [`docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md`](./docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md) | [`docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.pdf`](./docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.pdf)
* **Site / Portfólio Interativo Online (MVP):** https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/
* **Documento Consolidado de Entrega (Markdown e PDF):** [`docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md`](./docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md) | [`docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.pdf`](./docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.pdf)
* **Model Card (E1):** [`docs/MODEL_CARD.md`](./docs/MODEL_CARD.md)
* **Relatório de Impacto Algorítmico — RIA (E2):** [`docs/RIA.md`](./docs/RIA.md)
* **Auditoria Numérica de Fairness e Explicabilidade:** [`docs/auditoria_fairness_resultados.json`](./docs/auditoria_fairness_resultados.json)
* **Backlog e Rastreabilidade do PO:** [`docs/BACKLOG_PO_SPRINT5.md`](./docs/BACKLOG_PO_SPRINT5.md)
* **Relatório de Execução da Sprint 5:** [`docs/RELATORIO_EXECUCAO_SPRINT5.md`](./docs/RELATORIO_EXECUCAO_SPRINT5.md)
* **Diário de Bordo (Sprint 5):** [`docs/diario_de_bordo_sprint5.md`](./docs/diario_de_bordo_sprint5.md)

### 1.7. Limitações Conhecidas
1. Os modelos de ML foram treinados e avaliados em **dados sintéticos** (`data/divida_ativa_palmas.csv`), sem validação em produção real da SEFIN Palmas.
2. Na auditoria de fairness (teste 2024, $n=359$), observou-se disparidade socioeconômica relevante por `faixa_renda` (35,49 p.p. em Paridade Demográfica e 21,41 p.p. em Igualdade de Oportunidade entre `Acima de 10 SM` e `Até 2 SM`) e amostra reduzida em setores periféricos como `Setor Taquari` ($n=20$).
3. Critérios jurídicos municipais exatos para classificação automática do IPTU Social (idade mínima, teto exato de renda, base CadÚnico), bem como definição formal de controlador/DPO, base legal específica e prazos de retenção LGPD, permanecem marcados como `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`; por segurança, registros sem confirmação cadastral explícita são bloqueados da cobrança preditiva (*fail-closed*).
4. O painel Streamlit conta com Política de Cookies LGPD (`sitrib_lgpd_consent`), Termos de Uso (`v1.0`) e protótipos simulados em sessão para autenticação RBAC/MFA (`RF01`), alertas fiscais (`RF03`/`RF04`), minuta de notificação (`RF07`), portal do cidadão (`RF08`) e trilha de auditoria (`RF10`); contudo, autenticação institucional real, integração com APIs de produção (`RF02`) e persistência imutável em banco permanecem pendentes para a fase produtiva.

---

#  Fase 1: Sprint 1 - Setup Ágil e Engenharia de Requisitos

Esta seção contém a documentação integral referente à entrega da Sprint 1, abordando o Setup Ágil, Engenharia de Requisitos, Repositório Git e estruturação inicial em MVC.

## 2.1. Identificação da Equipe e Links

| Nome do Integrante | Matrícula | E-mail | Papel Principal no Time |
|---|---|---|---|
| Hyago Queiroz | 2026111524 | hyago.queiroz@mail.uft.edu.br | Product Owner (PO) |
| Vitória Alves | 2026110968 | vitoria.alves1@mail.uft.edu.br | Scrum Master (SM) |
| Sofia Barros | 2026111954 | sofia.barros@mail.uft.edu.br | Desenvolvedor / Equipe Técnica |
| Ludmylla Teixeira | 2026111870 | ludmylla.teixeira@mail.uft.edu.br | Desenvolvedor / Equipe Técnica |
| Maiara Ktidi Xerente | 2026111868 | maiara.xerente@mail.uft.edu.br | Desenvolvedor / Equipe Técnica |

**Links Oficiais do Portfólio e Repositórios GitHub (sincronizados):**
* **Site / Portfólio Interativo Online (Streamlit Cloud):** https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/
* **Repositório da entrega (Ludmylla):** https://github.com/ludmyllateixeira-dot/projeto_integrador_II
* **Repositório principal da equipe (Sofia):** https://github.com/24sofiabarros/projeto_integrador_II

---

## 2.2. Fundamentação e Dinâmica dos Papéis Ágeis

### A) Product Owner (PO)
1. **Quem é o Product Owner da equipe?**
   Hyago Queiroz (2026111524)
2. **Quais são as principais atribuições e responsabilidades do PO perante o Projeto Integrador?**
   Definir e priorizar o backlog do produto junto à SEFIN Palmas-TO, validar regras de negócio tributário (incluindo proteção do IPTU Social) e assegurar que cada sprint entregue valor verificável.
3. **Como o PO validará se as funcionalidades entregues cumprem o propósito do projeto?**
   Por meio da verificação dos critérios de aceite dos requisitos (RF01 a RF10), validação das entregas nos Pull Requests, testes automatizados e aderência às regras éticas e da LGPD.

### B) Scrum Master (SM)
1. **Quem é o Scrum Master da equipe?**
   Vitória Alves (2026110968)
2. **Quais são as responsabilidades do Scrum Master na condução do time?**
   Facilitar as cerimônias ágeis (Planning, Daily, Review e Retrospectiva), remover impedimentos técnicos e documentais, garantir a rastreabilidade no Git (PRs e diário de bordo) e fiscalizar prazos e critérios da rubrica.
3. **Qual será o canal de comunicação oficial da equipe e a frequência dos alinhamentos semanais?**
   Canal oficial de mensagens da equipe e rastreabilidade contínua via GitHub (Issues e Pull Requests), com alinhamentos semanais de sprint e check-ins rápidos de status.

---

## 2.3. Especificação de Requisitos Funcionais (RF)

| ID | Nome do Requisito | Descrição / História de Usuário | Critérios de Aceite (Validação) |
| :--- | :--- | :--- | :--- |
| **RF01** | Autenticação e Controle de Acesso Baseado em Perfis (RBAC) | O sistema deve autenticar gestores, auditores fiscais e operadores da Secretaria Municipal de Finanças de Palmas via credenciais institucionais seguras com duplo fator (MFA) ou Gov.br, garantindo controle de acesso granular baseado em papéis (RBAC). | 1. O sistema deve bloquear tentativas de acesso não autenticadas ou com perfis não autorizados em rotas restritas, registrando tentativa inválida após 3 falhas consecutivas.<br>2. Usuários com perfil 'Gestor Fazendário' devem ter acesso a visões agregadas e estratégicas, enquanto 'Auditores Fiscais' devem ter acesso a dados fiscais analíticos e ferramentas de cruzamento. |
| **RF02** | Ingestão e Integração de Dados de APIs Externas Governamentais | O sistema deve consumir dados de bases externas governamentais (como Receita Federal/CNPJ, Cartórios de Registro de Imóveis e Detran-TO) de forma agendada ou sob demanda para enriquecer e sincronizar a base cadastral tributária de Palmas (IPTU, ISS, ITBI). | 1. Ao disparar a sincronização com serviço externo, o sistema deve processar os dados retornados com sucesso (código HTTP 200) e atualizar os registros cadastrais em lote validando integridade estrutural.<br>2. Em caso de indisponibilidade da API externa (timeout ou código HTTP 5xx), o sistema deve registrar a falha em log de erros, manter o estado íntegro dos dados prévios e disparar retentativa automática com recuo exponencial. |
| **RF03** | Cruzamento Automatizado de Dados Fiscais e Cadastrais | O sistema deve cruzar automaticamente informações fiscais declaradas por cidadãos e empresas de Palmas (notas fiscais de serviços eletrônicas - NFS-e, declarações de faturamento e cadastros imobiliários) com as bases de dados externas para identificar inconsistências cadastrais e divergências de receita. | 1. O sistema deve confrontar as declarações de faturamento de ISS com dados de emissão de NFS-e e pagamentos eletrônicos, sinalizando registros em que a diferença ultrapasse a margem de tolerância definida em configuração (ex.: 5%).<br>2. A rotina de cruzamento deve gerar um relatório detalhado contendo a lista de contribuintes divergentes, valores apurados e data/hora de execução da conciliação. |
| **RF04** | Detecção e Geração de Alertas de Indícios de Fraude e Inconsistências | O sistema deve gerar alertas automáticos classificados por grau de criticidade (Baixa, Média, Alta) sempre que forem detectadas incongruências patrimoniais, subavaliação de ITBI ou sinais de sonegação fiscal. | 1. Cada alerta gerado deve indicar claramente o contribuinte (CPF/CNPJ), a tipologia do indício identificado, o valor estimado de inconsistência e a severidade calculada pelo motor de regras.<br>2. O sistema deve disponibilizar um fluxo de gestão de alertas onde o auditor possa alterar o status para 'Pendente', 'Em Apuração', 'Procedente' ou 'Descartado', exigindo justificativa textual obrigatória para encerramento. |
| **RF05** | Painel de Bordo Gerencial e Apoio à Tomada de Decisão (Dashboard) | O sistema deve fornecer aos gestores da Secretaria de Finanças um painel visual e interativo contendo indicadores-chave de desempenho (KPIs) da arrecadação municipal (IPTU, ISS, ITBI), índices de inadimplência, projeções de receita e mapas de concentração de dívida ativa em Palmas. | 1. O painel deve permitir filtros dinâmicos por tributo, exercício financeiro, mês e zona fiscal, recalculando e renderizando os gráficos analíticos em até 3 segundos.<br>2. Todos os valores sumarizados apresentados no dashboard devem coincidir exatamente com a soma dos lançamentos validados na base relacional do sistema. |
| **RF06** | Consulta Cadastral e Fiscal Unificada do Contribuinte | O sistema deve disponibilizar funcionalidade de busca unificada por CPF ou CNPJ que consolide em tela única toda a ficha cadastral do contribuinte, imóveis vinculados, histórico de recolhimentos, parcelamentos e certidões ativas. | 1. Ao submeter um CPF/CNPJ válido, o sistema deve apresentar a ficha unificada completa em menos de 2 segundos, exibindo débitos vencidos e a vencer segregados por exercício.<br>2. Caso o identificador consultado não exista na base local, o sistema deve informar mensagem amigável e permitir ao auditor consultar a existência do cadastro nas bases externas integradas. |
| **RF07** | Emissão de Notificações Fiscais Administrativas e Cobrança | O sistema deve gerar minutas de notificação fiscal de cobrança e autos de intimação administrativa em formato PDF padronizado para contribuintes com divergências ou débitos confirmados. | 1. O documento PDF gerado deve conter o brasão oficial da Prefeitura de Palmas, número de processo fiscal, chave de autenticação digital única e QR Code para validação pública de autenticidade.<br>2. O sistema deve registrar o histórico de notificações emitidas na ficha do contribuinte, com registro de data de emissão, canal de envio e status de ciência/entrega. |
| **RF08** | Portal de Autoconsulta e Regularização Tributária para o Cidadão | O sistema deve disponibilizar portal de autoatendimento para o contribuinte municipal consultar seus tributos (IPTU, ISS, taxas), emitir guias de recolhimento (DAM) com PIX/código de barras e abrir solicitações de revisão cadastral. | 1. O munícipe deve conseguir gerar o Documento de Arrecadação Municipal (DAM) para pagamento à vista ou parcelado, com código de barras e chave PIX Copia e Cola válidos.<br>2. Ao submeter pedido de revisão cadastral ou contestação de lançamento, o sistema deve emitir protocolo de acompanhamento e anexar os comprovantes fiscais enviados para análise do auditor. |
| **RF09** | Simulação de Cenários de Arrecadação e Impacto Tributário | O sistema deve disponibilizar ferramenta de modelagem preditiva para gestores simularem o impacto financeiro de políticas fiscais públicas (concessão de descontos em IPTU, alteração de alíquotas de ISS e programas de parcelamento incentivado - REFIS). | 1. O gestor deve ser capaz de definir variáveis de simulação (percentuais de desconto, projeção de adesão) e visualizar comparativo de impacto entre a receita projetada e o exercício fiscal anterior.<br>2. O resultado da simulação deve poder ser exportado em formatos abertos (CSV e PDF) com resumo dos parâmetros aplicados para subsidiar peças de planejamento orçamentário (LDO/LOA). |
| **RF10** | Trilha de Auditoria e Logs de Conformidade (LGPD e Segurança Pública) | O sistema deve registrar de forma auditável e imutável todas as operações realizadas pelos usuários sobre dados pessoais e fiscais, atendendo às exigências da LGPD e normas de transparência e segurança pública. | 1. Toda visualização de dados sensíveis, alteração de status fiscal, cruzamento de dados ou exportação de relatórios deve registrar log com identificador do usuário, perfil, timestamp ISO-8601, endereço IP e ação executada.<br>2. O módulo de trilha de auditoria deve ser acessível apenas por administradores e fiscais com permissão de correição, proibindo estritamente a alteração ou exclusão de quaisquer registros de log. |

### 2.3.1. Diagrama de Casos de Uso (UML)

O diagrama abaixo apresenta os principais casos de uso decorrentes dos requisitos funcionais especificados acima, mapeando as interações dos atores (**Gestor Fazendário / Auditor Fiscal**, **Cidadão / Contribuinte** e **Sistemas Externos**) com as fronteiras do sistema SITRIB:

![Diagrama de Casos de Uso](./docs/diagrama_casos_uso.png)

---

## 2.4. Requisitos Não Funcionais (RNF)
*(Preenchido por Vitória Alves — Scrum Master)*

| ID | Categoria | Descrição da Restrição | Métrica / Forma de Teste |
| :--- | :--- | :--- | :--- |
| **RNF01** | Tecnologia / Backend | O sistema deve ser desenvolvido utilizando a linguagem Python e estruturado no padrão MVC. | Compatível com Python 3.12+. |
| **RNF02** | Portabilidade | As dependências devem estar isoladas no manifesto de pacotes. | Instalação com comando padrão via `requirements.txt`. |
| **RNF03** | Segurança e LGPD | Todo dado pessoal (CPF/CNPJ) deve ser anonimizado antes do armazenamento e tráfego, com segredos isolados em `.env`. | Cobertura 100% nos testes unitários de anonimização (`tests/test_coleta.py`) e transporte HTTPS (TLS 1.3). |
| **RNF04** | Ética e Proteção Social | Grupos protegidos pelo IPTU Social (idosos, aposentados, pensionistas e PcD de baixa renda) devem ser formalmente excluídos das ações preditivas de cobrança. | Cobertura 100% na suíte `tests/test_iptu_social.py` e bloqueio padrão no ranking/exportação do MVP. |
| **RNF05** | Auditabilidade e Explicabilidade | Toda priorização preditiva deve ser explicável (Art. 20 da LGPD) e auditada por subgrupos de renda e região. | Publicação do Model Card (`docs/MODEL_CARD.md`), RIA (`docs/RIA.md`) e execução de `src/auditoria/fairness_explicabilidade.py`. |

---

## 2.5. Matriz de Priorização MoSCOW

*   **Must Have:** Banco de dados 3FN, ingestão segura com anonimização LGPD, modelos preditivos com split temporal anti-leakage, scoring de recuperabilidade, exclusão formal do IPTU Social, Model Card e Relatório de Impacto Algorítmico (RIA).
*   **Should Have:** Painel interativo MVP em Streamlit com mapa geoespacial, simulador de arrecadação REFIS, fila de prioridade Max-Heap $O(\log n)$ e explicabilidade local por fatores.
*   **Could Have:** Exportação automatizada de relatórios PDF/CSV assinados, auditoria contínua de *fairness* semestral e integração com painel de contestação direta (RF08).
*   **Won't Have:** Decisões automatizadas de protesto ou execução fiscal sem revisão humana, uso de dados pessoais sensíveis sem anonimização ou cobrança sobre beneficiários do IPTU Social.

---

## 2.6. Comprovação de Contribuições no Git

Os prints de colaboração comprovando o histórico de commits da equipe:

### Histórico de Commits - Branch Principal
![Histórico de Commits - Branch Principal](./docs/historico_commits_principal.jpg)

### Histórico de Commits - Branch Scrum Master e Iniciais
![Histórico de Commits - Branch Scrum Master](./docs/historico_commits_scrum_master.jpg)

*(Nota de auditoria Sprint 5: o arquivo `./docs/contribuidores.png` referenciado originalmente na Sprint 1 não consta no diretório `docs/` do repositório.)*

---

#  Fase 2: Sprint 2 - Banco de Dados 3FN, Estruturas de Dados e Integração de APIs (Ciclo de Outubro/2026)

Esta seção consolida a evolução do projeto no ciclo de outubro, materializando a arquitetura de persistência, algoritmos preditivos e especificação de conectividade segura.

Para a documentação técnica consolidada completa, consulte o documento:
 **[Resumo de Entregas e Consolidação Técnica - Sprint 2](./docs/resumo_entregas_sprint2.md)**

---

## 3.1. Entregáveis da Sprint 2

###  Entregável E1: Modelagem e Banco de Dados Relacional (3FN)
* **Diagrama Entidade-Relacionamento:** Disponível em [`docs/diagrama_er.png`](./docs/diagrama_er.png).
* **Script DDL Normalizado (3FN):** [`src/banco/schema_3fn.sql`](./src/banco/schema_3fn.sql) com tabelas `contribuinte`, `imovel` e `divida_ativa` com restrições e integridade referencial.
* **Carga de Dados Amostral:** [`src/banco/seed_piloto.sql`](./src/banco/seed_piloto.sql) contemplando bairros e setores reais de Palmas-TO.
* **Consultas SQL de Validação:** [`src/banco/consultas_validacao.sql`](./src/banco/consultas_validacao.sql) demonstrando consolidação de dívidas e ranking por score.

### 🧠 Entregável E2: Estruturas de Dados Avançadas e Algoritmos em Python
* **Código Implementado:** [`src/estruturas/arquitetura_dados.py`](./src/estruturas/arquitetura_dados.py) contendo:
  1. **Grafo de Relações Tributárias (`GrafoRelacoesTributarias`):** Busca em Largura (BFS) $O(V+E)$ para identificação de grupos econômicos.
  2. **Heap Máximo de Cobrança Preditiva (`FilaCobrancaHeap`):** Priorização de títulos por score de recuperabilidade com $O(\log N)$ e filtro protetivo de isenção de IPTU Social.
  3. **Tabela Hash de Indexação (`TabelaHashInscricoes`):** Busca e inserção em $O(1)$ médio com resolução de colisões por encadeamento.
* **Análise Assintótica Big-O:** [`docs/arquitetura_dados.md`](./docs/arquitetura_dados.md).

### 🔌 Entregável E3: Integração de APIs Externas e Mecanismos de Autenticação
* **Documento Técnico:** [`docs/integracao_api.md`](./docs/integracao_api.md)
  * Mapeamento dos endpoints municipais (`/arrecadacao/iptu`, `/arrecadacao/iss`, `/divida-ativa/devedores`).
  * Protocolos de tráfego seguro HTTPS (TLS 1.3) e conformidade LGPD.
  * **Mecanismo de Autenticação (Bearer Token):** Detalhamento arquitetural do fluxo em 4 etapas, gestão de segredos via `.env`/`.gitignore`, proteção contra hardcoding e tratamento de falhas HTTP 401 e 403.
  * Exemplos conceituais e operacionais em cURL e script Python.

---

## 3.2. Como Executar os Scripts da Sprint 2

### 1. Testar as Estruturas de Dados em Python:
```bash
python src/estruturas/arquitetura_dados.py
```

### 2. Executar os Scripts do Banco de Dados PostgreSQL:
```bash
# 1. Criação das tabelas em 3FN
psql -U postgres -d sitrib -f src/banco/schema_3fn.sql

# 2. Carga dos dados de teste piloto
psql -U postgres -d sitrib -f src/banco/seed_piloto.sql

# 3. Execução das queries de validação
psql -U postgres -d sitrib -f src/banco/consultas_validacao.sql
```

---

## 3.3. Rastreabilidade com os Requisitos

| Requisito | Entregável na Sprint 2 | Arquivo Principal |
| :--- | :--- | :--- |
| **RF02** | Ingestão e Integração de APIs com Bearer Token | [`docs/integracao_api.md`](./docs/integracao_api.md) |
| **RF03 / RF04** | Cruzamento de Dados e Grupos Econômicos | [`src/estruturas/arquitetura_dados.py`](./src/estruturas/arquitetura_dados.py) (Grafo) |
| **RF05 / RF06** | Consulta Cadastral e Indexação Rápida | [`src/estruturas/arquitetura_dados.py`](./src/estruturas/arquitetura_dados.py) (Hash $O(1)$) |
| **RF07** | Fila Preditiva de Cobrança com Isenção Social | [`src/estruturas/arquitetura_dados.py`](./src/estruturas/arquitetura_dados.py) (Heap) |
| **Persistência Geral** | Modelagem 3FN e Consultas de Dívida Ativa | [`src/banco/schema_3fn.sql`](./src/banco/schema_3fn.sql) |

---

## 3.4. Comprovação de Contribuições no Git - Sprint 2
*(Atualizado por Maiara)*

Os prints de colaboração comprovando o histórico de commits da equipe no ciclo da Sprint 2:

### Histórico de Commits - Branch sprint-2
![Histórico de Commits - Branch sprint-2](./docs/historico_commits_sprint2.png)

### Histórico de Commits - Branch Principal (main)
![Histórico de Commits - Branch Principal Sprint 2](./docs/historico_commits_principal_sprint2.png)

---

# 🔄 Fase 3: Sprint 3 — Coleta Automatizada, Pipeline ETL e Análise Exploratória (EDA)

Esta seção resume as entregas da **Sprint 3**, cujo objetivo foi estruturar a esteira completa de ingestão, tratamento, enriquecimento socioeconômico e análise exploratória dos dados tributários de Palmas-TO, preparando a base e os diagnósticos iniciais para os modelos preditivos da Sprint 4.

## Resumo do que foi feito e por quê

| Entregável | O que foi feito | Por que foi feito | Artefatos Principais |
| :--- | :--- | :--- | :--- |
| **E1 — Coleta Automatizada via API REST** | Implementação do cliente REST (`ColetorAPISefin`) com Bearer Token, paginação automática, rate-limit mínimo de `1,0s`, servidor mock local para testes, anonimização LGPD em memória e 11 testes unitários. | Garantir a extração automatizada e segura dos dados tributários (IPTU, ISS e Dívida Ativa), respeitando limites de requisição e protegendo dados pessoais (CPF/CNPJ, e-mail e telefone) antes de qualquer gravação em disco. | [`src/coleta/coleta_api.py`](./src/coleta/coleta_api.py), [`.env.example`](./.env.example), [`tests/test_coleta.py`](./tests/test_coleta.py) |
| **E2 — Pipeline ETL e Enriquecimento IBGE** | Construção do pipeline `extrair → transformar → enriquecer → engenharia de atributos → carregar` (`etl_sefin.py` e `enriquecimento_ibge.py`), com normalização monetária/temporal, desduplicação e geração de `base_limpa.csv` e `base_pronta.csv` (58.557 registros). | Padronizar e higienizar os dados brutos heterogêneos, criar variáveis analíticas (`faixa_valor`, `tempo_inadimplencia_dias` e sazonalidade) e incorporar contexto socioeconômico por setor urbano (renda, população e densidade do IBGE). | [`src/etl/etl_sefin.py`](./src/etl/etl_sefin.py), [`src/etl/enriquecimento_ibge.py`](./src/etl/enriquecimento_ibge.py), [`data/bruto/ibge_setores_palmas.csv`](./data/bruto/ibge_setores_palmas.csv), [`data/pronto/base_pronta.csv`](./data/pronto/base_pronta.csv) |
| **E3 — EDA e Mapa Geoespacial** | Execução da Análise Exploratória em Jupyter Notebook, cálculo de estatísticas descritivas por tributo e visão macro da base ETL, quatro gráficos analíticos e mapa interativo por setor urbano em Leaflet.js. | Identificar padrões de sazonalidade, distribuição de valores e concentração territorial da dívida ativa em Palmas-TO (evidenciando o peso do ISS e a proteção ao IPTU Social) para orientar a priorização da cobrança. | [`notebooks/eda_inadimplencia.ipynb`](./notebooks/eda_inadimplencia.ipynb), [`docs/relatorio_eda_inadimplencia.md`](./docs/relatorio_eda_inadimplencia.md), [`docs/mapa_inadimplencia_palmas.html`](./docs/mapa_inadimplencia_palmas.html) |

## Como Executar os Módulos da Sprint 3

```powershell
# 1. Coleta automatizada (modo simulação local configurado no .env)
python -m src.coleta.coleta_api

# 2. Testes da camada de coleta (11 testes)
python -m unittest tests.test_coleta -v

# 3. Pipeline ETL completo
python src/etl/etl_sefin.py
```

---

# 🚀 Fase 4: Sprint 4 — Modelo de IA, Scoring de Recuperabilidade e Painel MVP

Esta seção documenta a entrega integral da **Sprint 4 (29/10/2026 a 11/11/2026)** no âmbito do Módulo 6 — Introdução à Inteligência Artificial (Prof. Dr. David Nadler Prata), consolidando os modelos de IA, o sistema de scoring de recuperabilidade da dívida ativa e o MVP interativo para a SEFIN Palmas-TO.

## 4.1. Divisão de Responsabilidades da Equipe (Sprint 4)

| Integrante | Foco na Sprint 4 | Atividades Executadas e Entregues |
|---|---|---|
| **Sofia Barros** | Split Temporal, Baselines e Classificação (E1, E2) | Divisão temporal sem vazamento de dados, baselines (Regressão Logística e Árvore de Decisão), treinamento e tunagem dos modelos principais (Random Forest e XGBoost) e exportação para `/models`. |
| **Hyago Queiroz** | Scoring de Recuperabilidade, Pipeline e Gestão Git (E2, E3) | Desenvolvimento do modelo complementar de scoring de recuperabilidade (faixas Alta, Média e Baixa), integração do carregamento dos modelos serializados ao backend do painel e gerenciamento de branches, commits e Pull Requests no Git. |
| **Vitória Alves** | Interface do MVP em Streamlit (E4) | Construção da interface interativa em Streamlit conectada ao pipeline real, implementando o ranking de devedores por score, o mapa de calor de inadimplência e o módulo de projeção de arrecadação. |
| **Maiara Xerente** | Métricas, Subgrupos e Análise Técnica (E2, E3) | Extração e interpretação das métricas completas (acurácia, precisão, recall, F1 e matriz de confusão), recortes por faixa de renda e região (base para equidade na Sprint 5) e redação das justificativas LGPD. |
| **Ludmylla Teixeira** | Consolidação, Auditoria e Entrega (E3, Fechamento) | Estruturação e revisão da trilha narrativa completa no Jupyter Notebook [`notebooks/sprint4_modelos_ia_scoring.ipynb`](./notebooks/sprint4_modelos_ia_scoring.ipynb) (EDA → pré-processamento → treino → avaliação), auditoria do diário de bordo e revisão de commits para entrega. |

---

## 4.2. Arquitetura Técnica e Módulos Entregues pelo Integrante Hyago Queiroz

### EIXO 1 — Modelo Complementar de Scoring de Recuperabilidade (`src/scoring/recuperabilidade.py`)
- **Diferenciação Semântica Rigorosa:**
  - $P(\text{inadimplência})$: Probabilidade predita de persistência no não pagamento da dívida.
  - $P(\text{recuperação}) = 1 - P(\text{inadimplência})$: Propensão estatística de quitação estimada pelo comitê de modelos preditivos.
  - **Score de Recuperabilidade ($S \in [0, 100]$):** Função linear ponderada composta:
    $$S = 0.50 \times (100 \times P_{\text{recup}}) + 0.50 \times I_{\text{material}}$$
    Onde $I_{\text{material}}$ agrega:
    - *Antiguidade ($F_{\text{tempo}}$):* Decaimento temporal contra risco de prescrição (Art. 174 do CTN).
    - *Faixa de Valor ($F_{\text{valor}}$):* Liquidez e relação custo-benefício da cobrança administrativa.
    - *Garantias e Cooperatividade ($F_{\text{garantia}}$):* Bens penhoráveis, contatos cadastrais válidos e adesão prévia a parcelamentos.
    - *Capacidade Contributiva Setorial ($F_{\text{renda}}$):* Renda média domiciliar por macro-região de Palmas (Censo IBGE).
- **Faixas Operacionais e Canais Sugeridos:**
  - **Alta Recuperabilidade ($S \ge 68.0$):** Notificação digital imediata (WhatsApp institucional, DDA bancário, e-mail).
  - **Média Recuperabilidade ($42.0 \le S < 68.0$):** Notificação postal, protesto extrajudicial de CDA e oferta do Programa REFIS Palmas.
  - **Baixa Recuperabilidade ($S < 42.0$):** Execução fiscal seletiva, averiguação patrimonial e investigação de insolvência.
- **Proteção Social Obrigatória (IPTU Social):** Regra inegociável de bloqueio de cobrança agressiva e redirecionamento para atendimento social a contribuintes vulneráveis.
- **Interpretabilidade Local (Feature Attribution):** Decomposição explicável da contribuição de cada subfator no score final.

### EIXO 2 — Pipeline de Carregamento e Inferência (`src/pipeline/carregamento_inferencia.py`)
- **GerenciadorModelos:** Localização em `/models`, verificação de integridade criptográfica via hash SHA-256 e carregamento com cache em memória singleton.
- **PipelineInferencia:** Validação de schema, tipagem estrita, imputação defensiva para campos ausentes e inferência de probabilidades.
- **Integração com Heap Máximo:** Conexão direta com a classe `FilaCobrancaHeap` (`src/estruturas/arquitetura_dados.py`), ordenando os devedores em $O(\log n)$ e expurgando automaticamente beneficiários do IPTU Social.

### EIXO 3 — Integração com o Painel MVP Streamlit (`app.py`)
- O backend do painel conecta-se diretamente ao pipeline e executa a inferência em lote dinamicamente.
- Incorporação da opção de ordenação por **Fila Priorizada Heap Máximo SEFIN (O(log n))**.
- Adição do **Simulador Individual de Contribuinte / Débito** com cálculo em tempo real e gráfico de interpretabilidade em barras.
- Documentação formal na aba *Governança, Fairness & Auditoria (Sprint 5)* (evolução da aba original *Metodologia & Auditoria Algorítmica* da Sprint 4).

---

## 4.3. Como Executar os Módulos da Sprint 4

### 1. Instalação do Ambiente Virtual e Dependências:
```bash
# Criação do ambiente virtual
python -m venv .venv

# Ativação do ambiente (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Instalação dos pacotes requeridos
pip install -r requirements.txt
```

### 2. Executar a Suíte de Testes Automatizados (36 testes na Sprint 4; 52 testes na suíte atual da Sprint 5):
```bash
python -m unittest discover tests -v
```
*Cobertura original da Sprint 4 (36 testes): `test_coleta.py` (11), `test_scoring.py` (11), `test_pipeline_inferencia.py` (10) e `test_integracao_mvp.py` (4). Na Sprint 5, a suíte foi expandida para **52 testes** com a inclusão de `test_iptu_social.py` (10), `test_fairness_explicabilidade.py` (5) e 1 teste adicional de mascaramento LGPD no ETL em `test_integracao_mvp.py` (totalizando 5).*

### 3. Executar o Pipeline CLI do SITRIB:
```bash
python src/main.py --modelo random_forest_debt_model.joblib --dados data/divida_ativa_palmas.csv
```

### 4. Iniciar o Painel MVP Interativo em Streamlit:
```bash
streamlit run app.py
# ou alternativamente:
python src/main.py --dashboard
```

---

# 🛡️ Fase 5: Sprint 5 — Governança, Ética, Fairness e Proteção Social

Esta seção consolida os entregáveis oficiais da **Sprint 5 (12/11/2026 a 25/11/2026 — regularização técnica em 30/11/2026 e revisão final de portfólio/LGPD em 03/12/2026)** no âmbito do Módulo 7 — Ética em Dados, Impactos Sociais e LGPD:

| Entregável | Descrição e Escopo | Artefato no Repositório |
| :--- | :--- | :--- |
| **E1 — Model Card** | Documentação completa no padrão Mitchell et al. (2019), cobrindo 17 tópicos, uso pretendido/proibido, base sintética, métricas por subgrupo, vieses e canal de contestação. | [`docs/MODEL_CARD.md`](./docs/MODEL_CARD.md) |
| **E2 — Relatório de Impacto Algorítmico (RIA)** | Documento em 4 seções: (1) Mapeamento LGPD, base legal, retenção e anonimização; (2) Auditoria quantitativa de *fairness* (Paridade Demográfica e Igualdade de Oportunidade por renda, região e setor); (3) Direito à explicação (Art. 20 LGPD) com exemplos reais sintéticos e decomposição exata; (4) Impactos sociais e auditoria trimestral. | [`docs/RIA.md`](./docs/RIA.md), [`src/auditoria/fairness_explicabilidade.py`](./src/auditoria/fairness_explicabilidade.py) e [`docs/auditoria_fairness_resultados.json`](./docs/auditoria_fairness_resultados.json) |
| **E3 — Proteção Formal do IPTU Social** | Exclusão formal de **idosos, aposentados, pensionistas e pessoas com deficiência de baixa renda** (além de bloqueio *fail-closed* para elegibilidade indeterminada) no scoring, `FilaCobrancaHeap`, pipeline, exportação CSV e MVP, comprovada por 10 testes obrigatórios. | [`src/scoring/protecao_social.py`](./src/scoring/protecao_social.py), [`src/scoring/recuperabilidade.py`](./src/scoring/recuperabilidade.py), [`src/pipeline/carregamento_inferencia.py`](./src/pipeline/carregamento_inferencia.py), [`app.py`](./app.py) e [`tests/test_iptu_social.py`](./tests/test_iptu_social.py) |
| **E4 — Portfólio Revisado e Governança** | Repositório consolidado com MVP (5 abas, login simulado `RF01`, protótipos `RF03`–`RF10`, Política de Cookies LGPD e Termos de Uso `v1.0`), documentos de governança, documento consolidado de entrega (MD/PDF), backlog do PO, relatório de execução e diário de bordo da equipe. | [`README.md`](./README.md), [`docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md`](./docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md), [`docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.pdf`](./docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.pdf), [`docs/BACKLOG_PO_SPRINT5.md`](./docs/BACKLOG_PO_SPRINT5.md), [`docs/RELATORIO_EXECUCAO_SPRINT5.md`](./docs/RELATORIO_EXECUCAO_SPRINT5.md) e [`docs/diario_de_bordo_sprint5.md`](./docs/diario_de_bordo_sprint5.md) |

## 5.2. Como Executar Auditoria Ética e Suíte Completa de Testes (52 Testes)

```bash
# 1. Executar auditoria de fairness e explicabilidade (Art. 20 LGPD)
python -m src.auditoria.fairness_explicabilidade

# 2. Executar toda a suíte de testes automatizados (52 testes)
python -m unittest discover -s tests -v
```

---

# 📊 Status dos Requisitos Iniciais: O que foi feito vs. O que falta fazer

A tabela abaixo compara o planejamento inicial da **Sprint 1 (`RF01`–`RF10` e `RNF01`–`RNF05`)** com o estado atual entregue no protótipo e nas 5 abas do painel [`app.py`](./app.py) (operando sobre **dados sintéticos/mockados** por hora):

| Requisito | Estado Atual | O que já foi feito | O que ainda vai ser feito (Produção) |
| :--- | :--- | :--- | :--- |
| **RF01** — Autenticação e RBAC/MFA | **Protótipo Simulado** | Tela de login mockada no Streamlit com 3 perfis (`Gestor Fazendário`, `Auditor Fiscal`, `Cidadão / Contribuinte`), MFA simulado, bloqueio após 3 falhas e aceite obrigatório dos Termos de Uso (`v1.0`). | Integrar autenticação institucional real (Gov.br / AD / MFA) e controle efetivo de rotas e permissões. |
| **RF02** — Ingestão de APIs Externas | **Backend pronto / Fora do painel** | Cliente REST com Bearer Token, paginação e anonimização LGPD em [`src/coleta/coleta_api.py`](./src/coleta/coleta_api.py) + ETL com mascaramento `_mascarar_cpf_cnpj_lgpd` em [`src/etl/etl_sefin.py`](./src/etl/etl_sefin.py). Painel usa apenas dados sintéticos por hora. | Conectar endpoints reais da SEFIN, Receita Federal, Cartórios e Detran-TO em produção. |
| **RF03 / RF04** — Cruzamento Fiscal e Alertas | **Protótipo Simulado** | Grafo BFS de grupos econômicos no backend e aba simulada no Streamlit (`🚧 Protótipos Complementares`) para gestão de alertas (`Pendente`, `Em Apuração`, `Procedente`, `Descartado`) com justificativa. | Implementar cruzamento real entre declarações de ISS e NFS-e com motor de regras persistido em banco. |
| **RF05** — Painel Gerencial e Mapas | **Atendido (MVP)** | Dashboard Streamlit com 5 KPIs, filtros dinâmicos, Ranking com Heap Máximo (`Módulo 1`) e Mapa de Calor/Concentração de Palmas-TO (`Módulo 2`). | Conectar o dashboard ao banco PostgreSQL real da SEFIN em vez de CSV sintético. |
| **RF06** — Consulta Cadastral Unificada | **Parcial (MVP)** | Busca no ranking por nome/ID/CDA/documento mascarado e Raio-X detalhado com explicabilidade local do modelo (`explicar_predicao_local_rf`, Art. 20 LGPD). | Consolidar múltiplos imóveis, histórico completo de pagamentos/parcelamentos e consulta externa online. |
| **RF07** — Notificações Fiscais (PDF) | **Protótipo Simulado** | Geração de minuta administrativa em texto no painel com chave SHA-256 simulada e respeito à trava *fail-closed* do IPTU Social. | Gerar PDF oficial com brasão da Prefeitura, QR Code de validação e registro real de ciência/envio. |
| **RF08** — Portal do Cidadão (DAM/PIX) | **Protótipo Simulado** | Consulta simulada de débito no painel, geração ilustrativa de Guia DAM + PIX Copia e Cola e abertura de protocolo em sessão. | Integrar emissão real de guia DAM/PIX bancária e fluxo real de análise pelo auditor. |
| **RF09** — Simulação de Cenários (REFIS) | **Atendido (MVP)** | Simulador interativo de arrecadação (`Módulo 3`: Conservador, Realista, Otimista), curva de sensibilidade e exportação CSV dos cenários. | Adicionar exportação em PDF e comparativo com séries históricas reais de LDO/LOA. |
| **RF10** — Trilha de Auditoria LGPD | **Protótipo Simulado** | Registro em sessão (`audit_logs`) no Streamlit com usuário, perfil, timestamp ISO-8601 e IP simulado (incluindo eventos de consentimento de cookies). | Persistir logs em tabela imutável (*append-only*) no PostgreSQL com auditoria restrita a correições. |
| **RNF01–RNF05** — Python/MVC, Portabilidade, LGPD, IPTU Social e Explicabilidade | **Atendidos (com ressalvas)** | Código em Python, `requirements.txt`, mascaramento LGPD no ETL/coleta, **Política de Cookies LGPD (`sitrib_lgpd_consent`) + Termos de Uso (`v1.0`)** no Streamlit, proteção formal do IPTU Social (`tests/test_iptu_social.py`), Model Card, RIA e auditoria de fairness. | Organizar front/controllers no padrão MVC estrito, confirmar regras jurídicas municipais do IPTU Social/LGPD e habilitar TLS/HTTPS em servidor produtivo. |
