# Relatório de Impacto Algorítmico (RIA) — SITRIB / SEFIN Palmas-TO

**Entregável E2 — Sprint 5: Governança e Ética**  
**Projeto:** Sistema de Inteligência Tributária — Priorização da Cobrança da Dívida Ativa de Palmas-TO  
**Instituição:** Universidade Federal do Tocantins (UFT) — Bacharelado Interdisciplinar em Inteligência Artificial (BIINAR)  
**Órgão destinatário:** Secretaria Municipal de Finanças de Palmas-TO (SEFIN Palmas)  
**Base legal principal:** Lei Geral de Proteção de Dados Pessoais — LGPD (Lei nº 13.709/2018)  
**Natureza do ambiente avaliado:** Protótipo acadêmico avaliado sobre base sintética anonimizada (`data/divida_ativa_palmas.csv`) e bases públicas de transparência/IBGE (`data/pronto/base_pronta.csv`, `data/bruto/ibge_setores_palmas.csv`). **Não validado em produção.**

> **Aviso de transparência institucional:** Nos pontos em que a definição jurídica, administrativa ou contratual depende de ato formal da Prefeitura Municipal de Palmas / SEFIN não constante no repositório, o item é explicitamente registrado como `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`, sem suposições ou invenção de prazos ou normas.

---

## Seção 1 — Mapeamento de Dados Pessoais e Conformidade LGPD

### 1.1. Inventário de Dados Tratados no Sistema

O sistema opera com três camadas de dados distintas no repositório, que devem ser claramente diferenciadas:

1. **Camada de Simulação/Modelagem Preditiva (`data/divida_ativa_palmas.csv`):**
   * Dados **estritamente sintéticos** (2.500 registros) contendo identificadores fictícios (`SEFIN-PMW-100001`...), nomes abreviados fictícios, CPF/CNPJ sintéticos previamente mascarados (`***.XXX.***-**` / `**.XXX.***/0001-**`), tipo de tributo, exercício, valores, faixa de renda setorial, região/setor e coordenadas geográficas aproximadas com ruído estocástico (`latitude`, `longitude`).
2. **Camada de Coleta REST e ETL (`src/coleta/coleta_api.py`, `src/etl/etl_sefin.py`, `data/pronto/base_pronta.csv`):**
   * Na coleta via API (`coleta_api.py`), são previstos dados cadastrais de contribuintes (`cpf`, `cnpj`, `cpf_contribuinte`, `nome`, `inscricao_imobiliaria`, `logradouro`, `setor`, `isencao_social`) e dados financeiros/tributários. Campos de contato direto (`telefone`, `celular`, `whatsapp`, `email_pessoal`, `email_devedor`, `email`) são **expurgados em memória antes da gravação em disco** (`anonimizar_registro_lgpd`), e CPFs/CNPJs são mascarados (`anonimizar_cpf`, `anonimizar_cnpj`).
   * **Achado de auditoria de segurança (Sprint 5):** Na base consolidada `data/pronto/base_pronta.csv` (originada de dados do Portal da Transparência na Sprint 3, especificamente `despesas.csv`), identificaram-se 1.079 registros com `cpf_cnpj` sem mascaramento prévio (incluindo ~120 registros com 9 a 11 dígitos numéricos compatíveis com CPF), embora a coluna `nome` estivesse integralmente nula (`0` preenchimentos). Na Sprint 5, o mascaramento preventivo foi implementado em `src/etl/etl_sefin.py` (`_mascarar_cpf_cnpj_lgpd`) e aplicado às versões correntes de `data/limpo/base_limpa.csv` e `data/pronto/base_pronta.csv` (observando-se que o histórico Git da Sprint 3 permanece inalterado sem reescrita).
3. **Camada Relacional 3FN (`src/banco/schema_3fn.sql`):**
   * Prevista em DDL PostgreSQL com tabelas `contribuinte` (`cpf_cnpj`, `nome`, `isencao_iptu_social`), `imovel` (`inscricao_imobiliaria`, `logradouro`, `bairro`, `setor`, `area_edificada_m2`) e `divida_ativa` (`tipo_tributo`, `exercicio`, `valor_consolidado`, `score_recuperabilidade`, `status_cobranca`).

