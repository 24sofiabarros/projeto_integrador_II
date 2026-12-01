# Diagnóstico de Product Owner, Auditoria de Sprints e Backlog — Sprint 5

**Produto:** SITRIB — Sistema de Inteligência Tributária (SEFIN Palmas-TO)  
**Product Owner (PO):** Hyago Queiroz (`hyagoqueiroz-coder`)  
**Repositório oficial:** https://github.com/24sofiabarros/projeto_integrador_II  
**Data da auditoria de fechamento:** 30/11/2026 (prazo oficial da Sprint 5: 25/11/2026 — entrega tratada como fechamento e regularização, sem alteração de datas históricas)

> **Nota sobre fontes documentais e GitHub CLI:**  
> - O documento oficial da Sprint 5 (`PI_Sprint5_Entrega25nov2026.pdf`) foi lido integralmente a partir dos anexos da missão.  
> - Os PDFs `Atividade Final - Setup Ágil, Engenharia de Requisitos e Repositório Git.pdf`, `PI_Sprint2_Entrega02out2026.pdf`, `PI_Sprint3_Entrega27out2026.pdf` e `PI_Sprint4_Entrega11nov2026.pdf` **não estão presentes no workspace local**, motivo pelo qual os requisitos das etapas anteriores foram verificados exclusivamente a partir dos artefatos, códigos, commits e documentações efetivamente existentes no repositório (`README.md`, `docs/`, `src/`, `models/`, `notebooks/`, `tests/`).  
> - A CLI `gh` do GitHub não está instalada no ambiente local; portanto, a organização de backlog e critérios de aceite foi documentada localmente neste arquivo sem criação ou alteração automatizada de Issues remotas.

---

## 1. Auditoria das Sprints Anteriores e Atual

| Etapa | Elementos Verificados | Estado | Evidências Concretas no Repositório |
|---|---|---|---|
| **Atividade Final (Setup Ágil / Sprint 1)** | Requisitos, papéis, estrutura Git, documentação e priorização | **PARCIALMENTE IMPLEMENTADO** | `README.md` contém equipe (5 integrantes), 10 RFs (`RF01`–`RF10`), `docs/diagrama_casos_uso.png`, `docs/diagrama_classes.md`, `docs/Diagrama SITRIB.png`, estrutura `src/`. Contudo, `README.md` mantinha placeholders `[Preencher]` nas seções `2.2` (Papéis PO/SM), `2.4` (`RNF03`) e `2.5` (Matriz MoSCoW), além de referência quebrada `./docs/contribuidores.png`. |
| **Sprint 2** | Estruturas de dados, arquitetura, banco 3FN, diagrama ER, integração segura | **IMPLEMENTADO E TESTADO** (estruturas/SQL criados; execução PostgreSQL não testada localmente por ausência de instância Postgres) | `src/banco/schema_3fn.sql`, `src/banco/seed_piloto.sql`, `src/banco/consultas_validacao.sql`, `docs/diagrama_er.png`, `src/estruturas/arquitetura_dados.py` (executado e validado via testes unitários na `FilaCobrancaHeap`), `docs/arquitetura_dados.md`, `docs/integracao_api.md`, `docs/resumo_entregas_sprint2.md`. |
| **Sprint 3** | Coleta, ETL, IBGE, engenharia de atributos, EDA e reprodutibilidade | **IMPLEMENTADO E TESTADO** (com correção LGPD aplicada na Sprint 5) | `src/coleta/coleta_api.py`, `tests/test_coleta.py` (11 testes), `src/etl/etl_sefin.py`, `src/etl/enriquecimento_ibge.py`, `data/bruto/ibge_setores_palmas.csv`, `data/limpo/base_limpa.csv`, `data/pronto/base_pronta.csv`, `notebooks/eda_inadimplencia.ipynb`, `docs/relatorio_eda_inadimplencia.md`, `docs/mapa_inadimplencia_palmas.html`. *Correção Sprint 5:* `etl_sefin.py` não mascarava `cpf_cnpj` antes da escrita; corrigido com `_mascarar_cpf_cnpj_lgpd`. |
| **Sprint 4** | Split temporal, modelos baseline, modelo final, métricas, notebook e MVP | **IMPLEMENTADO E TESTADO** (em branch `feature/hyag-scoring-pipeline` não mesclada à `main` até a criação da branch de entrega) | `models/train_models.py`, `models/*.joblib` (4 modelos), `models/model_metrics.json`, `src/scoring/recuperabilidade.py`, `src/pipeline/carregamento_inferencia.py`, `src/main.py`, `app.py`, `tests/test_scoring.py` (11), `tests/test_pipeline_inferencia.py` (10), `tests/test_integracao_mvp.py` (4). *Ressalvas:* conjunto de validação `2023` separado em `train_models.py`, mas sem busca de hiperparâmetros; `notebooks/` possui EDA da Sprint 3, não havendo notebook específico de treino/avaliação da Sprint 4 (realizado em `models/train_models.py` e `app.py`). |
| **Sprint 5 (Governança e Ética)** | Model Card (E1), Fairness + RIA (E2), IPTU Social (E3) e Portfólio Revisado (E4) | **IMPLEMENTADO E TESTADO** (com pendências institucionais documentadas) | `docs/MODEL_CARD.md`, `docs/RIA.md`, `src/auditoria/fairness_explicabilidade.py`, `docs/auditoria_fairness_resultados.json`, `tests/test_fairness_explicabilidade.py` (5 testes), `src/scoring/protecao_social.py`, `tests/test_iptu_social.py` (10 testes), `app.py`, `README.md`, `docs/RELATORIO_EXECUCAO_SPRINT5.md`. *Bloqueio externo parcial:* critérios legais municipais exatos do IPTU Social (idade mínima, teto de renda) e itens jurídicos/LGPD da SEFIN seguem marcados como `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`. |

