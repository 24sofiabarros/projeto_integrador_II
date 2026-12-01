# Relatório de Execução — Sprint 5 (Governança e Ética)

**Produto:** SITRIB — Sistema de Inteligência Tributária (Priorização da Cobrança da Dívida Ativa de Palmas-TO)  
**Repositório oficial:** https://github.com/24sofiabarros/projeto_integrador_II  
**Branch de fechamento:** `sprint-5-governanca-etica` (ramificada a partir de `feature/hyag-scoring-pipeline` para preservar integralmente as entregas da Sprint 4 e de `main`)  
**Product Owner / Autor dos commits da Sprint 5:** `Hyago Herrcolis Silva Queiroz <hyago.queiroz@mail.uft.edu.br>` (`hyagoqueiroz-coder`)  
**Data de execução e regularização:** 30/11/2026 (prazo oficial da Sprint 5: 25/11/2026)

---

## A. Diagnóstico Inicial

1. **Estado inicial do repositório Git:**
   * A branch ativa local era `feature/hyag-scoring-pipeline`, contendo 5 commits da Sprint 4 (`1a5415b`, `47989a8`, `07d7e6a`, `5062cf8`, `3270c04`) **ainda não mesclados à `main`** (`5485b7f`).
   * A árvore de trabalho estava limpa, sem conflitos ou arquivos não rastreados.
   * Divergência documental observada: `README.md` e `app.py` grafavam `Hyag Queiroz`, enquanto a configuração Git registra `Hyago Herrcolis Silva Queiroz` (`hyagoqueiroz-coder`). Nenhuma autoria histórica foi alterada.
   * Os PDFs de `Atividade Final`, `Sprint 2`, `Sprint 3` e `Sprint 4` não constavam no workspace; apenas `PI_Sprint5_Entrega25nov2026.pdf` foi fornecido integralmente nos anexos da missão. A CLI `gh` não estava instalada no ambiente.
2. **Problemas técnicos e de governança identificados na auditoria:**
   * **E1 e E2 (Sprint 5):** `docs/MODEL_CARD.md` e `docs/RIA.md` não existiam; não havia módulo nem evidência numérica de auditoria de *fairness* ou explicabilidade por subgrupo.
   * **E3 (IPTU Social — falha silenciosa crítica):** `src/scoring/recuperabilidade.py` usava `bool(row.get("isencao_iptu_social", False))`. Em `data/divida_ativa_palmas.csv` (que não possui essa coluna), um `NaN` acidental era convertido por `bool(NaN)` em `True`, bloqueando toda a fila em `test_integracao_mvp.py` (`test_integracao_fila_heap_maximo_com_dados_inferidos` passava com ranking vazio `[]`!). Além disso, não havia suporte às 4 categorias protegidas (idosos, aposentados, pensionistas, pessoas com deficiência de baixa renda), nem bloqueio *fail-closed* explícito na ordenação padrão e na exportação CSV do Streamlit (`app.py`).
   * **Bug no MVP Streamlit (`app.py`):** `available_models` ordenava arquivos alfabeticamente, selecionando `decision_tree_baseline.joblib` como padrão em vez do campeão `random_forest_debt_model.joblib`; o Simulador Individual falharia caso `active_model_name == "Nenhum modelo ativo"`.
   * **Exposição de dados na camada ETL (Sprint 3):** `src/etl/etl_sefin.py` não aplicava mascaramento de `cpf_cnpj` antes de gravar `data/limpo/base_limpa.csv` e `data/pronto/base_pronta.csv` (1.079 registros oriundos de `despesas.csv` do Portal da Transparência continham números sem máscara, incluindo ~120 com 9 a 11 dígitos compatíveis com CPF, embora `nome` fosse 100% nulo).
   * **Documentação (`README.md`):** Mantinha placeholders `[Preencher]` da Sprint 1 e referência a `./docs/contribuidores.png` inexistente.
   * **Pendências de Sprints anteriores:** Conjunto de validação `2023` (`X_val`) separado em `models/train_models.py`, porém sem uso efetivo em tunagem; `notebooks/` contém apenas o notebook de EDA da Sprint 3 (`eda_inadimplencia.ipynb`).

---

## B. Ações Executadas

### Arquivos Criados
* `src/scoring/protecao_social.py` — Motor formal de avaliação e proteção do IPTU Social (4 categorias oficiais + bloqueio *fail-closed* para elegibilidade indeterminada).
* `src/auditoria/__init__.py` e `src/auditoria/fairness_explicabilidade.py` — Auditoria reprodutível de Paridade Demográfica, Igualdade de Oportunidade, importância global (MDI + Permutation Importance) e decomposição local exata nos caminhos das árvores do Random Forest.
* `docs/auditoria_fairness_resultados.json` — Resultados verificados da auditoria sobre `random_forest_debt_model.joblib` (teste 2024, $n=359$, e sensibilidade 2023–2024, $n=869$).
* `docs/MODEL_CARD.md` — Model Card completo no formato Mitchell et al. (2019).
* `docs/RIA.md` — Relatório de Impacto Algorítmico completo (4 seções obrigatórias).
* `docs/BACKLOG_PO_SPRINT5.md` — Auditoria de Sprints, matriz de rastreabilidade e backlog P0/P1/P2 do Product Owner.
* `docs/RELATORIO_EXECUCAO_SPRINT5.md` — Este relatório de execução.
* `tests/test_iptu_social.py` — 10 testes obrigatórios cobrindo todas as categorias protegidas, múltiplas categorias, indeterminados, não protegidos, score alto, ranking final e exportações.
* `tests/test_fairness_explicabilidade.py` — 5 testes automatizados de fairness (inclusive grupos sem positivos reais marcados como `None`, não `0`), importância global e reconstrução aditiva exata local.