### 1.2. Classificação: Dados Pessoais e Dados Pessoais Sensíveis

| Categoria de Dado | Exemplos no Escopo do Sistema | Classificação LGPD | Observação |
|---|---|---|---|
| **Dados cadastrais de identificação** | Nome completo, CPF, CNPJ (quando Pessoa Física / MEI), inscrição imobiliária e endereço (`logradouro`, coordenadas precisas) | **Dado Pessoal** (Art. 5º, I, LGPD) | Em produção, exige minimização e mascaramento em camadas analíticas e painéis. |
| **Dados de contato direto** | Telefone, celular, WhatsApp, e-mail pessoal | **Dado Pessoal** (Art. 5º, I, LGPD) | Expurgado na coleta (`coleta_api.py`); não utilizado pelo modelo preditivo. |
| **Dados financeiros e fiscais** | Valor principal, juros/multas, CDA, histórico de parcelamentos, posse de bens penhoráveis, faixa de renda | **Dado Pessoal** (financeiro/patrimonial) | `faixa_renda` no protótipo tem origem setorial/sintética, mas em uso real requer alto rigor de finalidade e segurança. |
| **Indicadores de proteção do IPTU Social** | Condição de **pessoa com deficiência de baixa renda** (`pcd_baixa_renda`), além de **idoso**, **aposentado** e **pensionista** | **Dado Pessoal Sensível** (Art. 5º, II, LGPD — dado referente à saúde/deficiência) e dado de alta vulnerabilidade socioeconômica | A informação de deficiência possui proteção reforçada (Art. 11 da LGPD). Recomenda-se que o modelo preditivo receba **apenas booleano binário minimizado** de elegibilidade/bloqueio (`isencao_iptu_social`), sem trafegar laudos médicos ou tipo de deficiência na camada analítica. |

### 1.3. Quadro de Conformidade LGPD (Finalidade, Agentes, Base Legal e Ciclo de Vida)

| Item LGPD | Situação Documentada / Especificação Técnica | Estado de Confirmação |
|---|---|---|
| **Finalidade do tratamento** | Apoio à gestão tributária municipal para priorização administrativa da recuperação de créditos em Dívida Ativa (escolha de canal amigável, oferta de parcelamento/REFIS e triagem), com exclusão obrigatória de beneficiários do IPTU Social. | Definido no escopo do projeto (requer formalização em ato normativo municipal para produção). |
| **Controlador** | Município de Palmas-TO / Secretaria Municipal de Finanças (SEFIN Palmas) em cenário de adoção institucional; no ambiente atual, protótipo acadêmico UFT/BIINAR sem dados reais de contribuintes. | `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL` (para operação em produção). |
| **Operador(es) e Encarregado (DPO)** | Equipe acadêmica (protótipo). Operador de TI municipal e Encarregado pelo Tratamento de Dados Pessoais (Art. 41 LGPD) não constam nos documentos do repositório. | `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`. |
| **Base legal (Art. 7º e Art. 11 LGPD)** | Potencialmente enquadrável em execução de políticas públicas e competência legal tributária / cumprimento de obrigação legal ou regulatória (Art. 7º, II e III; e Art. 11, II, 'a' e 'b', da LGPD, combinados com o Código Tributário Nacional e legislação tributária municipal de Palmas-TO) — sujeita a parecer da Procuradoria-Geral do Município (PGM Palmas). | `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL` (requer validação jurídica oficial da PGM/SEFIN). |
| **Local de armazenamento** | Ambiente de desenvolvimento/protótipo local e repositório Git (apenas base sintética `data/divida_ativa_palmas.csv` e dados agregados/mascarados); DDL PostgreSQL previsto em `src/banco/schema_3fn.sql`; dados brutos de coleta em `data/bruto/` ignorados via `.gitignore`. | Confirmado no repositório (produção em infraestrutura municipal a definir). |
| **Controle de acesso** | Variáveis e tokens segregados em `.env` (bloqueado no `.gitignore`); Bearer Token documentado em `docs/integracao_api.md`; no MVP Streamlit (`app.py`), há **protótipo simulado em sessão** para **RF01** (login RBAC/MFA com 3 perfis e bloqueio após 3 falhas) e **RF10** (logs em memória `audit_logs`), além de Política de Cookies LGPD (`sitrib_lgpd_consent`) e Termos de Uso (`v1.0`) — autenticação institucional real (Gov.br/AD) e persistência imutável em banco seguem pendentes para produção. | Parcialmente implementado (protótipo simulado em sessão; RBAC/MFA institucional e logs persistentes pendentes para produção). |
| **Prazo de retenção e descarte** | Não há definição institucional documentada no repositório para temporalidade de guarda e descarte de logs, scores e cadastros tributários (devendo observar prazos prescricionais tributários — Art. 174 do CTN — e tabela de temporalidade documental do município). | `PENDENTE DE CONFIRMAÇÃO INSTITUCIONAL`. |
| **Anonimização / Pseudonimização** | Implementada em `src/coleta/coleta_api.py` (mascaramento CPF `***.***.XXX-**` e CNPJ `XX.XXX.XXX/****-**` + expurgo de telefones e e-mails) e estendida na Sprint 5 a `src/etl/etl_sefin.py` (`_mascarar_cpf_cnpj_lgpd`). | Implementado no código de coleta e ETL. |
| **Riscos à segurança da informação** | (1) Autenticação/RBAC (`RF01`) e trilha de auditoria (`RF10`) no MVP Streamlit (`app.py`) operam apenas em sessão mockada/simulada, sem controle institucional real nem persistência imutável em banco; (2) Necessidade de canal TLS 1.3 e rotação de tokens em produção; (3) Risco de reidentificação por cruzamento de coordenadas precisas (`latitude`/`longitude`) com endereço; (4) Presença histórica de `cpf_cnpj` não mascarados em commits anteriores da Sprint 3 (`base_pronta.csv`), já mitigada nos arquivos atuais sem reescrever histórico. | Identificados e documentados para mitigação pré-produção. |

