# Diário de Bordo e Governança Ágil — Sprint 5 (Governança e Ética)

> **Projeto:** SITRIB — Sistema de Inteligência Tributária (Priorização da Dívida Ativa de Palmas-TO, Opção D)  
> **Curso / Eixo:** Bacharelado Interdisciplinar em Inteligência Artificial (BIINAR) — UFT Palmas | Eixo II 2026/2  
> **Módulo 7:** Ética em Dados, Impactos Sociais e LGPD | **Coordenação:** Prof. Dr. David Nadler Prata  
> **Scrum Master:** Vitória Alves | **Product Owner:** Hyago Queiroz

---

## 1. Quadro de Entregas e Rastreabilidade (5 Integrantes)

| Integrante | Papel | Entregável / Foco Sprint 5 | Peso na Rubrica | Artefatos Associados | Status |
| :--- | :--- | :--- | :---: | :--- | :---: |
| **Sofia Barros** | Equipe Técnica (ML & Fairness) | Auditoria de *fairness* por subgrupo, experimento de mitigação, explicabilidade global/local e revisão técnica do Model Card | E1 (30%) + E2 (30%) | `src/auditoria/auditoria_etica.py`, `docs/model_card.md` | Pronto para PR |
| **Hyago Queiroz** | Product Owner & Pipeline | Blindagem formal dos 4 grupos do **IPTU Social** (idosos, aposentados, pensionistas e PcD de baixa renda) no scoring/pipeline e suíte de testes | E3 (15%) | `src/scoring/recuperabilidade.py`, `src/pipeline/carregamento_inferencia.py`, `tests/test_iptu_social.py` | Pronto para PR |
| **Maiara Xerente** | Equipe Técnica (Ética & LGPD) | Redação do **Relatório de Impacto Algorítmico (RIA)** em 4 seções: mapeamento LGPD, testes de equidade, explicabilidade (Art. 20) com caso real e impactos sociais | E2 (30% + 25%) | `docs/relatorio_impacto_algoritmico.md` | Pronto para PR |
| **Ludmylla Teixeira** | Equipe Técnica (Documentação & ETL) | Consolidação do **Model Card** (Mitchell et al., 2019), reconciliação de métricas (`model_metrics.json`) e correção da flag social na carga ETL 3FN | E1 (30%) + E3 (15%) | `docs/model_card.md`, `src/etl/etl_sefin.py` | Pronto para PR |
| **Vitória Alves** | Scrum Master & MVP | Orquestração da Sprint 5, exclusão padrão de protegidos no painel/exportação CSV do MVP, revisão do portfólio (`README.md`) e registro deste Diário de Bordo | E4 + Governança | `app.py`, `README.md`, `docs/diario_de_bordo_sprint5.md` | Pronto para PR |

---

## 2. Cerimônias Ágeis

### 2.1. Daily / Status Check de Fechamento (30/11/2026)
- **O que foi feito:**
  - Auditoria empírica dos 4 modelos `.joblib` sobre o corte temporal de teste 2024 ($N = 359$), reconciliando os valores exatos de `models/model_metrics.json`.
  - Execução de 2+ testes formais de *fairness* (Paridade Demográfica e Igualdade de Oportunidade por `faixa_renda` e `regiao`), com registro honesto do viés socioeconômico e experimento de mitigação.
  - Implementação da proteção formal dos 4 grupos do **IPTU Social** no scoring, pipeline, ETL e MVP, validada por **41 testes automatizados (100% aprovados)**.
  - Redação completa de `docs/model_card.md` e `docs/relatorio_impacto_algoritmico.md` e consolidação do portfólio no `README.md`.
- **O que falta executar (imediato):**
  - Criação da *branch* `feat/sprint5-governanca-etica`, commits individuais dos 5 integrantes, abertura/merge do Pull Request para `main` e alinhamento formal com a coordenação.
