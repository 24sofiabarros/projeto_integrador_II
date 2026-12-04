# UNIVERSIDADE FEDERAL DO TOCANTINS (UFT)
**Bacharelado Interdisciplinar em Inteligência Artificial — BIINAR**  
**Eixo II — Projeto Integrador: Inteligência Tributária (Sefin Palmas) | 2026/2**

# RELATÓRIO E CONSOLIDAÇÃO DE ENTREGA — SPRINT 5: GOVERNANÇA E ÉTICA
**Model Card, Fairness, Proteção do IPTU Social e Relatório de Impacto Algorítmico (RIA)**

* **Período Oficial da Sprint 5:** 12/11/2026 a 25/11/2026 (Entrega oficial: 25/11/2026 | Regularização técnica em `30/11/2026` | Consolidação de interface LGPD e portfólio final: `01/12/2026` a `03/12/2026`)
* **Coordenação:** Prof. Dr. David Nadler Prata | **Apoio:** Docentes dos módulos âncora do Eixo II
* **Status Geral da Entrega:** **Entregue e verificado em ambiente protótipo/sintético (52/52 testes automatizados aprovados)** — *não validado em produção real da SEFIN Palmas-TO.*

---

## 1. Identificação

| Campo | Informação Consolidada da Entrega |
|---|---|
| **Projeto** | **SITRIB** — Sistema de Inteligência Tributária: priorização administrativa da cobrança da dívida ativa de Palmas-TO (Opção D) |
| **Sprint** | **SPRINT 5 — GOVERNANÇA E ÉTICA** (12/11 a 25/11/2026; fechamento técnico em 30/11/2026; revisão final em 03/12/2026) |
| **Módulo âncora** | Módulo 7 — Ética em Dados, Impactos Sociais e LGPD |
| **Modalidade** | Em equipe — 5 integrantes (BIINAR / UFT) |
| **Equipe Executora** | **Hyago Queiroz** (`2026111524`, Product Owner), **Vitória Alves** (`2026110968`, Scrum Master), **Sofia Barros** (`2026111954`), **Ludmylla Teixeira** (`2026111870`), **Maiara Ktidi Xerente** (`2026111868`) |
| **Aplicação Online (Portfólio / MVP)** | `https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/` *(Streamlit Cloud)* |
| **Repositórios Git Sincronizados** | • **Repositório da entrega (Ludmylla):** `https://github.com/ludmyllateixeira-dot/projeto_integrador_II`<br>• **Repositório principal da equipe (Sofia):** `https://github.com/24sofiabarros/projeto_integrador_II` |
| **Documentação em `/docs`** | • [`docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md`](./DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md) (Documentação Final & Portfólio Sprints 1–5)<br>• [`docs/MODEL_CARD.md`](./MODEL_CARD.md) (E1)<br>• [`docs/RIA.md`](./RIA.md) (E2)<br>• [`docs/auditoria_fairness_resultados.json`](./auditoria_fairness_resultados.json) (Evidência numérica E2)<br>• [`docs/BACKLOG_PO_SPRINT5.md`](./BACKLOG_PO_SPRINT5.md) (Auditoria PO e rastreabilidade)<br>• [`docs/RELATORIO_EXECUCAO_SPRINT5.md`](./RELATORIO_EXECUCAO_SPRINT5.md) (Relatório técnico de execução)<br>• [`docs/diario_de_bordo_sprint5.md`](./diario_de_bordo_sprint5.md) (Cerimônias e rastreabilidade ágil)<br>• [`docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md`](./ENTREGA_SPRINT5_GOVERNANCA_ETICA.md) (Este documento consolidado) |
| **Peso** | O Projeto Integrador corresponde a 30% da nota final do Eixo II |

---

## 2. Objetivo da Sprint e Resumo Executivo Alcançado

O objetivo da Sprint 5 foi encerrar o **SITRIB** com rigor ético-regulatório verificável no código e na documentação: publicar o **Model Card** completo, auditar a justiça algorítmica (**fairness**) do modelo preditivo, demonstrar a aderência à **LGPD (Lei nº 13.709/2018)** no **Relatório de Impacto Algorítmico (RIA)** com explicabilidade (Art. 20) e implementar a **exclusão formal dos beneficiários do IPTU Social** com comprovação por testes automatizados.