---

## 2. Matriz de Rastreabilidade de Requisitos

| ID | Requisito | Origem | Evidência Atual | Situação | Prioridade | Próxima Ação |
|---|---|---|---|---|---|---|
| **REQ-P0-01** | Recuperação e validação dos artefatos da Sprint 4 | Sprint 4 / Prompt PO | Branch `feature/hyag-scoring-pipeline` integrada à branch `sprint-5-governanca-etica`; modelos, pipeline, scoring e 25 testes validados | **Concluído** | P0 | Manter integridade na branch de entrega para PR na `main` |
| **REQ-P0-02** | Identificação do modelo e da versão utilizados | Sprint 5 E1 | `models/random_forest_debt_model.joblib` (`RandomForestClassifier`, `v1.1-sprint5`), SHA-256 `a1f6da3599ec` | **Concluído** | P0 | Documentado em `docs/MODEL_CARD.md` |
| **REQ-P0-03** | Recuperação das métricas por subgrupo | Sprint 5 E1/E2 | `src/auditoria/fairness_explicabilidade.py` e `docs/auditoria_fairness_resultados.json` | **Concluído** | P0 | Reexecutar quando houver base real SEFIN |
| **REQ-P0-04** | Auditoria de Paridade Demográfica | Sprint 5 E2 | Seção 2.2–2.4 de `docs/RIA.md` (disparidade de 35,49 p.p. por renda e 15,96 p.p. por região no teste 2024) | **Concluído** | P0 | Mitigação planejada pré-produção |
| **REQ-P0-05** | Auditoria de Igualdade de Oportunidade (TPR) | Sprint 5 E2 | Seção 2.2–2.4 de `docs/RIA.md` (disparidade de 21,41 p.p. por renda e 15,41 p.p. por região no teste 2024) | **Concluído** | P0 | Mitigação planejada pré-produção |
| **REQ-P0-06** | Proteção formal do IPTU Social no código | Sprint 5 E3 | `src/scoring/protecao_social.py`, `recuperabilidade.py`, `arquitetura_dados.py`, `carregamento_inferencia.py`, `app.py` | **Concluído (com ressalva institucional)** | P0 | Obter confirmação institucional de idade mínima, teto de renda e integração CadÚnico |
| **REQ-P0-07** | Testes automatizados da proteção IPTU Social (10 cenários) | Sprint 5 E3 | `tests/test_iptu_social.py` (10 testes aprovados) | **Concluído** | P0 | Manter na suíte CI/local |
| **REQ-P0-08** | Model Card completo (17 tópicos, Mitchell et al. 2019) | Sprint 5 E1 | `docs/MODEL_CARD.md` | **Concluído** | P0 | Validar contato institucional SEFIN para contestação |
| **REQ-P0-09** | RIA com 4 seções obrigatórias (LGPD, Fairness, Explicação Art. 20, Impactos Sociais) | Sprint 5 E2 | `docs/RIA.md` + `tests/test_fairness_explicabilidade.py` | **Concluído (itens institucionais pendentes)** | P0 | Validar base legal, DPO e prazo de retenção com PGM/SEFIN |
| **REQ-P1-01** | Portfólio revisado, README atualizado e integração no MVP | Sprint 5 E4 | `README.md`, `app.py`, `/docs`, `/models` | **Concluído** | P1 | Revisão final do PO e abertura de PR para `main` |
| **REQ-P1-02** | Segurança LGPD nas bases versionadas | Auditoria Fase 5 | Mascaramento de `cpf_cnpj` em `src/etl/etl_sefin.py`, `base_limpa.csv` e `base_pronta.csv` | **Concluído nos arquivos atuais** | P1 | Avaliar limpeza de histórico remoto se equipe decidir |
| **REQ-P2-01** | Refinamentos visuais adicionais e RBAC/MFA completo em produção | Sprint 1 RF01 / P2 | RF01 especificado em `README.md`; fora do escopo do protótipo Streamlit local | **Postergado (P2/Produção)** | P2 | Planejar para fase produtiva na SEFIN |