---

## Seção 2 — Avaliação de Justiça Algorítmica (*Fairness*)

### 2.1. Parâmetros e Rastreabilidade Técnica

* **Script reprodutível:** `src/auditoria/fairness_explicabilidade.py` (`python -m src.auditoria.fairness_explicabilidade`)
* **Evidência gerada:** `docs/auditoria_fairness_resultados.json`
* **Modelo avaliado:** `models/random_forest_debt_model.joblib` (Random Forest, modelo campeão adotado como padrão do pipeline)
* **Variável de resultado real ($Y$):** `target_recuperavel = 1` se `score_recuperabilidade >= 50.0` (classe positiva = crédito considerado recuperável em até 12 meses); `0` caso contrário.
* **Predições efetivas ($\hat{Y}$):** saída binária `model.predict(X)` sobre o conjunto de teste temporal fora da amostra (`ano_inscricao >= 2024`, $n = 359$, sendo $335$ positivos reais [93,31%] e $24$ negativos reais [6,69%]).
* **Análise complementar de sensibilidade:** executada adicionalmente sobre `ano_inscricao >= 2023` (2023–2024, $n = 869$, com $749$ positivos e $120$ negativos) para verificar estabilidade quando há maior volume de casos negativos.
* **Métricas obrigatórias aplicadas:**
  * **A. Paridade Demográfica (Taxa de Seleção Positiva):** $P(\hat{Y} = 1 \mid G = g) = \frac{n_{\hat{Y}=1, g}}{n_g}$
  * **B. Igualdade de Oportunidade (*True Positive Rate* — TPR):** $P(\hat{Y} = 1 \mid Y = 1, G = g) = \frac{VP_g}{n_{Y=1, g}}$
* **Tratamento de grupos sem dados suficientes:** Métricas sem denominador válido (ex.: `n_negativos_reais == 0` para FPR e ROC-AUC, ou `n_positivos_reais == 0` para TPR) são marcadas explicitamente como **Não Avaliáveis** (`null` no JSON), nunca convertidas em zero. Grupos com $n < 30$ ou menos de 5 casos negativos recebem sinalização de amostra reduzida.
* **Ausência de limiar universal arbitrário:** Não adotamos um limiar único artificial de "aprovação" (como regra fixa de 80%), pois a interpretação da disparidade depende do contexto jurídico, da distribuição da amostra e do impacto operacional sobre cada subgrupo.

