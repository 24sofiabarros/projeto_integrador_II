# Diário de Bordo e Governança Ágil — Sprint 5 (Governança e Ética)

> **Projeto:** SITRIB — Sistema de Inteligência Tributária (Priorização da Dívida Ativa de Palmas-TO, Opção D)  
> **Curso / Eixo:** Bacharelado Interdisciplinar em Inteligência Artificial (BIINAR) — UFT Palmas | Eixo II 2026/2  
> **Módulo 7:** Ética em Dados, Impactos Sociais e LGPD | **Coordenação:** Prof. Dr. David Nadler Prata  
> **Scrum Master:** Vitória Alves | **Product Owner:** Hyago Queiroz

---

## 1. Quadro de Entregas e Rastreabilidade (5 Integrantes)

| Integrante | Papel | Entregável / Foco Sprint 5 | Peso na Rubrica | Artefatos Associados | Status |
| :--- | :--- | :--- | :---: | :--- | :---: |
| **Sofia Barros** | Equipe Técnica (ML, Fairness & LGPD Web) | Revisão técnica de fairness e explicabilidade, merge do PR #21 (`sprint-5-governanca-etica` → `main`), implementação da Política de Cookies LGPD (`sitrib_lgpd_consent`) e Termos de Uso (`v1.0`) no Streamlit e revisão geral | E1 (30%) + E2 (30%) | `src/auditoria/fairness_explicabilidade.py`, `docs/MODEL_CARD.md`, `app.py` | Concluído (`main`) |
| **Hyago Queiroz** | Product Owner & Pipeline | Diagnóstico de fechamento, blindagem formal dos 4 grupos do **IPTU Social** (*fail-closed*) em domínio/scoring/heap/pipeline, auditoria numérica de fairness e explicabilidade local, mascaramento LGPD no ETL, Model Card, RIA e testes | E1 + E2 + E3 (15%) | `src/scoring/protecao_social.py`, `src/scoring/recuperabilidade.py`, `src/pipeline/carregamento_inferencia.py`, `src/auditoria/fairness_explicabilidade.py`, `docs/MODEL_CARD.md`, `docs/RIA.md`, `tests/test_iptu_social.py`, `tests/test_fairness_explicabilidade.py` | Concluído (`main`) |
| **Maiara Xerente** | Equipe Técnica (Ética & LGPD) | Apoio à conformidade ética e LGPD, avaliação de subgrupos vulneráveis e requisitos não funcionais de auditabilidade (`RNF03`–`RNF05`) | E2 (30% + 25%) | `docs/RIA.md`, `README.md` | Concluído (`main`) |
| **Ludmylla Teixeira** | Equipe Técnica (MVP, Protótipos & Entrega) | Login simulado (`RF01`), protótipos complementares (`RF03`–`RF10`) no Streamlit, comparativo de requisitos no `README.md`, revisão do portfólio e sincronização final do repositório de entrega | E1 + E4 | `app.py`, `README.md`, `docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md` | Concluído (`main`) |
| **Vitória Alves** | Scrum Master & Interface MVP | Orquestração ágil da Sprint 5, revisão da interface MVP no Streamlit e consolidação de entrega/diário de bordo | E4 + Governança | `app.py`, `README.md`, `docs/diario_de_bordo_sprint5.md` | Concluído (`main`) |

---

## 2. Cerimônias Ágeis

### 2.1. Daily / Status Check de Fechamento (30/11/2026 a 03/12/2026)
- **O que foi feito:**
  - Auditoria empírica dos 4 modelos `.joblib` sobre o corte temporal de teste 2024 ($N = 359$), reconciliando os valores exatos de `models/model_metrics.json`.
  - Execução de 2+ testes formais de *fairness* (Paridade Demográfica e Igualdade de Oportunidade por `faixa_renda`, `regiao`, `bairro_setor` e `tipo_pessoa`), com registro honesto do viés socioeconômico em `docs/auditoria_fairness_resultados.json` e plano de mitigação.
  - Implementação da proteção formal dos 4 grupos do **IPTU Social** (e trava *fail-closed* para indeterminados) no domínio, scoring, `FilaCobrancaHeap`, pipeline, CLI e MVP, além de mascaramento de `cpf_cnpj` no ETL (`_mascarar_cpf_cnpj_lgpd`), validada por **52 testes automatizados (100% aprovados)** em 6 suítes.
  - Publicação completa de `docs/MODEL_CARD.md`, `docs/RIA.md`, `docs/BACKLOG_PO_SPRINT5.md`, `docs/RELATORIO_EXECUCAO_SPRINT5.md` e `docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md`/`.pdf`, além do merge via Pull Request #21 para `main` e acréscimo de login simulado `RF01`, protótipos `RF03`–`RF10`, Política de Cookies LGPD e Termos de Uso `v1.0` no `app.py`.