---

## 3. Backlog Organizado para Encerramento da Sprint 5 (Referência para Issues GitHub)

Como a CLI `gh` não está disponível no ambiente, seguem as especificações prontas para registro caso a equipe deseje espelhar no GitHub Issues:

1. **[P0] `[Sprint 5][E1] Publicar Model Card completo (Mitchell et al., 2019) em docs/MODEL_CARD.md`**
   * *Critérios de aceitação:* 17 seções obrigatórias preenchidas com base no `random_forest_debt_model.joblib`, métricas reais de `model_metrics.json`, declaração explícita de dados sintéticos, ausência de validação em produção e métricas por renda/região. -> **Atendido em `docs/MODEL_CARD.md`.**
2. **[P0] `[Sprint 5][E2] Implementar auditoria de Fairness e Explicabilidade e publicar RIA em docs/RIA.md`**
   * *Critérios de aceitação:* Paridade Demográfica e Igualdade de Oportunidade executadas sobre o teste temporal 2024; grupos sem denominador marcados como não avaliáveis; explicação local real gerada a partir do modelo; 4 seções da LGPD/RIA completas. -> **Atendido em `src/auditoria/fairness_explicabilidade.py`, `tests/test_fairness_explicabilidade.py` e `docs/RIA.md`.**
3. **[P0] `[Sprint 5][E3] Implementar exclusão formal do IPTU Social em todas as camadas e suíte de 10 testes`**
   * *Critérios de aceitação:* Proteção para idosos, aposentados, pensionistas e PCD baixa renda + fail-closed para indeterminados em scoring, Heap, pipeline, exportação CSV e Streamlit, comprovada por 10 testes automatizados. -> **Atendido em `src/scoring/protecao_social.py` e `tests/test_iptu_social.py`.**
4. **[P1] `[Sprint 5][E4] Consolidar portfólio em /docs, atualizar README.md, corrigir falhas de integração/LGPD e publicar branch`**
   * *Critérios de aceitação:* README com 12 seções, modelo campeão padrão no Streamlit, mascaramento LGPD no ETL, suíte de testes executada e branch `sprint-5-governanca-etica` publicada no `origin`. -> **Atendido.**
5. **[P0-Institucional] `[Governança/SEFIN] Confirmar critérios legais do IPTU Social, base legal LGPD, DPO e prazo de retenção`**
   * *Critérios de aceitação:* Parecer formal da SEFIN/PGM Palmas sobre idade mínima, teto de renda, cadastro oficial, controlador/DPO, base legal específica e tabela de temporalidade. -> **Aberto (dependência institucional externa).**