### 2.2. Resultados por Faixa de Renda (`faixa_renda`) — Teste Temporal 2024 ($n = 359$)

| Faixa de Renda | $n$ | Positivos Reais ($Y=1$) | Negativos Reais ($Y=0$) | Preditos Positivos ($\hat{Y}=1$) | Paridade Demográfica | Igualdade de Oportunidade (TPR) | FPR | Acurácia | ROC-AUC | Observação Amostral |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Até 2 SM** | 81 | 62 | 19 | 50 | **0,6173** (61,73%) | **0,7581** (75,81%) | 0,1579 | 0,7778 | 0,8557 | Avaliável |
| **2 a 5 SM** | 146 | 144 | 2 | 128 | 0,8767 (87,67%) | 0,8889 (88,89%) | 0,0000 | 0,8904 | 0,9688 | Poucos negativos ($n_{\text{neg}}=2$) |
| **5 a 10 SM** | 96 | 93 | 3 | 76 | 0,7917 (79,17%) | 0,8172 (81,72%) | 0,0000 | 0,8229 | 0,9104 | Poucos negativos ($n_{\text{neg}}=3$) |
| **Acima de 10 SM** | 36 | 36 | 0 | 35 | **0,9722** (97,22%) | **0,9722** (97,22%) | *N/A* | 0,9722 | *N/A* | 0 negativos (FPR e AUC não avaliáveis) |

* **Diferença máxima na Paridade Demográfica:** $0,9722 - 0,6173 = \mathbf{0,3549}$ (**35,49 p.p.**; razão $\min/\max = 0,6350$).
* **Diferença máxima na Igualdade de Oportunidade (TPR):** $0,9722 - 0,7581 = \mathbf{0,2141}$ (**21,41 p.p.**; razão $\min/\max = 0,7798$).
* **Sensibilidade 2023–2024 ($n = 869$):** `Acima de 10 SM` ($n=83$) vs. `Até 2 SM` ($n=211$) mantém disparidade de **36,81 p.p.** em Paridade Demográfica ($0,9036$ vs. $0,5355$) e **26,66 p.p.** em Igualdade de Oportunidade ($0,9487$ vs. $0,6821$).

### 2.3. Resultados por Região Administrativa (`regiao`) — Teste Temporal 2024 ($n = 359$)

| Região Administrativa | $n$ | Positivos Reais | Negativos Reais | Preditos Positivos | Paridade Demográfica | Igualdade de Oportunidade (TPR) | FPR | Acurácia | ROC-AUC | Observação Amostral |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Plano Diretor Sul** | 112 | 107 | 5 | 96 | 0,8571 | 0,8785 | 0,4000 | 0,8661 | 0,9402 | Avaliável |
| **Plano Diretor Norte** | 81 | 74 | 7 | 60 | 0,7407 | 0,8108 | 0,0000 | 0,8272 | 0,9208 | Avaliável |
| **Jardins Aureny** | 60 | 55 | 5 | 48 | 0,8000 | 0,8727 | 0,0000 | 0,8833 | 0,9527 | Avaliável |
| **Região Sul (Taquaralto)** | 57 | 55 | 2 | 49 | **0,8596** | **0,8909** | 0,0000 | 0,8947 | 0,9636 | Poucos negativos ($n_{\text{neg}}=2$) |
| **Distrito de Taquaruçu** | 29 | 25 | 4 | 22 | 0,7586 | 0,8400 | 0,2500 | 0,8276 | 0,8200 | Amostra reduzida ($n=29 < 30$) e $n_{\text{neg}}=4$ |
| **Setor Taquari** | 20 | 19 | 1 | 14 | **0,7000** | **0,7368** | 0,0000 | 0,7500 | 0,8947 | Amostra reduzida ($n=20 < 30$) e $n_{\text{neg}}=1$ |