### Arquivos Modificados e Erros Corrigidos
* `src/scoring/recuperabilidade.py` e `src/scoring/__init__.py` — Integração com `avaliar_protecao_social` em `calcular_score_individual` e `calcular_score_lote`; preservação de faixa analítica para estatística/auditoria nos casos indeterminados com bloqueio rigoroso do encaminhamento (`elegivel_acao_preditiva=False`).
* `src/estruturas/arquitetura_dados.py` — Blindagem de `FilaCobrancaHeap.inserir_divida` contra `None`, `NaN`, strings `"Não"`/`"Sim"` e `elegivel_acao_preditiva=False`.
* `src/pipeline/carregamento_inferencia.py` — Adição de `filtrar_elegiveis_cobranca`, `exportar_ranking_cobranca_csv`, metadados sociais em `executar_inferencia` e reforço em `priorizar_fila_cobranca`.
* `src/main.py` — Exibição dos contadores de governança social no resumo da CLI.
* `app.py` — Ordenação do modelo campeão (`random_forest_debt_model.joblib`) como padrão; filtro de escopo de governança no Módulo 1; exportação CSV segura via `exportar_ranking_cobranca_csv`; checkboxes das 4 categorias do IPTU Social e indeterminado no Simulador Individual; explicação local do modelo (Art. 20 LGPD); aba `Governança, Fairness & Auditoria (Sprint 5)` com tabelas de fairness e Permutation Importance.
* `src/etl/etl_sefin.py`, `data/limpo/base_limpa.csv`, `data/pronto/base_pronta.csv` e `.gitignore` — Adição de `_mascarar_cpf_cnpj_lgpd` no ETL, mascaramento dos arquivos ETL versionados atuais e inclusão de `logs/` no `.gitignore`.
* `tests/test_integracao_mvp.py` — Correção da amostra do teste `test_integracao_fila_heap_maximo_com_dados_inferidos` (agora valida explicitamente os 29 elegíveis e exclusão do beneficiário social) e inclusão do teste `test_etl_mascaramento_lgpd_e_base_pronta`.
* `README.md` — Adição das 12 seções executivas de fechamento, atualização da Sprint 5 e correção da referência quebrada de imagem.

---

## C. Resultado dos Entregáveis e Matriz de Validação

| Requisito / Entregável | Implementação | Teste / Evidência | Resultado |
|---|---|---|---|
| **E1 — Model Card Completo** | `docs/MODEL_CARD.md` (17 tópicos, dados sintéticos explicitados, sem alegar validação em produção) | Revisão completa contra `models/train_models.py`, `models/model_metrics.json` e `docs/auditoria_fairness_resultados.json`; contato institucional SEFIN marcado como pendente | **APROVADO** |
| **E2.1 — RIA Seção 1 (LGPD)** | `docs/RIA.md` (Seção 1) + mascaramento em `etl_sefin.py`, `base_limpa.csv` e `base_pronta.csv` | `test_etl_mascaramento_lgpd_e_base_pronta` + `test_coleta.py` (5 testes LGPD); definição jurídica de DPO/base legal/retenção marcada `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL` | **PARCIALMENTE APROVADO** *(itens institucionais externos pendentes)* |
| **E2.2 — RIA Seção 2 (Fairness)** | `src/auditoria/fairness_explicabilidade.py` + `docs/RIA.md` (Seção 2) + `docs/auditoria_fairness_resultados.json` | `tests/test_fairness_explicabilidade.py` (5 testes aprovados); Paridade Demográfica e Igualdade de Oportunidade calculadas em `faixa_renda`, `regiao` e `bairro_setor` | **APROVADO** |
| **E2.3 — RIA Seção 3 (Explicação Art. 20 LGPD)** | `calcular_importancia_global_rf` + `explicar_predicao_local_rf` + `docs/RIA.md` (Seção 3) | Reconstrução aditiva exata (`erro = 0.0`) validada em 2 exemplos reais sintéticos do teste 2024 e testada em `test_explicacao_local_aditiva_exata` | **APROVADO** |
| **E2.4 — RIA Seção 4 (Impactos Sociais)** | `docs/RIA.md` (Seção 4) | Riscos, grupos afetados, supervisão humana, caráter auxiliar do score e auditoria trimestral documentados | **APROVADO** |
| **E3 — Proteção IPTU Social** | `src/scoring/protecao_social.py`, `recuperabilidade.py`, `arquitetura_dados.py`, `carregamento_inferencia.py`, `app.py` | `tests/test_iptu_social.py` (10 testes obrigatórios aprovados) + CLI `src/main.py`; critérios legais municipais exatos permanecem dependentes de confirmação institucional (fail-closed ativo) | **PARCIALMENTE APROVADO** *(implementação técnica e testes aprovados; regras legais municipais pendentes de confirmação)* |
| **E4 — Portfólio Revisado** | `README.md`, `app.py`, `docs/`, `models/`, `tests/` | `python -m unittest discover tests -v` (**52 testes em 13,823s — OK**); `py_compile`, CLI `src/main.py` e validação interativa Streamlit `AppTest` (**0 exceções** no carregamento inicial e nos fluxos de simulador `Idoso` e `Não Protegido`) | **APROVADO** |