### Síntese do que foi efetivamente entregue e verificado
1. **Natureza transparente dos dados:** O modelo campeão (`models/random_forest_debt_model.joblib`, versão `v1.1-sprint5`, `815,5 KB`, prefixo SHA-256 `a1f6da3599ec`) foi treinado e avaliado **exclusivamente sobre a base sintética anonimizada** `data/divida_ativa_palmas.csv` ($n = 2.500$ registros, exercícios `2019`–`2024`, com partição temporal anti-vazamento: treino $\le 2022$ [$n = 1.631$], validação `2023` [$n = 510$] e teste temporal `2024` [$n = 359$]). O sistema **não foi validado em produção real** com créditos reais da SEFIN Palmas.
2. **Viés encontrado e discutido com honestidade intelectual:** A auditoria de fairness executada por `src/auditoria/fairness_explicabilidade.py` revelou disparidade socioeconômica relevante no corte de teste `2024` ($n = 359$): **35,49 pontos percentuais** em Paridade Demográfica e **21,41 p.p.** em Igualdade de Oportunidade (TPR) entre `Acima de 10 SM` (`97,22%`) e `Até 2 SM` (`61,73%` e `75,81%`), explicada pelo peso de `faixa_renda` (`Permutation Importance = 0,0957`) e pelas regras do gerador sintético (`data/generate_synthetic_data.py`).
3. **Blindagem social no código (*fail-closed*):** A proteção formal dos 4 grupos do IPTU Social (**idosos, aposentados, pensionistas e pessoas com deficiência de baixa renda**) e o bloqueio preventivo de registros com elegibilidade indeterminada (`PENDENTE_VERIFICACAO`) foram implementados de ponta a ponta em `src/scoring/protecao_social.py`, `src/scoring/recuperabilidade.py`, `FilaCobrancaHeap` (`src/estruturas/arquitetura_dados.py`), `src/pipeline/carregamento_inferencia.py`, `src/main.py` e `app.py`, validados por **10 testes específicos** (`tests/test_iptu_social.py`).
4. **Conformidade LGPD na coleta, ETL e interface Web:** Mascaramento determinístico de CPF/CNPJ estendido ao ETL (`_mascarar_cpf_cnpj_lgpd` em `src/etl/etl_sefin.py`, corrigindo `data/limpo/base_limpa.csv` e `data/pronto/base_pronta.csv` com `58.557` registros) e implementação no painel Streamlit (`app.py`) de **Política de Cookies LGPD** (`sitrib_lgpd_consent`) e **Termos de Uso (`v1.0`)**, além de protótipos simulados para `RF01` e `RF03`–`RF10`.

---

## 3. Entregáveis Executados (E1 a E4)

### E1 — Model Card Completo ([`docs/MODEL_CARD.md`](./MODEL_CARD.md))
Estruturado em **17 seções** segundo **Mitchell et al. (2019)**, escrito em linguagem acessível a gestores/cidadãos e precisa para a banca técnica:
* **Identificação e Arquitetura:** Pipeline `scikit-learn` com `ColumnTransformer` (`StandardScaler` em 6 variáveis numéricas + `OneHotEncoder(handle_unknown="ignore", sparse_output=False)` em 7 variáveis categóricas) e `RandomForestClassifier(n_estimators=150, max_depth=10, min_samples_split=5, random_state=42, n_jobs=1)`, integrado ao `ScoringRecuperabilidade` (`50%` propensão estatística + `50%` atributos materiais).
* **Desempenho Comparativo Real (`models/model_metrics.json`, Teste Temporal `2024`, $n = 359$):**

| Modelo | Acurácia | Precisão | Recall | F1-Score | ROC-AUC | Matriz de Confusão `[[VN, FP], [FN, VP]]` |
|---|---:|---:|---:|---:|---:|---|
| Regressão Logística (Baseline) | `0,9387` | `0,9510` | `0,9851` | `0,9677` | `0,9077` | `[[7, 17], [5, 330]]` |
| Árvore de Decisão (Baseline) | `0,8106` | `0,9963` | `0,8000` | `0,8874` | `0,8894` | `[[23, 1], [67, 268]]` |
| **Random Forest (Campeão no Pipeline)** | **`0,8552`** | **`0,9896`** | **`0,8537`** | **`0,9167`** | **`0,9154`** | **`[[21, 3], [49, 286]]`** |
| XGBoost (Gradient Boosting) | `0,8942` | `0,9714` | `0,9134` | `0,9415` | `0,8948` | `[[15, 9], [29, 306]]` |