* **Diferença máxima em Paridade Demográfica por região (2024):** $0,8596 - 0,7000 = \mathbf{0,1596}$ (**15,96 p.p.**; razão $\min/\max = 0,8143$).
* **Diferença máxima em Igualdade de Oportunidade por região (2024):** $0,8909 - 0,7368 = \mathbf{0,1541}$ (**15,41 p.p.**; razão $\min/\max = 0,8270$).
* **Sensibilidade 2023–2024 ($n = 869$):** `Setor Taquari` ($n=59$, $n_{\text{pos}}=46$) apresenta Paridade Demográfica de **0,5593** e TPR de **0,6522**, contra **0,7941** e **0,8793** no `Distrito de Taquaruçu` (diferença de **23,48 p.p.** em DP e **22,71 p.p.** em TPR).

### 2.4. Resultados Desagregados por Setor Urbano / Bairro (`bairro_setor`) — Teste 2024 ($n = 359$)

Todos os 14 setores individuais apresentam tamanho amostral reduzido no recorte 2024 ($n$ entre 19 e 33), exigindo cautela estatística:

| Setor Urbano / Bairro | $n$ | Positivos Reais | Negativos Reais | Paridade Demográfica | Igualdade de Oportunidade (TPR) | ROC-AUC | Ressalva |
|---|---:|---:|---:|---:|---:|---:|---|
| Belo Horizonte / Taquaralto | 27 | 25 | 2 | 0,8148 | 0,8800 | 0,9400 | $n<30$; $n_{\text{neg}}=2$ |
| Jardim Aureny I | 21 | 20 | 1 | 0,8571 | 0,9000 | 1,0000 | $n<30$; $n_{\text{neg}}=1$ |
| Jardim Aureny III | 19 | 16 | 3 | 0,7895 | 0,9375 | 0,9792 | $n<30$; $n_{\text{neg}}=3$ |
| Jardim Aureny IV | 20 | 19 | 1 | 0,7500 | 0,7895 | 0,7895 | $n<30$; $n_{\text{neg}}=1$ |
| Jardim Taquari | 20 | 19 | 1 | 0,7000 | 0,7368 | 0,8947 | $n<30$; $n_{\text{neg}}=1$ |
| Plano Diretor Norte (104 Norte) | 21 | 20 | 1 | 0,9048 | 0,9500 | 0,9500 | $n<30$; $n_{\text{neg}}=1$ |
| Plano Diretor Norte (303 Norte) | 27 | 24 | 3 | 0,6667 | 0,7500 | 0,8472 | $n<30$; $n_{\text{neg}}=3$ |
| Plano Diretor Norte (603 Norte) | 33 | 30 | 3 | 0,6970 | 0,7667 | 0,9333 | $n_{\text{neg}}=3$ |
| Plano Diretor Sul (104 Sul) | 24 | 24 | 0 | 0,9167 | 0,9167 | *Não avaliável* | $n<30$; 0 negativos |
| Plano Diretor Sul (1104 Sul) | 31 | 31 | 0 | 0,9032 | 0,9032 | *Não avaliável* | 0 negativos |
| Plano Diretor Sul (208 Sul) | 28 | 28 | 0 | **0,9643** | **0,9643** | *Não avaliável* | $n<30$; 0 negativos |
| Plano Diretor Sul (704 Sul) | 29 | 24 | 5 | **0,6552** | **0,7083** | 0,8583 | $n<30$ |
| Taquaralto Centro | 30 | 30 | 0 | 0,9000 | 0,9000 | *Não avaliável* | 0 negativos |
| Taquaruçu | 29 | 25 | 4 | 0,7586 | 0,8400 | 0,8200 | $n<30$; $n_{\text{neg}}=4$ |

### 2.5. Diagnóstico Honesto dos Vieses e Recomendações de Mitigação