- **Impedimentos e Riscos Monitorados:**
  - **Prazo oficial encerrado em 25/11/2026 às 23h59:** risco de aplicação de desconto de 20% por dia útil de atraso (3 dias úteis até 30/11/2026), salvo acordo prévio com a coordenação.
  - **Dependências de ambiente:** `shap`, `lime` e `fairlearn` não constam em `requirements.txt` (mitigado com `permutation_importance` e análise marginal nativa em `scikit-learn`, mantendo recomendação de inclusão de `shap` para produção).

### 2.2. Checklist de Sprint Review (Prontidão para Banca)
- [x] **Model Card (30%):** Linguagem acessível + técnica, usos proibidos, métricas por subgrupo, sub-representações da base sintética, análise honesta de viés e canal de contestação (`docs/model_card.md`).
- [x] **Fairness (30%):** Paridade Demográfica ($\text{DPD}$, $\text{DIR}$) e Igualdade de Oportunidade ($\text{EOD}$) por `faixa_renda` e `regiao`, mais experimento antes/depois da mitigação (`docs/relatorio_impacto_algoritmico.md`).
- [x] **LGPD e Explicação (25%):** Base legal, minimização/anonimização (`src/coleta/coleta_api.py`), retenção e exemplo real explicado para Art. 20 (`SEFIN-PMW-100009`).
- [x] **IPTU Social (15%):** Exclusão formal de idosos, aposentados, pensionistas e PcD de baixa renda comprovada via `python -m unittest discover -s tests -v` (41/41 aprovados).
- [ ] **Git & PRs:** Commits individuais em `feat/sprint5-governanca-etica` e merge via PR para `main`.

### 2.3. Retrospectiva da Sprint 5
- **Pontos Positivos:** A auditoria transparente revelou vieses reais (como o peso de `faixa_renda` e a brecha na ordenação padrão do MVP) e permitiu corrigir/documentar tudo com evidências verificáveis.
- **Pontos de Melhoria:** Antecipar a integração contínua e a abertura de PRs ao longo da semana da sprint para evitar acúmulo de fechamento pós-prazo e concentração de commits em poucos dias.

---

## 3. Roteiro de Commits e Pull Request para Rastreabilidade Individual

Executar na pasta raiz do repositório:

```bash
# 1. Criar branch da Sprint 5 a partir da main
git checkout -b feat/sprint5-governanca-etica

# 2. Commit — Hyago Queiroz (E3: IPTU Social + Testes)
git add src/scoring/recuperabilidade.py src/pipeline/carregamento_inferencia.py tests/test_iptu_social.py
git commit -m "feat(sprint5): implementa exclusao formal dos 4 grupos do IPTU Social e testes automatizados"

# 3. Commit — Sofia Barros (E2: Auditoria de Fairness & Explicabilidade)
git add src/auditoria/__init__.py src/auditoria/auditoria_etica.py
git commit -m "feat(sprint5): adiciona auditoria de fairness por subgrupo, mitigacao e explicabilidade"

# 4. Commit — Maiara Xerente (E2: Relatório de Impacto Algorítmico / RIA)
git add docs/relatorio_impacto_algoritmico.md
git commit -m "docs(sprint5): redige Relatorio de Impacto Algoritmico (RIA) com LGPD, fairness e Art. 20"

# 5. Commit — Ludmylla Teixeira (E1/E3: Model Card + Flag Social no ETL)
git add docs/model_card.md src/etl/etl_sefin.py
git commit -m "docs(sprint5): cria Model Card (Mitchell et al.) e corrige flag IPTU Social no ETL"

# 6. Commit — Vitória Alves (E4/SM: MVP, Portfólio no README e Diário de Bordo)
git add app.py README.md docs/diario_de_bordo_sprint5.md
git commit -m "docs(sprint5): atualiza MVP, consolida portfolio no README e registra diario de bordo"

# 7. Enviar branch e abrir Pull Request no GitHub
git push -u origin feat/sprint5-governanca-etica
```