* **Usos Permitidos vs. Usos Proibidos:** Apoio à triagem de canais amigáveis (WhatsApp, DDA, REFIS) apenas para não protegidos; proibição expressa de aplicação sobre beneficiários do IPTU Social ou elegibilidades indeterminadas, de decisões punitivas/ajuizamentos 100% automatizados sem revisão humana, de uso do score como prova de fraude/sonegação e de implantação produtiva sem retreinamento em dados reais.
* **Sub-representações e Vieses Registrados:** Apenas `24` casos negativos (`6,69%`) no corte de `2024`; `0` negativos em `Acima de 10 SM` e em 4 setores (`104 Sul`, `1104 Sul`, `208 Sul`, `Taquaralto Centro`); amostras reduzidas em `Setor Taquari` ($n=20$) e `Distrito de Taquaruçu` ($n=29$); e desempenho inferior para Pessoa Jurídica (acurácia `71,59%`) frente à Pessoa Física (`90,04%`).
* **Contestação (Art. 20 LGPD):** Fluxo administrativo para revisão cadastral/IPTU Social com suspensão imediata da cobrança preditiva; canal institucional oficial da SEFIN Palmas marcado honestamente como `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`, mantendo o contato acadêmico do repositório e do PO (`hyago.queiroz@mail.uft.edu.br`).

---

### E2 — Relatório de Impacto Algorítmico — RIA ([`docs/RIA.md`](./RIA.md))
Consolidado nas **4 seções obrigatórias**, apoiado pelo módulo reprodutível [`src/auditoria/fairness_explicabilidade.py`](../src/auditoria/fairness_explicabilidade.py) e pela saída JSON [`docs/auditoria_fairness_resultados.json`](./auditoria_fairness_resultados.json):

#### 1. Seção 1 — Mapeamento de Dados Pessoais/Sensíveis e LGPD
   * Diferenciação rigorosa das três camadas de dados (`data/divida_ativa_palmas.csv` sintético; coleta/ETL em `src/coleta/coleta_api.py` e `src/etl/etl_sefin.py` com `base_limpa.csv` e `base_pronta.csv` contendo `58.557` registros; e DDL 3FN em `src/banco/schema_3fn.sql`).
   * **Dados Pessoais Sensíveis (Art. 5º, II e Art. 11 da LGPD):** Enquadramento explícito da condição de **pessoa com deficiência de baixa renda** (`pcd_baixa_renda`), recomendando trânsito apenas de marcador booleano minimizado (`isencao_iptu_social`) sem exposição de laudos médicos na camada analítica.
   * **Segurança e Correção LGPD no ETL:** Expurgo em memória de contatos diretos (`telefone`, `celular`, `whatsapp`, `email`) em `coleta_api.py`, mais inclusão de `_mascarar_cpf_cnpj_lgpd` em `etl_sefin.py` na Sprint 5 (eliminando exposição de `1.079` registros com `cpf_cnpj` em claro nas versões correntes de `base_limpa.csv` e `base_pronta.csv`).
   * **Transparência Institucional:** Controlador/DPO, base legal formal (PGM/SEFIN) e tabela municipal de prazos de retenção/descarte permanecem explicitamente marcados como `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`.
   * **Governança Web no MVP (`app.py`):** Banner e modais de Política de Cookies (`sitrib_lgpd_consent`, separando *Estritamente necessários*, *Preferências* opt-in e *Estatísticas anônimas* opt-in) e Termos de Uso (`v1.0`, `01/12/2026`), além de protótipos simulados em sessão para `RF01` (RBAC/MFA) e `RF10` (logs ISO-8601).

#### 2. Seção 2 — Análise de Fairness (Paridade Demográfica e Igualdade de Oportunidade)
   * Executada sobre o modelo campeão no teste temporal `2024` ($n = 359$) e com análise complementar de sensibilidade em `2023–2024` ($n = 869$). Subgrupos sem denominador válido (ex.: `0` casos negativos para FPR/ROC-AUC) são preservados como `Não Avaliáveis` (`null`), nunca convertidos para zero.