1. **Disparidade acentuada por renda (`Até 2 SM` vs. `Acima de 10 SM`):** O modelo exibe **35,49 p.p. de diferença na Paridade Demográfica** e **21,41 p.p. na Igualdade de Oportunidade**. Esse viés decorre diretamente da regra de geração sintética (`generate_synthetic_data.py`), que soma +8 pontos para `Acima de 10 SM` e subtrai -8 pontos para `Até 2 SM`, fazendo o modelo aprender que contribuintes de baixa renda têm menor probabilidade de recuperação.
2. **Impacto operacional perverso potencial:** No fluxo de scoring (`recuperabilidade.py`), um falso negativo (classificar um contribuinte de baixa renda que pagaria em até 12 meses como "não recuperável") desloca o score para baixo. Sem proteção social, isso aumentaria a chance de o cidadão de baixa renda ser rotulado como "Baixa Recuperabilidade", deixando de receber oferta digital amigável/REFIS facilitado e ficando exposto a medidas mais gravosas (protesto ou triagem para execução).
3. **Efeito de amostra e desbalanceamento temporal:** No teste de 2024, 93,31% dos casos são positivos, gerando grupos sem casos negativos (`Acima de 10 SM`, `104 Sul`, `1104 Sul`, `208 Sul`, `Taquaralto Centro`) e setores periféricos com menos de 30 observações (`Setor Taquari`, `Jardim Aureny III/IV`).
4. **Medidas de mitigação recomendadas:**
   * **Manutenção obrigatória da trava do IPTU Social (implementada na Sprint 5 — E3)** para blindar grupos vulneráveis de ações coercitivas.
   * **Remoção ou neutralização de `faixa_renda` como atributo preditivo direto** em retreinamento futuro com dados reais, avaliando também o peso de `regiao` e `possui_bens` como potenciais *proxies* socioeconômicos.
   * **Calibração pós-processamento ou ajuste de limiar por grupo / restrições de igualdade de oportunidade** (*Equalized Odds* / *Threshold Tuning*) apenas após coleta de dados reais representativos da SEFIN Palmas.
   * **Ampliação amostral equilibrada por setor** na validação futura, garantindo representatividade mínima em regiões periféricas (Taquari, Taquaruçu, Aurenys).

---

## Seção 3 — Direito à Explicação (Art. 20 da LGPD)

### 3.1. Técnica Escolhida e Justificativa

* **Técnica combinada aplicada (sem dependências externas adicionais):**
  1. **Explicabilidade Global:** Importância por Impureza (Gini/MDI) e *Permutation Importance* sobre ROC-AUC no conjunto de teste temporal (`sklearn.inspection.permutation_importance`).
  2. **Explicabilidade Local Exata do Modelo (`explicar_predicao_local_rf` em `src/auditoria/fairness_explicabilidade.py`):** Decomposição exata nos caminhos das 150 árvores do `RandomForestClassifier` (método *Tree Path / Saabas*), que soma as variações de probabilidade condicional de cada nó pai $\to$ filho ao longo do caminho percorrido pela instância e agrega as variáveis *One-Hot* de volta aos **13 atributos de negócio originais**. Possui reconstrução aditiva exata ($\text{taxa\_base\_treino} + \sum \Delta_j = P(\text{recuperável})$, com erro verificado de `0,0`).
  3. **Decomposição do Score Final (`ScoringRecuperabilidade`):** Exposição transparente dos 5 subcomponentes do score final ($0$ a $100$): modelo de IA (50%), antiguidade, valor da dívida, garantias/contato e renda setorial.
* **Justificativa da escolha:** O modelo campeão é baseado em árvores (`RandomForestClassifier`), o que permite decomposição estrutural determinística e exata diretamente nos caminhos das árvores, sem depender de aproximações estocásticas (como LIME) ou instalação de bibliotecas pesadas não previstas em `requirements.txt`.

### 3.2. Exemplos Reais Gerados a Partir do Modelo Serializado (Registros Sintéticos do Teste 2024)

#### Exemplo 1 — Caso com Alta Propensão Predita (`SEFIN-PMW-100801`, Sintético)