---

## D. Histórico de Publicação (Git e GitHub)

* **Branch publicada:** `sprint-5-governanca-etica` (baseada em `feature/hyag-scoring-pipeline`)
* **Autor Git configurado:** `Hyago Herrcolis Silva Queiroz <hyago.queiroz@mail.uft.edu.br>`
* **Remoto oficial (`origin`):** `https://github.com/24sofiabarros/projeto_integrador_II.git`
* **Commits da Sprint 5 nesta branch:**
  1. `6cae9a6` — `fix(iptu-social): protect eligible beneficiaries and fail-closed indeterminate records`
  2. `96e92b5` — `test(iptu-social): add mandatory protection tests and fix integration sample`
  3. `25e4c6e` — `feat(fairness): implement subgroup fairness audit and local explainability`
  4. `80ff4ba` — `fix(security): mask cpf_cnpj in ETL pipeline and update gitignore`
  5. `da29ffd` — `docs(sprint-5): add model card, RIA, PO backlog and update MVP and README`
  6. `960f816` — `docs(sprint-5): add Sprint 5 execution report`
  7. Commit subsequente registrando a verificação interativa `AppTest` do MVP neste relatório.
* **Observação sobre PR/Merge na `main`:** Como a CLI `gh` não está disponível no ambiente local, o push é realizado para a branch `sprint-5-governanca-etica` preservando `main` e permitindo abertura de Pull Request pela interface web do GitHub.

---

## E. Pendências e Decisões que Exigem Validação Institucional / do PO

1. **Critérios jurídicos oficiais do IPTU Social (SEFIN / CTM Palmas-TO):** Definir formalmente idade mínima para idosos, teto exato de renda para baixa renda/PCD e fonte cadastral oficial (CadÚnico/SEFIN) antes de habilitar classificação automática a partir de variáveis demográficas. Enquanto não definidos, o sistema permanece em modo *fail-closed* para elegibilidades não confirmadas.
2. **Definições formais LGPD (SEFIN / PGM Palmas-TO):** Confirmar controlador/operador em produção, Encarregado (DPO), enquadramento legal específico (Art. 7º/11 LGPD + legislação municipal), canal oficial de contestação ao cidadão e prazos de retenção/descarte documental.
3. **Retreinamento e mitigação de viés pré-produção:** Avaliar remoção de `faixa_renda` e proxies territoriais diretos quando houver dados históricos reais da SEFIN, além de executar tunagem/calibração efetiva no conjunto de validação temporal e ampliar amostragem de setores periféricos (`Setor Taquari`, `Taquaruçu`, `Jardins Aureny`).
4. **Requisitos de segurança produtiva (`RF01` e `RF10`):** Implementar autenticação/RBAC/MFA e trilha de auditoria imutável antes de expor o painel Streamlit fora de ambiente acadêmico local.
5. **Governança Git / GitHub:** Revisar e aprovar Pull Request da branch `sprint-5-governanca-etica` (que já consolida `feature/hyag-scoring-pipeline`) para `main` na interface do GitHub, além de avaliar se a equipe deseja registrar as Issues documentadas em `docs/BACKLOG_PO_SPRINT5.md`.
6. **Histórico remoto da Sprint 3:** Os arquivos `data/limpo/base_limpa.csv` e `data/pronto/base_pronta.csv` tiveram `cpf_cnpj` mascarados nos commits atuais, mas versões anteriores sem máscara continuam no histórico da `main` (commit `884d1bf`); decidir em equipe se há necessidade de limpeza de histórico remoto.

---

## F. Avaliação Final

**Classificação do Produto:** **PRONTO COM RESSALVAS** (para fechamento acadêmico da Sprint 5 em ambiente protótipo/sintético).

* **Justificativa objetiva:** Todos os quatro entregáveis técnicos e documentais da Sprint 5 (E1 Model Card, E2 RIA com 4 seções + auditoria numérica de Paridade Demográfica, Igualdade de Oportunidade e Explicabilidade, E3 Proteção formal do IPTU Social com 10 testes obrigatórios e E4 Portfólio revisado) foram implementados, executados e verificados com **52/52 testes automatizados aprovados**. As ressalvas refletem exclusivamente decisões jurídicas/institucionais ausentes da Prefeitura de Palmas-TO (critérios legais do IPTU Social, DPO/base legal/retenção LGPD) e o fato de os modelos terem sido avaliados sobre base sintética sem validação em produção real.