| Dimensão Auditada (Teste 2024, $n=359$) | Grupo Maior Taxa | Grupo Menor Taxa | Disparidade Paridade Demográfica | Disparidade Igualdade de Oportunidade (TPR) | Causa Raiz / Ressalva |
|---|---|---|---|---|---|
| **`faixa_renda`** | `Acima de 10 SM`<br>DP `97,22%` / TPR `97,22%` | `Até 2 SM`<br>DP `61,73%` / TPR `75,81%` | **35,49 p.p.**<br>(razão `0,6350`) | **21,41 p.p.**<br>(razão `0,7798`) | Penalização sintética de -8/+8 pts em `generate_synthetic_data.py`; `faixa_renda` tem Permutation Importance `0,0957` |
| **`regiao`** | `Região Sul (Taquaralto)`<br>DP `85,96%` / TPR `89,09%` | `Setor Taquari`<br>DP `70,00%` / TPR `73,68%` | **15,96 p.p.**<br>(razão `0,8143`) | **15,41 p.p.**<br>(razão `0,8270`) | Proxy socioeconômico espacial + amostra reduzida em `Setor Taquari` ($n=20$, $n_{\text{neg}}=1$) e `Taquaruçu` ($n=29$) |
| **`bairro_setor` (14 setores)** | `Plano Diretor Sul (208 Sul)`<br>DP `96,43%` / TPR `96,43%` | `Plano Diretor Sul (704 Sul)`<br>DP `65,52%` / TPR `70,83%` | **30,91 p.p.**<br>(razão `0,6795`) | **25,60 p.p.**<br>(razão `0,7345`) | Todos os 14 setores têm $n \in [19, 33]$ no teste 2024; 4 setores com `0` negativos |

   * **Sensibilidade `2023–2024` ($n = 869$):** Confirma a persistência do viés por renda (**36,81 p.p.** em DP e **26,66 p.p.** em TPR entre `Acima de 10 SM` e `Até 2 SM`) e por região (**23,48 p.p.** em DP e **22,71 p.p.** em TPR entre `Distrito de Taquaruçu` e `Setor Taquari`).
   * **Mitigação Implementada e Planejada:** (i) Trava obrigatória do IPTU Social implementada em produção do protótipo (E3); (ii) Recomendação formal de remoção/neutralização de `faixa_renda` e proxies territoriais diretos, calibração pós-processamento e ampliação amostral periférica antes de retreinamento com dados reais da SEFIN.

#### 3. Seção 3 — Direito à Explicação (Art. 20 da LGPD)
   * **Método Implementado:** Importância global (MDI/Gini + *Permutation Importance* no ROC-AUC) e **decomposição local exata nos caminhos das 150 árvores** (*Tree Path / Saabas*) via `explicar_predicao_local_rf` (agregando as variáveis *One-Hot* de volta aos **13 atributos de negócio** com erro de reconstrução aditiva `0,0`), somada à decomposição dos 5 fatores do `ScoringRecuperabilidade`.
   * **Casos Auditados no Repositório (Base Sintética Teste 2024, taxa base treino = `53,53%`):**
     * **Caso 1 (`SEFIN-PMW-100801`, IPTU, Jardins Aureny, `2 a 5 SM`):** $P(\text{recuperável}) = 99,64\%$ (`classe_predita = 1`, `target_real = 1`, erro `0,0`), impulsionado por `possui_bens = Sim` (`+15,41 p.p.`), `juros_multas = 392,68` (`+6,44 p.p.`), `valor_principal = 1487,42` (`+5,23 p.p.`), `valor_total_divida = 1880,10` (`+5,18 p.p.`) e `contato_atualizado = Sim` (`+4,39 p.p.`).
     * **Caso 2 (`SEFIN-PMW-101456`, ITBI, Plano Diretor Norte, PJ, `2 a 5 SM`):** $P(\text{recuperável}) = 17,85\%$ (`classe_predita = 0` — **falso negativo** frente a `target_real = 1`, erro `0,0`), reduzido por `juros_multas = 34.134,76` (`-18,30 p.p.`), `valor_total_divida = 159.630,21` (`-15,89 p.p.`), `valor_principal = 125.495,45` (`-12,88 p.p.`) e `possui_bens = Não` (`-9,44 p.p.`). Demonstra na prática por que a decisão requer revisão humana.
   * **Integração no MVP:** O **Raio-X do Contribuinte** e o **Simulador Individual** no `app.py` exibem ao vivo tanto o gráfico de fatores do score quanto o texto explicativo em linguagem acessível gerado por `explicar_predicao_local_rf`.