* **Perfil anonimizado:** Tributo `IPTU` | Região `Jardins Aureny` | Faixa `2 a 5 SM` | Rótulo observado `target_real = 1`
* **Saída do modelo:** $P(\text{recuperável}) = \mathbf{99,64\%}$ (classe predita = `1`), partindo da taxa base média do treinamento (`53,53%`). Erro de reconstrução aditiva: `0,0`.
* **Principais contribuições locais:**
  * `possui_bens = Sim`: **+15,41 p.p.**
  * `juros_multas = 392,68`: **+6,44 p.p.**
  * `valor_principal = 1487,42`: **+5,23 p.p.**
  * `valor_total_divida = 1880,10`: **+5,18 p.p.**
  * `contato_atualizado = Sim`: **+4,39 p.p.**
  * `tempo_inscricao_meses = 33`: **+3,65 p.p.**
  * `regiao = Jardins Aureny`: **-0,58 p.p.**
* **Explicação em linguagem acessível:** *"A probabilidade estimada de recuperação em até 12 meses é de 99,6% (partindo de uma taxa base média de 53,5% na amostra de treinamento). Fatores que aumentaram a estimativa: existência de bens cadastrados (+15,4 p.p.), encargos/juros baixos (+6,4 p.p.) e valor principal moderado (+5,2 p.p.). O único fator com leve redução foi o histórico da região (-0,6 p.p.)."*

#### Exemplo 2 — Caso Limítrofe / Falso Negativo Real (`SEFIN-PMW-101456`, Sintético)

* **Perfil anonimizado:** Tributo `ITBI` | Região `Plano Diretor Norte` | Pessoa Jurídica (`PJ`) | Faixa `2 a 5 SM` | Rótulo observado `target_real = 1`
* **Saída do modelo:** $P(\text{recuperável}) = \mathbf{17,85\%}$ (classe predita = `0` — **divergente do rótulo real 1**), partindo da taxa base `53,53%`. Erro de reconstrução aditiva: `0,0`.
* **Principais contribuições locais:**
  * Fatores favoráveis: `tempo_inscricao_meses = 34` (**+10,38 p.p.**), `contato_atualizado = Sim` (**+7,71 p.p.**), `execucao_ajuizada = Não` (**+6,68 p.p.**), `faixa_renda = 2 a 5 SM` (**+3,58 p.p.**).
  * Fatores desfavoráveis: `juros_multas = 34.134,76` (**-18,30 p.p.**), `valor_total_divida = 159.630,21` (**-15,89 p.p.**), `valor_principal = 125.495,45` (**-12,88 p.p.**), `possui_bens = Não` (**-9,44 p.p.**), `historico_parcelamentos = 0` (**-5,19 p.p.**).
* **Explicação em linguagem acessível e relevância jurídica:** *"Embora o débito seja relativamente recente (34 meses), sem execução judicial e com contato atualizado, o modelo reduziu fortemente a estimativa para 17,8% em razão do valor elevado da dívida (R$ 159,6 mil), ausência de bens cadastrados e ausência de parcelamentos anteriores. Por tratar-se de uma estimativa probabilística sujeita a erro (neste caso, um falso negativo frente ao alvo histórico), a classificação não pode motivar medida punitiva automática e deve passar por revisão humana."*

### 3.3. Limitações da Explicação e Conformidade com o Art. 20 da LGPD

1. **Um gráfico ou tabela de importância não comprova, isoladamente, o cumprimento integral do Art. 20 da LGPD.** O Art. 20 garante ao titular o direito de solicitar a **revisão de decisões tomadas unicamente com base em tratamento automatizado** que afetem seus interesses, bem como o fornecimento de informações claras e adequadas sobre os critérios e procedimentos utilizados (observados segredos comercial e industrial).
2. **Limitações técnicas da explicação local:** A decomposição por caminhos de árvore depende da ordem das partições nas árvores do Random Forest e reflete correlações aprendidas nos dados (não causalidade jurídica). Além disso, variáveis financeiras correlacionadas (`valor_principal`, `juros_multas`, `valor_total_divida`) dividem entre si o crédito/penalização.
3. **Procedimento recomendado para questionamento e revisão:**
   * Nenhuma cobrança coercitiva deve ocorrer unicamente com base no score.
   * Em caso de contestação pelo cidadão ou procurador, o auditor da SEFIN deve: (a) suspender ações automatizadas no registro; (b) emitir o detalhamento dos 13 atributos e respectivas contribuições; (c) verificar documentos comprobatórios (isenção de IPTU Social, quitação, parcelamento ou erro cadastral); e (d) registrar a decisão humana motivada em trilha de auditoria.