- **Pendências institucionais externas (para eventual fase produtiva):**
  - Confirmação formal pela SEFIN/PGM Palmas-TO de idade mínima legal, teto de renda oficial do IPTU Social, base CadÚnico, controlador/DPO, base legal específica e tabela de temporalidade/retenção LGPD (`PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`).
- **Impedimentos e Riscos Monitorados:**
  - **Prazo oficial encerrado em 25/11/2026 às 23h59:** entrega regularizada tecnicamente em `30/11/2026` e revisada em `03/12/2026`.
  - **Dependências de ambiente:** `shap`, `lime` e `fairlearn` não constam em `requirements.txt` (mitigado com `permutation_importance` em `scikit-learn` e decomposição aditiva exata nos caminhos das 150 árvores do Random Forest via `explicar_predicao_local_rf`, erro `0,0`).

### 2.2. Checklist de Sprint Review (Prontidão para Banca)
- [x] **Model Card (30%):** Linguagem acessível + técnica em 17 seções, usos proibidos, métricas por subgrupo, sub-representações da base sintética, análise honesta de viés e canal de contestação (`docs/MODEL_CARD.md`).
- [x] **Fairness (30%):** Paridade Demográfica e Igualdade de Oportunidade por `faixa_renda`, `regiao`, `bairro_setor` e `tipo_pessoa`, com registro transparente de disparidades e plano de mitigação (`docs/RIA.md` e `docs/auditoria_fairness_resultados.json`).
- [x] **LGPD e Explicação (25%):** Base legal/pendências institucionais mapeadas, minimização/anonimização (`src/coleta/coleta_api.py` e `src/etl/etl_sefin.py`), Política de Cookies + Termos de Uso `v1.0` no Streamlit e exemplos reais sintéticos explicados para Art. 20 (`SEFIN-PMW-100801` e `SEFIN-PMW-101456`).
- [x] **IPTU Social (15%):** Exclusão formal de idosos, aposentados, pensionistas e PcD de baixa renda + trava *fail-closed* comprovada via `python -m unittest discover -s tests -v` (**52/52 aprovados**, sendo 10 testes dedicados em `tests/test_iptu_social.py`).
- [x] **Git & PRs:** Pull Request #21 (`sprint-5-governanca-etica`) mesclado à `main`, complementado pelos commits de MVP (`40eba8f`, `cc7248e`), revisão final do portfólio e sincronização do repositório de entrega (`ludmyllateixeira-dot/projeto_integrador_II`).

### 2.3. Retrospectiva da Sprint 5
- **Pontos Positivos:** A auditoria transparente revelou vieses reais (como o peso de `faixa_renda` e uma falha silenciosa no tratamento de valores ausentes do IPTU Social) e permitiu corrigir e documentar tudo com evidências verificáveis e testes automatizados.
- **Pontos de Melhoria:** Antecipar a integração contínua e a abertura de PRs ao longo da semana da sprint para evitar acúmulo de fechamento pós-prazo e concentração de commits na reta final.

---

## 3. Histórico de Rastreabilidade e Publicação no Git

* **Pull Request da Sprint 5:** PR #21 (`24sofiabarros/sprint-5-governanca-etica` → `main`), integrando também a entrega pendente da Sprint 4 (`feature/hyag-scoring-pipeline`).
* **Evolução pós-merge na `main`:**
  * `40eba8f` — Login mockado (`RF01`) e protótipos simulados `RF03`–`RF10` no Streamlit (`app.py`).
  * `cc7248e` — Política de Cookies LGPD (`sitrib_lgpd_consent`) e Termos de Uso (`v1.0`) no Streamlit (`app.py`).
  * Revisão final de `README.md`, documentos `/docs` e publicação do consolidado [`docs/ENTREGA_SPRINT5_GOVERNANCA_ETICA.md`](./ENTREGA_SPRINT5_GOVERNANCA_ETICA.md) (e `.pdf`) no repositório de entrega (`ludmyllateixeira-dot/projeto_integrador_II`).

```powershell
# Comandos de verificação utilizados no fechamento
python -m unittest discover -s tests -v
python -m src.auditoria.fairness_explicabilidade
streamlit run app.py
```