#### 4. Seção 4 — Impactos Sociais e Recomendações
   * Declara explicitamente que o score apoia triagem administrativa e **jamais constitui prova de fraude ou má-fé**; formaliza supervisão humana (*human-in-the-loop*) e **auditoria periódica trimestral** (além de auditoria extraordinária a cada retreinamento ou alteração legal do IPTU Social).

---

### E3 — Proteção Formal do IPTU Social no Código (`src/scoring/protecao_social.py` + `tests/test_iptu_social.py`)
* **Módulo Dedicado ([`src/scoring/protecao_social.py`](../src/scoring/protecao_social.py)):** Define `StatusProtecaoSocial` (`PROTEGIDO_IPTU_SOCIAL`, `PENDENTE_VERIFICACAO`, `NAO_PROTEGIDO`) e `avaliar_protecao_social` cobrindo as **4 categorias protegidas oficiais** (`idoso`, `aposentado`, `pensionista`, `pcd_baixa_renda`), múltiplas categorias simultâneas, declarações textuais ou booleanas e colunas nominais/aliases.
* **Comportamento *Fail-Closed*:** Quando a elegibilidade não pode ser confirmada com segurança (`None`, `NaN`, `"Indeterminado"`, `"Pendente"`, ou ausência da coluna `isencao_iptu_social` — como ocorre em `data/divida_ativa_palmas.csv`), o registro recebe `PENDENTE_VERIFICACAO` e `elegivel_acao_preditiva = False`, sendo automaticamente bloqueado de ações preditivas, fila Heap e exportação CSV.
* **Camadas Blindadas:**
  1. `ScoringRecuperabilidade` (`src/scoring/recuperabilidade.py`): retorna `elegivel_acao_preditiva=False`, canal protetivo/social e `bloqueado_por_protecao_social=True`.
  2. `FilaCobrancaHeap` (`src/estruturas/arquitetura_dados.py`): recusa inserção de protegidos, `NaN`, strings equivalentes a `"Sim"`/`"Pendente"` e registros com `elegivel_acao_preditiva=False`.
  3. `PipelineInferencia` (`src/pipeline/carregamento_inferencia.py`): adiciona colunas sociais completas na inferência e fornece `filtrar_elegiveis_cobranca` e `exportar_ranking_cobranca_csv`.
  4. CLI (`src/main.py`) e MVP (`app.py`): exibem contadores sociais, bloqueiam emissão simulada (`RF07`) para protegidos/pendentes, exportam CSV apenas de elegíveis verificados e oferecem checkboxes das 4 categorias + opção indeterminada no Simulador Individual.
* **Comprovação por Testes Automatizados (`tests/test_iptu_social.py`):** **10/10 testes aprovados** cobrindo individualmente `Idoso`, `Aposentado`, `Pensionista`, `PCD Baixa Renda`, múltiplas categorias, elegibilidade indeterminada/nula (*fail-closed*), contribuinte não protegido com score alto, exclusão no ranking final (`priorizar_fila_cobranca`), bloqueio na fila Heap e exclusão garantida na exportação CSV.

---