---

## Seção 4 — Impactos Sociais e Recomendações de Governança

### 4.1. Grupos Potencialmente Afetados

* **Contribuintes de baixa renda (`Até 2 SM`) e moradores de áreas periféricas** (ex.: `Setor Taquari`, `Jardins Aureny`, `Taquaralto`).
* **Grupos legalmente protegidos pelo IPTU Social:** **idosos, aposentados, pensionistas e pessoas com deficiência de baixa renda** (cuja inclusão indevida em cobrança preditiva causaria constrangimento e risco social direto).
* **Microempreendedores e Pessoas Jurídicas de menor porte**, que apresentaram maior taxa de erro do modelo (acurácia de 71,59% para PJ contra 90,04% para PF).
* **Contribuintes com cadastro desatualizado ou elegibilidade social incompleta/pendente.**

### 4.2. Riscos Identificados

1. **Discriminação indireta (socioeconômica e territorial):** Mesmo sem usar raça ou gênero, variáveis como `faixa_renda`, `regiao` e `possui_bens` atuam como fortes marcadores de vulnerabilidade econômica e territorial, podendo concentrar recomendações mais gravosas sobre populações periféricas se não houver salvaguardas.
2. **Riscos decorrentes de baixa representatividade amostral:** Regiões como `Setor Taquari` ($n=20$ no teste 2024) e `Taquaruçu` ($n=29$) possuem amostras pequenas e pouquíssimos casos negativos, gerando estimativas instáveis e risco de subcalibragem.
3. **Uso inadequado ou punitivo do score:** O uso do score como "índice de mau pagador" ou presunção de má-fé violaria a presunção de inocência e o devido processo legal tributário. **Deixa-se explícito que o score constitui exclusivamente instrumento estatístico de apoio à análise e triagem administrativa — jamais comprovação de fraude, sonegação ou intenção de inadimplir.**
4. **Danos potenciais aos cidadãos:** Notificações indevidas a idosos/aposentados/pensionistas/PCD de baixa renda, estigmatização de bairros periféricos, perda de acesso a canais amigáveis de regularização (REFIS) por falsos negativos e bloqueio patrimonial indevido caso não haja revisão humana.

### 4.3. Medidas Preventivas, Supervisão Humana e Auditoria Contínua

| Frente de Governança | Medida Adotada / Recomendada | Situação Atual |
|---|---|---|
| **Exclusão Formal do IPTU Social (E3)** | Bloqueio na camada de domínio (`src/scoring/protecao_social.py`), motor de scoring, `FilaCobrancaHeap`, `PipelineInferencia`, exportação CSV e painel Streamlit, com comportamento *fail-closed* para registros indeterminados. | **Implementado e testado (10 cenários automatizados)** — critérios legais municipais específicos permanecem pendentes de parametrização institucional. |
| **Supervisão Humana (*Human-in-the-Loop*)** | Proibição de disparo automático de protesto/execução fiscal diretamente pelo modelo; exigência de validação por auditor fiscal antes de atos constritivos. | Recomendação formal de operação; `app.py` conta com protótipo simulado em sessão (`RF01`/`RF10`, Cookies LGPD e Termos de Uso `v1.0`), permanecendo pendentes RBAC institucional real e logs imutáveis em produção. |
| **Revisão de Atributos Sensíveis** | Avaliar retirada de `faixa_renda` e proxies regionais diretos antes do treinamento com dados reais, priorizando histórico objetivo de adimplência/parcelamento. | Recomendação técnica registrada para próxima etapa pré-produção. |
| **Monitoramento e Periodicidade de Auditoria** | **Auditoria trimestral** de métricas de fairness (Paridade Demográfica e Igualdade de Oportunidade), taxa de falsos negativos por região/renda e integridade da lista de exclusão do IPTU Social; **auditoria extraordinária imediata** sempre que houver retreinamento do modelo, mudança na legislação do IPTU Social ou alteração relevante no perfil da dívida ativa. | Periodicidade recomendada formalizada para governança da SEFIN Palmas. |
