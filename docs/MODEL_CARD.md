# Model Card — Modelo Preditivo de Recuperabilidade da Dívida Ativa (SITRIB / SEFIN Palmas-TO)

> **Referência metodológica:** Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., & Gebru, T. (2019). *Model Cards for Model Reporting*. Proceedings of the Conference on Fairness, Accountability, and Transparency (FAT* '19).  
> **Natureza dos dados e validação:** Este modelo foi treinado e avaliado **exclusivamente em base sintética anonimizada** (`data/divida_ativa_palmas.csv`), calibrada com parâmetros territoriais e demográficos de Palmas-TO. **O modelo NÃO foi validado em ambiente de produção** com créditos tributários reais da SEFIN Palmas-TO.

---

## 1. Identificação do Modelo

| Campo | Descrição |
|---|---|
| **Nome do artefato** | `random_forest_debt_model.joblib` (`Random Forest (Modelo Final Campeão)`) |
| **Sistema / Produto** | SITRIB — Sistema de Inteligência Tributária (Priorização da Cobrança da Dívida Ativa de Palmas-TO) |
| **Instituição / Curso** | Universidade Federal do Tocantins (UFT) — Bacharelado Interdisciplinar em Inteligência Artificial (BIINAR), Eixo II (Sprints 4 e 5) |
| **Órgão destinatário (acadêmico)** | Secretaria Municipal de Finanças de Palmas-TO (SEFIN Palmas) |
| **Autores / Equipe** | Hyago Queiroz, Ludmylla Teixeira, Maiara Xerente, Sofia Barros e Vitória Alves (Coordenação acadêmica: Prof. Dr. David Nadler Prata) |
| **Integridade do artefato** | SHA-256 (prefixo exibido pelo gerenciador): `a1f6da3599ec` (`815,5 KB` em `/models/random_forest_debt_model.joblib`) |
| **Licença / Governança** | Uso acadêmico e prototipagem fazendária sob diretrizes da LGPD (Lei nº 13.709/2018) |

---

## 2. Versão do Modelo

* **Versão atual:** `v1.1-sprint5` (artefato serializado gerado em `15/11/2026` no commit `47989a8` da Sprint 4, auditado e protegido por regras de governança na Sprint 5 em `30/11/2026`).
* **Modelos comparativos no repositório (`/models`):**
  * `logistic_regression_baseline.joblib` (Baseline 1 — Regressão Logística)
  * `decision_tree_baseline.joblib` (Baseline 2 — Árvore de Decisão)
  * `random_forest_debt_model.joblib` (Modelo principal adotado como padrão no `GerenciadorModelos`)
  * `xgboost_debt_model.joblib` (Modelo secundário — Gradient Boosting)

---

## 3. Algoritmo Efetivamente Utilizado

Pipeline `scikit-learn` (`sklearn.pipeline.Pipeline`) composto por duas etapas reais inspecionadas em `models/train_models.py`:

1. **Pré-processamento (`ColumnTransformer`):**
   * `StandardScaler` aplicado às 6 variáveis numéricas (`num`).
   * `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` aplicado às 7 variáveis categóricas (`cat`).
2. **Classificador (`RandomForestClassifier`):**
   * `n_estimators = 150`
   * `max_depth = 10`
   * `min_samples_split = 5`
   * `random_state = 42`
   * `n_jobs = 1`
3. **Camada complementar de decisão (`src/scoring/recuperabilidade.py` e `src/scoring/protecao_social.py`):**
   * Converte a probabilidade predita $P(\text{recuperável})$ em Score de Recuperabilidade ($S \in [0, 100]$) combinando 50% de componente estatístico e 50% de atributos materiais (antiguidade, valor, garantias/contato e renda setorial), **submetido à trava formal de exclusão do IPTU Social (fail-closed)**.

---

## 4. Finalidade Pretendida

Estimar a propensão estatística de recuperabilidade em até 12 meses de créditos inscritos em Dívida Ativa municipal ($P(\text{recuperável}) \in [0, 1]$), exclusivamente como **ferramenta de apoio à priorização administrativa** (por exemplo, escolha de canal amigável digital, adesão a REFIS ou análise cadastral) por servidores da SEFIN Palmas-TO.

* O modelo **não** decide automaticamente punições, bloqueios judiciais ou inscrições em cadastros restritivos.
* O score **não** constitui prova de fraude, sonegação ou intenção de inadimplir.

---

## 5. Aplicações Permitidas

1. Ordenação e triagem de **estratégias amigáveis de contato** (ex.: priorização de notificação digital ou convite para parcelamento/REFIS) para contribuintes **explicitamente verificados como não protegidos** pelo IPTU Social.
2. Simulações agregadas de capacidade potencial de arrecadação por faixa de recuperabilidade e região administrativa.
3. Estudos acadêmicos, auditorias de justiça algorítmica (fairness) e demonstrações em ambiente de homologação com dados sintéticos.

---

## 6. Usos Proibidos

1. **Aplicação em cobrança preditiva contra beneficiários do IPTU Social:** é estritamente proibida a inclusão de **idosos, aposentados, pensionistas e pessoas com deficiência de baixa renda** — bem como de registros cuja elegibilidade social não possa ser confirmada com segurança — em rankings ou listas de cobrança preditiva.
2. **Decisão totalmente automatizada sem revisão humana:** proibido o uso do score ou da probabilidade como único fundamento para ajuizamento de execução fiscal, protesto automático ou negativação (em observância ao Art. 20 da LGPD e princípios do devido processo administrativo).
3. **Uso como evidência de ilícito tributário:** proibido atribuir ao score o significado de fraude, dolo ou má-fé do contribuinte.
4. **Imputação ou inferência automatizada de critérios legais não aprovados:** proibido usar variáveis substitutas (*proxies*) como faixa de renda ou região para inferir elegibilidade legal sem regra institucional formalizada pela SEFIN Palmas.
5. **Implantação em produção sem recalibração com dados reais:** os pesos treinados em base sintética não devem ser aplicados a dados reais de contribuintes sem novo treinamento, validação jurídica e homologação institucional.

---

## 7. Variáveis Relevantes

### 7.1. Atributos de Entrada do Modelo (13 features)

* **Numéricas (6):** `tempo_inscricao_meses`, `valor_principal`, `juros_multas`, `valor_total_divida`, `quantidade_debitos`, `historico_parcelamentos`.
* **Categóricas (7):** `tributo`, `tipo_pessoa`, `execucao_ajuizada`, `possui_bens`, `contato_atualizado`, `faixa_renda`, `regiao`.

### 7.2. Variável Alvo (*Target*)

* `target_recuperavel = 1` se `score_recuperabilidade >= 50.0`, e `0` caso contrário (definida em `models/train_models.py`).

### 7.3. Importância Global Observada (`docs/auditoria_fairness_resultados.json`)

| Ranking | Atributo | Importância MDI (Gini) | Permutation Importance (ROC-AUC no Teste 2024) |
|---:|---|---:|---:|
| 1 | `possui_bens` | 0,1554 | 0,0547 (± 0,0270) |
| 2 | `tempo_inscricao_meses` | 0,1300 | 0,0000 (± 0,0000)* |
| 3 | `valor_total_divida` | 0,1121 | 0,0030 (± 0,0045) |
| 4 | `juros_multas` | 0,1097 | 0,0057 (± 0,0070) |
| 5 | `valor_principal` | 0,1078 | -0,0028 (± 0,0050) |
| 6 | `contato_atualizado` | 0,1001 | 0,0851 (± 0,0169) |
| 7 | `faixa_renda` | 0,0848 | **0,0957 (± 0,0174)** |
| 8 | `historico_parcelamentos` | 0,0489 | 0,0076 (± 0,0045) |
| 9 | `execucao_ajuizada` | 0,0440 | 0,0016 (± 0,0036) |
| 10 | `regiao` | 0,0383 | -0,0009 (± 0,0026) |
| 11 | `tributo` | 0,0317 | 0,0020 (± 0,0026) |
| 12 | `quantidade_debitos` | 0,0235 | 0,0004 (± 0,0027) |
| 13 | `tipo_pessoa` | 0,0137 | 0,0097 (± 0,0040) |

*\*Nota técnica: No conjunto de teste temporal de 2024 (`ano_inscricao == 2024`), `tempo_inscricao_meses` varia apenas em janela curta (25 a 35 meses), o que reduz sua variância dentro do corte de 2024 na permutação de teste, embora tenha sido a 2ª variável mais usada nas divisões das árvores durante o treino (2019–2022).*

---

## 8. Origem e Características dos Dados de Treinamento

* **Arquivo:** `data/divida_ativa_palmas.csv` (gerado por `data/generate_synthetic_data.py`).
* **Volume total:** 2.500 registros **sintéticos e anonimizados** (1.621 positivos [64,84%] e 879 negativos [35,16%]).
* **Privacidade:** Identificadores sintéticos (`SEFIN-PMW-100001` a `SEFIN-PMW-102500`), nomes fictícios abreviados e documentos mascarados (`***.XXX.***-**` / `**.XXX.***/0001-**`). Não contém dados pessoais reais de contribuintes.
* **Calibração territorial:** 14 localidades de Palmas-TO agrupadas em 6 macrorregiões (`Plano Diretor Sul`, `Plano Diretor Norte`, `Jardins Aureny`, `Região Sul (Taquaralto)`, `Setor Taquari`, `Distrito de Taquaruçu`).
* **Relação com a Sprint 3:** Os arquivos de coleta real do Portal da Transparência processados no ETL (`data/pronto/base_pronta.csv`) continham receitas e despesas orçamentárias sem a coluna de tipo de tributo discriminada para Dívida Ativa; por essa razão, a modelagem da Sprint 4 recorreu a um gerador sintético documentado.

---

## 9. Período dos Dados

* **Exercícios fiscais simulados:** `2019` a `2024`.
* **Partição temporal rígida (*anti-data leakage*):**
  * **Treinamento (`ano_inscricao <= 2022`, exercícios 2019–2022):** 1.631 registros — 872 positivos (53,46%) e 759 negativos (46,54%).
  * **Validação temporal (`ano_inscricao == 2023`):** 510 registros — 414 positivos (81,18%) e 96 negativos (18,82%).
  * **Teste temporal fora da amostra (`ano_inscricao >= 2024`):** 359 registros — 335 positivos (93,31%) e 24 negativos (6,69%).

---

## 10. Metodologia de Treinamento

1. **Divisão cronológica:** Evita vazamento de dados futuros no treino (`models/train_models.py`).
2. **Observação transparente sobre a partição de validação:** Embora o script `models/train_models.py` separe `X_val` e `y_val` (2023, n=510), **o código efetivamente publicado não executa busca/otimização automática de hiperparâmetros sobre `X_val`** — os hiperparâmetros do Random Forest e dos demais modelos foram fixados diretamente no script e ajustados apenas sobre `X_train` (2019–2022).
3. **Sem balanceamento sintético (SMOTE) nem pós-processamento de equidade:** Os modelos foram treinados diretamente sobre os 1.631 registros de treino sem pesos de classe ou restrições de paridade.

---

## 11. Métricas de Avaliação (Evidência Experimental em Teste Sintético 2024, n = 359)

Fonte: `models/model_metrics.json` (reproduzido e verificado contra o modelo serializado em `30/11/2026`).

| Modelo | Acurácia | Precisão | Recall | F1-Score | ROC-AUC | Matriz de Confusão `[[VN, FP], [FN, VP]]` |
|---|---:|---:|---:|---:|---:|---|
| Regressão Logística (Baseline) | 0,9387 | 0,9510 | 0,9851 | 0,9677 | 0,9077 | `[[7, 17], [5, 330]]` |
| Árvore de Decisão (Baseline) | 0,8106 | 0,9963 | 0,8000 | 0,8874 | 0,8894 | `[[23, 1], [67, 268]]` |
| **Random Forest (Campeão no Pipeline)** | **0,8552** | **0,9896** | **0,8537** | **0,9167** | **0,9154** | **`[[21, 3], [49, 286]]`** |
| XGBoost (Gradient Boosting) | 0,8942 | 0,9714 | 0,9134 | 0,9415 | 0,8948 | `[[15, 9], [29, 306]]` |

**Leitura crítica:** O Random Forest obteve o maior **ROC-AUC (0,9154)** e excelente **Precisão (0,9896)** com apenas 3 falsos positivos, porém apresentou **49 falsos negativos** e menor acurácia global (0,8552) que o XGBoost (0,8942) e a Regressão Logística (0,9387), em parte devido ao forte desbalanceamento temporal do teste 2024 (93,31% de classe positiva).

---

## 12. Resultados por Faixa de Renda e Setor (Teste Temporal 2024, n = 359)

Resultados extraídos diretamente de `random_forest_debt_model.joblib` via `src/auditoria/fairness_explicabilidade.py` (`docs/auditoria_fairness_resultados.json`).

### 12.1. Por Faixa de Renda (`faixa_renda`)

| Faixa de Renda | n | Positivos Reais ($Y=1$) | Negativos Reais ($Y=0$) | Taxa Seleção Positiva (Paridade Demográfica) | Igualdade de Oportunidade (TPR) | Acurácia | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Até 2 SM** | 81 | 62 | 19 | 0,6173 | 0,7581 | 0,7778 | 0,8557 |
| **2 a 5 SM** | 146 | 144 | 2 | 0,8767 | 0,8889 | 0,8904 | 0,9688 |
| **5 a 10 SM** | 96 | 93 | 3 | 0,7917 | 0,8172 | 0,8229 | 0,9104 |
| **Acima de 10 SM** | 36 | 36 | 0 | 0,9722 | 0,9722 | 0,9722 | *Não avaliável (0 neg.)* |

### 12.2. Por Região Administrativa (`regiao`)

| Região | n | Positivos Reais | Negativos Reais | Paridade Demográfica | Igualdade de Oportunidade (TPR) | Acurácia | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Plano Diretor Sul** | 112 | 107 | 5 | 0,8571 | 0,8785 | 0,8661 | 0,9402 |
| **Plano Diretor Norte** | 81 | 74 | 7 | 0,7407 | 0,8108 | 0,8272 | 0,9208 |
| **Jardins Aureny** | 60 | 55 | 5 | 0,8000 | 0,8727 | 0,8833 | 0,9527 |
| **Região Sul (Taquaralto)** | 57 | 55 | 2 | 0,8596 | 0,8909 | 0,8947 | 0,9636 |
| **Distrito de Taquaruçu** | 29 | 25 | 4 | 0,7586 | 0,8400 | 0,8276 | 0,8200 |
| **Setor Taquari** | 20 | 19 | 1 | 0,7000 | 0,7368 | 0,7500 | 0,8947 |

*(O detalhamento completo para todos os 14 setores individuais de `bairro_setor` e a análise de sensibilidade 2023–2024 com n = 869 constam em `docs/RIA.md` e `docs/auditoria_fairness_resultados.json`.)*

---

## 13. Sub-representações Identificadas

1. **Sub-representação da classe negativa no corte temporal 2024:** apenas **24 casos negativos (6,69%)** em todo o teste de 2024; na faixa `Acima de 10 SM` há **0 casos negativos** (tornando FPR e ROC-AUC não avaliáveis), e em `2 a 5 SM` (n_neg=2) e `5 a 10 SM` (n_neg=3) há baixíssima representatividade negativa.
2. **Sub-representação territorial no teste 2024:** `Setor Taquari` possui apenas **20 registros** (1 negativo) e `Distrito de Taquaruçu` possui **29 registros** (4 negativos). Em `bairro_setor`, todos os 14 bairros/setores possuem entre 19 e 33 registros no teste, sendo 4 deles com 0 casos negativos (`104 Sul`, `1104 Sul`, `208 Sul` e `Taquaralto Centro`).
3. **Sub-representação de Pessoa Jurídica (PJ):** apenas 88 registros (24,5%) no teste 2024 contra 271 PF (75,5%).
4. **Ausência de marcadores demográficos reais do IPTU Social:** a base `data/divida_ativa_palmas.csv` não contém variáveis verificadas de condição de idoso, aposentado, pensionista ou pessoa com deficiência de baixa renda.

---

## 14. Análise dos Vieses

1. **Viés socioeconômico direto por `faixa_renda`:**
   * A variável `faixa_renda` é a **mais importante do modelo na Permutation Importance (0,0957)**.
   * No teste de 2024, há uma diferença de **35,49 pontos percentuais** na Paridade Demográfica entre `Acima de 10 SM` (97,22%) e `Até 2 SM` (61,73%), e de **21,41 pontos percentuais** na Igualdade de Oportunidade / TPR (97,22% vs. 75,81%).
   * Na sensibilidade ampliada 2023–2024 (n = 869), essa disparidade persiste e se acentua: **36,81 p.p.** em Paridade Demográfica e **26,66 p.p.** em TPR.
   * **Causa técnica identificada:** O gerador sintético (`generate_synthetic_data.py`) penaliza explicitamente `Até 2 SM` (-8 pontos) e bonifica `Acima de 10 SM` (+8 pontos), além de correlacionar `faixa_renda` com `possui_bens` e `regiao`. Assim, o Random Forest aprende esse padrão e reproduz taxas mais baixas de classificação recuperável para contribuintes de baixa renda — o que, sem a trava do IPTU Social, empurraria proporcionalmente mais cidadãos de baixa renda para a faixa de "Baixa Recuperabilidade" (associada a execução fiscal/investigação patrimonial).
2. **Viés territorial indireto (proxy espacial):**
   * Regiões com maior concentração de renda até 2 SM no gerador, especialmente `Setor Taquari` (55% com renda até 2 SM), apresentam menor Paridade Demográfica (70,00% em 2024; 55,93% em 2023–2024) e menor TPR (73,68% em 2024; 65,22% em 2023–2024).
3. **Viés de desempenho por tipo de pessoa (`tipo_pessoa`):**
   * Pessoa Jurídica apresenta acurácia (71,59%) e TPR (69,33%) substancialmente inferiores à Pessoa Física (acurácia 90,04%, TPR 90,00%), possivelmente por maior variância de valores de ISSQN e menor participação amostral (~28%).

---

## 15. Limitações

1. **Dados sintéticos vs. realidade municipal:** O desempenho experimental (`ROC-AUC = 0,9154`) reflete padrões de um conjunto sintético, não a taxa real de recuperação de crédito na SEFIN Palmas.
2. **Deslocamento de distribuição temporal (*Dataset Shift*):** A proporção de positivos salta de 53,46% (treino 2019–2022) para 81,18% (validação 2023) e 93,31% (teste 2024), indicando forte dependência da idade da dívida.
3. **Validação temporal não utilizada na tunagem:** O conjunto de 2023 foi separado em `train_models.py`, mas não foi usado em busca sistemática de hiperparâmetros nem calibração de limiares (*threshold calibration*).
4. **Pendência de critérios institucionais do IPTU Social:** O código bloqueia corretamente beneficiários declarados e casos indeterminados (fail-closed), porém **não existem no repositório regras jurídicas oficiais da Prefeitura de Palmas** (idade mínima legal, teto exato de renda per capita/familiar, integração CadÚnico) para derivação automática a partir de dados brutos.

---

## 16. Recomendações de Utilização

1. **Manter a trava fail-closed do IPTU Social (`src/scoring/protecao_social.py`) ativa em toda a cadeia** (scoring, fila heap, pipeline e exportação CSV).
2. **Avaliar remoção ou mitigação de `faixa_renda` e proxies territoriais diretos** quando o modelo for retreinado com dados reais da SEFIN, substituindo por atributos objetivos estritamente relacionados à adimplência/parcelamento, sem penalizar vulnerabilidade socioeconômica.
3. **Recalibrar limiares de probabilidade e validar com dados históricos reais anonimizados** da SEFIN Palmas antes de qualquer uso piloto em ambiente produtivo.
4. **Utilizar o sistema exclusivamente com supervisão humana**, garantindo que analistas tributários revisem casos sinalizados com baixa recuperabilidade antes de qualquer encaminhamento administrativo ou judicial.

---

## 17. Procedimento e Contato para Contestação

Em observância ao **Art. 20 da Lei nº 13.709/2018 (LGPD)** e ao princípio da contestabilidade administrativa:

* **Como contestar ou solicitar revisão:**
  1. O contribuinte ou seu representante legal deve protocolar solicitação de revisão cadastral ou de enquadramento no **IPTU Social** junto à Secretaria Municipal de Finanças de Palmas-TO (SEFIN), apresentando documentação comprobatória de condição protegida (idoso, aposentado, pensionista ou pessoa com deficiência de baixa renda) ou erro cadastral (contato, valor, pagamento/parcelamento anterior).
  2. Ao receber o protocolo, o operador/auditor deve atualizar o status cadastral para suspensão imediata de qualquer encaminhamento preditivo e gerar a explicação local dos fatores que influenciaram o score.
* **Canais institucionais e acadêmicos:**
  * **Canal institucional SEFIN Palmas-TO (produção):** `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL` (necessária definição oficial de e-mail, ouvidoria/e-SIC e fluxo de protocolo municipal pela SEFIN Palmas antes de implantação real).
  * **Contato acadêmico do projeto (repositório e governança técnica):** Equipe SITRIB / BIINAR — Universidade Federal do Tocantins (UFT), via repositório oficial [`24sofiabarros/projeto_integrador_II`](https://github.com/24sofiabarros/projeto_integrador_II) e Product Owner (`hyago.queiroz@mail.uft.edu.br`).