### E4 — Portfólio Revisado (`README.md`, `app.py`, `/docs`, `/models`, `/notebooks`, `/tests`)
* **Site / Portfólio Interativo Online (MVP Streamlit Cloud):** [`https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/`](https://projetointegradorii-gbrff6kiby6jr9htctzez4.streamlit.app/) (detalhamento completo em [`docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md`](./DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md) e [`.pdf`](./DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.pdf)).
* **Painel MVP Streamlit (`app.py`, 2.087 linhas):** Gate de login simulado `RF01` (RBAC + MFA + bloqueio após 3 falhas), Política de Cookies LGPD (`sitrib_lgpd_consent`) + Termos de Uso `v1.0` e **5 abas integradas**:
  1. `Módulo 1: Ranking de Devedores` (Heap Máximo $O(\log n)$, trava IPTU Social, exportação segura CSV, Raio-X + Art. 20 LGPD e Simulador Individual);
  2. `Módulo 2: Mapa de Calor de Inadimplência` (PyDeck + Plotly);
  3. `Módulo 3: Projeção de Arrecadação` (Simulador REFIS + exportação CSV `RF09`);
  4. `Governança, Fairness & Auditoria (Sprint 5)` (split temporal, métricas e matrizes de confusão dos 4 modelos, tabelas de fairness e Permutation Importance, Política de Cookies e Termos de Uso);
  5. `Protótipos Complementares (RF03–RF10)` (cruzamento e alertas `RF03/RF04`, minuta de notificação `RF07` com bloqueio social, Portal do Cidadão `RF08` e trilha de auditoria em sessão `RF10`).
* **Suíte Completa de Testes:** **52/52 testes aprovados** em 6 arquivos (`test_coleta.py`: 11; `test_scoring.py`: 11; `test_pipeline_inferencia.py`: 10; `test_iptu_social.py`: 10; `test_integracao_mvp.py`: 5; `test_fairness_explicabilidade.py`: 5).

---

## 4. Marcos Semanais e Cronograma Cumprido

| Semana / Data | Marco Planejado | Execução Realizada e Evidência |
|---|---|---|
| **16/11 a 20/11/2026** | Análise de fairness concluída + grupos do IPTU Social formalmente excluídos | Implementados `src/scoring/protecao_social.py`, `src/auditoria/fairness_explicabilidade.py`, auditoria numérica (`docs/auditoria_fairness_resultados.json`) e suítes `tests/test_iptu_social.py` e `tests/test_fairness_explicabilidade.py` (regularização final em `30/11/2026`). |
| **23/11 a 25/11/2026** *(regularização 30/11 e revisão 03/12)* | ENTREGA Sprint 5: Model Card + RIA com as quatro seções revisadas e Portfólio pronto para a banca | Publicados `docs/MODEL_CARD.md`, `docs/RIA.md`, `docs/BACKLOG_PO_SPRINT5.md`, `docs/RELATORIO_EXECUCAO_SPRINT5.md`, `docs/diario_de_bordo_sprint5.md`, `docs/DOCUMENTACAO_FINAL_PORTFOLIO_SITRIB.md`/`.pdf`, atualização de `app.py` (aba Sprint 5, login simulado `RF01`, `RF03–RF10`, Cookies LGPD e Termos de Uso `v1.0`), publicação online no Streamlit Cloud, revisão do `README.md` e sincronização entre os repositórios da equipe e da Ludmylla. |

---

## 5. Matriz de Cumprimento da Rubrica de Avaliação

| Critério da Rubrica | Peso | O que foi verificado e entregue | Localização no Repositório |
|---|---:|---|---|
| **Model Card (E1)** | **30%** | 17 seções (Mitchell et al., 2019), linguagem leiga e técnica, algoritmo e hiperparâmetros reais, métricas reais de `model_metrics.json`, usos permitidos/proibidos, sub-representações, vieses e contestação (Art. 20). | [`docs/MODEL_CARD.md`](./MODEL_CARD.md) |
| **Fairness (E2, seção 2)** | **30%** | Paridade Demográfica e Igualdade de Oportunidade aplicadas por `faixa_renda`, `regiao`, `bairro_setor` e `tipo_pessoa` em `2024` ($n=359$) e `2023–2024` ($n=869$), expondo com honestidade a disparidade de `35,49 p.p.` em DP e `21,41 p.p.` em TPR + plano de mitigação. | [`docs/RIA.md`](./RIA.md) (Seção 2), [`src/auditoria/fairness_explicabilidade.py`](../src/auditoria/fairness_explicabilidade.py), [`docs/auditoria_fairness_resultados.json`](./auditoria_fairness_resultados.json) e [`tests/test_fairness_explicabilidade.py`](../tests/test_fairness_explicabilidade.py) |
| **LGPD e explicação (E2, seções 1 e 3)** | **25%** | Inventário das 3 camadas de dados, dados sensíveis (Art. 5º, II e Art. 11), mascaramento em `coleta_api.py` e `etl_sefin.py`, itens institucionais marcados como `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`, e explicação local exata (*Tree Path*, erro `0,0`) nos casos reais sintéticos `SEFIN-PMW-100801` e `SEFIN-PMW-101456`. | [`docs/RIA.md`](./RIA.md) (Seções 1 e 3), [`src/coleta/coleta_api.py`](../src/coleta/coleta_api.py), [`src/etl/etl_sefin.py`](../src/etl/etl_sefin.py) e [`app.py`](../app.py) |
| **IPTU Social (E3)** | **15%** | Exclusão formal dos 4 grupos protegidos (idosos, aposentados, pensionistas e PCD baixa renda) + trava *fail-closed* para indeterminados no scoring, `FilaCobrancaHeap`, pipeline, exportação CSV, CLI e Streamlit, comprovada por **10 testes automatizados**. | [`src/scoring/protecao_social.py`](../src/scoring/protecao_social.py), [`src/scoring/recuperabilidade.py`](../src/scoring/recuperabilidade.py), [`src/estruturas/arquitetura_dados.py`](../src/estruturas/arquitetura_dados.py), [`src/pipeline/carregamento_inferencia.py`](../src/pipeline/carregamento_inferencia.py) e [`tests/test_iptu_social.py`](../tests/test_iptu_social.py) |

---

## 6. Rastreabilidade da Equipe, Combinados Éticos e Comandos para a Banca

### 6.1. Participação da Equipe no Repositório (Commits, PRs e Documentação)
A participação individual dos 5 integrantes encontra-se registrada no histórico Git do repositório (incluindo o Merge PR #21 da branch `sprint-5-governanca-etica`, commits de regularização de governança e commits posteriores no MVP e portfólio), bem como em [`docs/diario_de_bordo_sprint5.md`](./diario_de_bordo_sprint5.md):

| Integrante | Papel | Foco Principal na Sprint 5 |
|---|---|---|
| **Hyago Queiroz** (`2026111524`) | Product Owner (PO) | Diagnóstico de fechamento ([`docs/BACKLOG_PO_SPRINT5.md`](./BACKLOG_PO_SPRINT5.md)), proteção formal dos 4 grupos do IPTU Social e trava *fail-closed*, auditoria de fairness/explicabilidade, mascaramento LGPD no ETL, Model Card, RIA e testes automatizados. |
| **Sofia Barros** (`2026111954`) | Equipe Técnica | Revisão técnica dos entregáveis de ML/fairness, merge do PR #21 (`sprint-5-governanca-etica` → `main`), implementação da Política de Cookies LGPD e Termos de Uso (`v1.0`) em `app.py` e revisão geral do repositório. |
| **Ludmylla Teixeira** (`2026111870`) | Equipe Técnica | Login simulado (`RF01`), protótipos complementares (`RF03`–`RF10`) em `app.py`, quadro comparativo de requisitos no `README.md`, revisão de documentação e sincronização final do repositório de entrega. |
| **Vitória Alves** (`2026110968`) | Scrum Master (SM) | Organização das cerimônias ágeis, revisão de interface do MVP em Streamlit, diário de bordo e consolidação das entregas Sprints 1–5. |
| **Maiara Ktidi Xerente** (`2026111868`) | Equipe Técnica | Apoio à conformidade ética e LGPD, avaliação de subgrupos e requisitos não funcionais de auditabilidade. |

### 6.2. Orientações Éticas Observadas
* **Honestidade intelectual:** Os vieses encontrados (`35,49 p.p.` em Paridade Demográfica por renda) e as limitações do conjunto sintético (`dataset shift` em 2024 e ausência de critérios jurídicos municipais oficiais para derivação automática do IPTU Social) estão reportados abertamente no Model Card, no RIA e no MVP.
* **Coleta e privacidade:** Respeito a `robots.txt` e *rate-limit* mínimo de `1,0s` em `coleta_api.py`, expurgo de contatos pessoais em memória e mascaramento de CPF/CNPJ antes da gravação em disco.
* **Pendências externas declaradas:** Definições jurídicas municipais exclusivas da Prefeitura/SEFIN/PGM de Palmas-TO (DPO, base legal formal, prazos de retenção e teto/idade oficial do IPTU Social) permanecem explicitadas como `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`, garantindo transparência total diante da banca.

### 6.3. Comandos de Reprodução e Verificação para a Banca
```powershell
# 1. Executar toda a suíte de testes automatizados (52 testes)
python -m unittest discover -s tests -v

# 2. Executar especificamente os testes do IPTU Social (10) e de Fairness/Explicabilidade (5)
python -m unittest tests.test_iptu_social tests.test_fairness_explicabilidade -v

# 3. Reproduzir a auditoria de fairness e explicabilidade local (gera docs/auditoria_fairness_resultados.json)
python -m src.auditoria.fairness_explicabilidade

# 4. Executar o pipeline CLI completo
python src/main.py --modelo random_forest_debt_model.joblib --dados data/divida_ativa_palmas.csv

# 5. Iniciar o painel MVP interativo (Streamlit)
streamlit run app.py
```
