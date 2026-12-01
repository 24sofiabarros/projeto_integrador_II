SITRIB — Sistema de Inteligência Tributária
Projeto Integrador II | Bacharelado Interdisciplinar em Inteligência Artificial (BIINAR) — Universidade Federal do Tocantins (UFT)

Sistema-protótipo de inteligência tributária para apoiar a análise e a priorização administrativa da dívida ativa do Município de Palmas–TO.



Importante: o SITRIB é um protótipo acadêmico. Os modelos e demonstrações descritos neste repositório utilizam dados sintéticos ou dados de referência tratados para desenvolvimento. O sistema não está validado para operação real pela SEFIN Palmas e não substitui análise, decisão ou revisão por servidores públicos.

1. Visão geral
O SITRIB foi concebido para apoiar a Secretaria Municipal de Finanças de Palmas na organização e análise de informações relacionadas à dívida ativa municipal, abrangendo IPTU, ISSQN/ISS, ITBI, taxas e multas.

A proposta combina engenharia de dados, banco de dados relacional, estruturas de dados, aprendizado de máquina, visualização e mecanismos de governança. O objetivo é transformar dados tratados em informações que auxiliem os profissionais responsáveis a compreender os débitos e organizar prioridades de análise.

O sistema não realiza cobrança ou execução fiscal de forma autônoma. Seus resultados são estimativas e subsídios para análise humana.
Objetivos específicos
- Organizar dados tributários e cadastrais em um fluxo reproduzível.
- Tratar inconsistências, valores ausentes e duplicidades.
- Enriquecer a base com indicadores socioeconômicos territoriais do IBGE.
- Estruturar dados relacionais e implementar algoritmos de consulta e priorização.
- Treinar e avaliar modelos preditivos com separação temporal dos dados.
- Estimar a recuperabilidade dos débitos em faixas operacionais.
- Disponibilizar um painel para exploração dos resultados.
- Documentar limitações, riscos, explicabilidade, equidade e proteção social.
2. Contexto e problema
A administração tributária municipal trabalha com informações de diferentes tributos, contribuintes, imóveis, períodos e situações de pagamento. A análise manual de grandes conjuntos de registros pode dificultar a identificação de padrões, a organização de prioridades e a avaliação de cenários.

O SITRIB propõe uma arquitetura de apoio à decisão que reúne essas informações em etapas: coleta, tratamento, armazenamento, análise, modelagem e apresentação. A solução foi desenvolvida academicamente com foco na dívida ativa de Palmas–TO.
3. Arquitetura e fluxo de dados
A arquitetura foi organizada em camadas:
1. Ingestão e coleta: obtenção de dados por cliente REST, com autenticação por Bearer Token, paginação, controle de frequência de requisições e tratamento de falhas.
2. ETL e enriquecimento: limpeza, padronização, anonimização/mascaramento de identificadores e criação de atributos analíticos; enriquecimento territorial com indicadores do IBGE.
3. Persistência e estruturas de dados: modelagem relacional em 3ª Forma Normal (3FN), além de estruturas em memória para relacionamentos, indexação e priorização.
4. Modelagem preditiva: pré-processamento e treinamento de modelos supervisionados, com divisão temporal para reduzir risco de vazamento de informação.
5. Scoring e proteção social: transformação das probabilidades e características dos débitos em faixas de recuperabilidade, com bloqueios de proteção social.
6. Orquestração e auditoria: carregamento dos modelos, inferência, fila de priorização, exportação controlada, avaliação de fairness e explicabilidade.
7. Apresentação: painel MVP em Streamlit e interface de linha de comando (CLI).
Fluxo simplificado
Fontes de dados / dados de desenvolvimento
                 |
                 v
       Coleta automatizada (API)
                 |
                 v
       Dados brutos (data/bruto)
                 |
                 v
       ETL: limpeza e padronização
                 |
                 +------> Enriquecimento IBGE
                 |
                 v
       Base tratada e enriquecida
                 |
          +------+------+
          |             |
          v             v
    Banco PostgreSQL   EDA / análises
          |
          v
  Treinamento e avaliação
          |
          v
 Modelos serializados (/models)
          |
          v
 Scoring + proteção social
          |
          v
 Pipeline de inferência e priorização
          |
          v
       Painel MVP
4. Tecnologias utilizadas
Área	Tecnologias
Linguagem	Python 3.12+ (ambiente de desenvolvimento também validado em Python 3.14)
Manipulação de dados	pandas, NumPy
Aprendizado de máquina	scikit-learn, XGBoost
Serialização de modelos	joblib / pickle
Coleta e integração	requests, python-dotenv
Banco de dados	PostgreSQL, SQL
Visualização e aplicação	Streamlit, Plotly, PyDeck, Folium/GeoPandas conforme os artefatos
Análise exploratória	Jupyter Notebook, Matplotlib e bibliotecas relacionadas
Testes	unittest
Controle de versão	Git e GitHub


5. Estrutura do repositório
A estrutura abaixo resume os diretórios e arquivos documentados no projeto. Alguns artefatos podem variar conforme a branch ou a consolidação mais recente.
projeto_integrador_II/
├── app.py
├── requirements.txt
├── .env.example
├── data/
│   ├── generate_synthetic_data.py
│   ├── divida_ativa_palmas.csv
│   ├── bruto/
│   │   └── ibge_setores_palmas.csv
│   ├── limpo/
│   │   └── base_limpa.csv
│   └── pronto/
│       └── base_pronta.csv
├── docs/
│   ├── MODEL_CARD.md
│   ├── RIA.md
│   ├── BACKLOG_PO_SPRINT5.md
│   ├── RELATORIO_EXECUCAO_SPRINT5.md
│   ├── auditoria_fairness_resultados.json
│   ├── arquitetura_dados.md
│   ├── integracao_api.md
│   ├── relatorio_eda_inadimplencia.md
│   └── ...
├── models/
│   ├── train_models.py
│   ├── model_metrics.json
│   └── *.joblib
├── notebooks/
│   └── eda_inadimplencia.ipynb
├── src/
│   ├── auditoria/
│   ├── banco/
│   ├── coleta/
│   ├── estruturas/
│   ├── etl/
│   ├── pipeline/
│   └── scoring/
└── tests/
Principais módulos
Caminho	Responsabilidade
src/coleta/coleta_api.py	Cliente REST, autenticação, paginação, controle de requisições e tratamento de respostas
src/etl/etl_sefin.py	Limpeza, padronização e preparação dos dados tributários
src/etl/enriquecimento_ibge.py	Enriquecimento com indicadores socioeconômicos do IBGE
src/banco/schema_3fn.sql	Definição do esquema relacional
src/estruturas/arquitetura_dados.py	Grafo, Heap Máximo e Tabela Hash
models/train_models.py	Treinamento e serialização dos modelos
src/scoring/recuperabilidade.py	Cálculo das faixas de recuperabilidade
src/scoring/protecao_social.py	Regras de bloqueio relacionadas à proteção social
src/pipeline/carregamento_inferencia.py	Carregamento dos modelos e execução da inferência
src/auditoria/fairness_explicabilidade.py	Métricas de equidade e explicabilidade
app.py	Painel interativo MVP
src/main.py	Ponto de entrada da CLI e inicialização alternativa do painel


6. Histórico de desenvolvimento por Sprint
Sprint 1 — Setup ágil e engenharia de requisitos
Objetivo: organizar a equipe, estabelecer o processo de desenvolvimento e definir o escopo funcional e não funcional do SITRIB.
Organização da equipe
Integrante	Papel principal
Hyago Queiroz	Product Owner (PO)
Vitória Alves	Scrum Master (SM)
Sofia Barros	Desenvolvimento / equipe técnica
Ludmylla Teixeira	Desenvolvimento / equipe técnica
Maiara Ktidi Xerente	Desenvolvimento / equipe técnica


O Product Owner ficou responsável por organizar e priorizar o backlog e apoiar a validação das regras de negócio. A Scrum Master ficou responsável por facilitar as cerimônias, acompanhar impedimentos e apoiar a rastreabilidade das entregas. A equipe técnica atuou na implementação e documentação.
Requisitos funcionais
ID	Requisito	Escopo previsto
RF01	Autenticação e RBAC	Autenticação institucional, perfis de acesso e MFA
RF02	Integração com APIs	Consumo de fontes governamentais para atualização cadastral
RF03	Cruzamento fiscal e cadastral	Comparação de informações para identificar divergências
RF04	Alertas	Geração e acompanhamento de indícios e inconsistências
RF05	Dashboard gerencial	Indicadores, filtros, projeções e mapas
RF06	Consulta unificada	Consulta cadastral e fiscal do contribuinte
RF07	Notificações fiscais	Geração de minutas e registro de notificações
RF08	Portal do cidadão	Autoconsulta, emissão de DAM e solicitações de revisão
RF09	Simulação de arrecadação	Simulação de cenários e políticas de regularização
RF10	Trilha de auditoria	Registro de operações e conformidade com a LGPD


Requisitos não funcionais
- RNF01 — Tecnologia: desenvolvimento em Python, com arquitetura prevista em MVC.
- RNF02 — Portabilidade: dependências organizadas em requirements.txt.
- RNF03 — Segurança e LGPD: proteção de dados pessoais e segregação de segredos em variáveis de ambiente.
- RNF04 — Ética e proteção social: exclusão dos grupos protegidos pelo IPTU Social das ações preditivas de cobrança.
- RNF05 — Auditabilidade e explicabilidade: possibilidade de analisar e justificar resultados e avaliar diferenças entre subgrupos.
Priorização MoSCoW
- Must Have: banco 3FN, ingestão segura, anonimização, modelos com divisão temporal, scoring, proteção social e documentação de governança.
- Should Have: painel Streamlit, mapa geoespacial, simulador REFIS, fila Max-Heap e explicabilidade local.
- Could Have: relatórios automatizados, auditoria contínua e painel de contestação.
- Won't Have: decisões automáticas de protesto ou execução fiscal sem revisão humana, uso de dados pessoais sensíveis sem proteção ou cobrança sobre beneficiários do IPTU Social.
Artefatos associados: requisitos funcionais e não funcionais, matriz MoSCoW, documentação inicial do repositório e diagrama de casos de uso UML.
Sprint 2 — Banco de dados 3FN, estruturas de dados e integração de APIs
Objetivo: construir a base técnica para persistência, consulta e organização dos registros tributários, além de documentar a integração segura com serviços externos.
E1 — Modelagem e banco de dados relacional
- Diagrama Entidade-Relacionamento documentado em docs/diagrama_er.png.
- Esquema SQL normalizado em src/banco/schema_3fn.sql.
- Entidades principais: contribuinte, imóvel e dívida ativa.
- Carga amostral em src/banco/seed_piloto.sql.
- Consultas de validação em src/banco/consultas_validacao.sql.
E2 — Estruturas de dados e algoritmos
Implementação em src/estruturas/arquitetura_dados.py:
- Grafo de Relações Tributárias (GrafoRelacoesTributarias): utiliza Busca em Largura (BFS), com complexidade O(V + E), para percorrer relações representadas no grafo.
- Heap Máximo de Cobrança (FilaCobrancaHeap): organiza registros por prioridade/score, com operações de inserção e remoção em O(log N).
- Tabela Hash (TabelaHashInscricoes): permite indexação e busca média em O(1), com tratamento de colisões por encadeamento.
A análise de complexidade foi documentada em docs/arquitetura_dados.md.
E3 — Integração de APIs e autenticação
- Documentação técnica em docs/integracao_api.md.
- Mapeamento conceitual de endpoints municipais relacionados à arrecadação de IPTU, ISS e dívida ativa.
- Uso de autenticação Bearer Token.
- Orientação para armazenar segredos em .env, sem incluí-los diretamente no código ou no repositório.
- Consideração de HTTPS/TLS e tratamento de respostas de autenticação e autorização, como HTTP 401 e 403.
Execução dos scripts da Sprint 2
# Testar as estruturas de dados
python src/estruturas/arquitetura_dados.py

# Criar as tabelas (com PostgreSQL instalado e banco sitrib criado)
psql -U postgres -d sitrib -f src/banco/schema_3fn.sql

# Carregar dados de teste
psql -U postgres -d sitrib -f src/banco/seed_piloto.sql

# Executar consultas de validação
psql -U postgres -d sitrib -f src/banco/consultas_validacao.sql
Rastreabilidade
Requisito	Entrega relacionada
RF02	Integração de APIs e autenticação Bearer Token
RF03 / RF04	Grafo de relações tributárias
RF05 / RF06	Indexação e consulta com Tabela Hash
RF07	Fila de priorização com Heap e filtro de proteção social
Persistência	Esquema relacional 3FN e consultas SQL


Sprint 3 — Coleta automatizada, pipeline ETL e análise exploratória
Período registrado: até 27/10/2026.
Objetivo: construir o fluxo de ingestão e preparação dos dados, realizar enriquecimento socioeconômico com informações do IBGE e produzir análises exploratórias e geoespaciais.
Distribuição de responsabilidades
Integrante(s)	Entregável	Foco	Branch registrada
Hyago Queiroz	E1	Coleta automatizada via API REST	feat/sprint3-e1-coleta
Sofia Barros	E2	Pipeline ETL ponta a ponta	feat/sprint3-e2-etl
Vitória Alves	E3	EDA e mapa geoespacial	feat/sprint3-e3-eda
Maiara Xerente e Ludmylla Teixeira	E4	Reprodutibilidade, runner e integração Git	feat/sprint3-e4-readme


E1 — Coleta automatizada via API REST
- Autenticação por Bearer Token com segredo obtido de variável de ambiente.
- Paginação automática dos resultados.
- Controle de frequência das requisições (rate limiting).
- Tratamento de respostas HTTP, incluindo falhas de autenticação e limitação de requisições.
- Mascaramento de CPF/CNPJ antes da persistência e descarte de informações desnecessárias.
- Armazenamento de arquivos JSON/CSV em data/bruto/.
- Implementação principal em src/coleta/coleta_api.py, com testes em tests/test_coleta.py.
E2 — Pipeline ETL e enriquecimento IBGE
Implementado por Sofia Barros, conforme a divisão de tarefas documentada:
- Extração: leitura e consolidação dos dados brutos de IPTU, ISS e dívida ativa.
- Transformação: tratamento de valores ausentes, duplicidades e padronização dos campos.
- Enriquecimento: cruzamento de setores urbanos de Palmas com indicadores do Censo/IBGE, como renda média, população e densidade.
- Engenharia de atributos: criação de variáveis como tempo_inadimplencia_dias, faixa_valor, sazonalidade_mes e sazonalidade_trimestre.
- Saída tratada: geração de data/limpo/base_limpa.csv e data/pronto/base_pronta.csv.
- Persistência: carga nas tabelas relacionais, com tratamento transacional e registro de execução.
O relatório da Sprint 3 registra uma base enriquecida com 58.557 registros.

Arquivos principais:
- src/etl/etl_sefin.py
- src/etl/enriquecimento_ibge.py
- data/bruto/ibge_setores_palmas.csv
E3 — Análise exploratória e mapa geoespacial
- Estatísticas descritivas dos débitos, incluindo média, mediana, desvio padrão, quartis e valores extremos.
- Análise da evolução temporal, composição por tributo, distribuição de valores e relação entre score e valor.
- Notebook notebooks/eda_inadimplencia.ipynb.
- Mapa de concentração da inadimplência por setores e regiões de Palmas–TO, documentado como docs/mapa_inadimplencia_palmas.html.
- Relatório em docs/relatorio_eda_inadimplencia.md.
E4 — Reprodutibilidade e integração
- Atualização do README e das instruções de execução.
- Consolidação das dependências em requirements.txt.
- Desenvolvimento de scripts de execução unificada, registrados como executar_esteira.py e executar_esteira.bat.
- Revisão e integração de Pull Requests na branch principal.
Fluxo integrado da Sprint 3
Coleta REST
    |
    v
data/bruto/
    |
    v
ETL: limpeza e padronização
    |
    +----> Enriquecimento IBGE
    |
    v
data/pronto/base_pronta.csv
    |
    +----> Carga no PostgreSQL 3FN
    |
    +----> EDA e mapa geoespacial
    |
    v
Runner / execução integrada
Sprint 4 — Modelos de IA, scoring de recuperabilidade e painel MVP
Período: 29/10/2026 a 11/11/2026.
Módulo âncora: Módulo 6 — Introdução à Inteligência Artificial.
Objetivo: transformar a base preparada na Sprint 3 em informações preditivas e em um MVP interativo para apoiar a análise da dívida ativa.

O relatório técnico da Sprint 4 registra a conclusão dos quatro entregáveis (E1 a E4) dentro do prazo, com notebook documentado, modelos serializados em /models, painel MVP em Streamlit e rastreabilidade por commits e Pull Requests.
E1 — Divisão temporal e modelos baseline
A divisão dos dados em treino, validação e teste foi realizada por ordem cronológica. O split temporal foi adotado para reduzir o risco de data leakage, evitando que informações de períodos futuros fossem utilizadas para prever períodos anteriores.

Foram treinados dois modelos baseline:
- Regressão Logística: referência estatística para classificação.
- Árvore de Decisão: modelo baseado em regras de divisão dos atributos.
Os baselines serviram como referência para comparar os modelos mais complexos.
E2 — Modelos finais, treinamento e avaliação
A equipe avançou para o treinamento e a tunagem de:
- Random Forest
- XGBoost
A avaliação no conjunto de teste temporal contemplou:
- Acurácia (accuracy);
- Precisão (precision);
- Revocação (recall);
- F1-score;
- Matriz de confusão.
Também foram produzidos recortes de desempenho por faixa de renda e região, preparando a análise de equidade da Sprint 5.

Os modelos e transformadores de pré-processamento foram serializados em arquivos .joblib/`.pkl` no diretório models/. O repositório identifica o Random Forest como modelo campeão na arquitetura documentada; os resultados quantitativos devem ser consultados em models/model_metrics.json e nos artefatos de avaliação.
E3 — Scoring de recuperabilidade e pipeline de inferência
O scoring complementar organiza os registros em três faixas operacionais:
- Alta recuperabilidade
- Média recuperabilidade
- Baixa recuperabilidade
A documentação técnica do módulo descreve a distinção entre a probabilidade predita de inadimplência e a probabilidade complementar de recuperação estimada. O score combina essa estimativa com fatores relacionados ao débito, como antiguidade, faixa de valor, garantias/cooperatividade e indicadores socioeconômicos territoriais.

O pipeline de carregamento e inferência contempla:
- Localização e carregamento dos modelos serializados;
- Verificação de integridade por hash SHA-256;
- Cache em memória;
- Validação de schema e tipos;
- Tratamento defensivo de campos ausentes;
- Inferência de probabilidades;
- Integração com a fila Heap Máximo;
- Aplicação das regras de proteção social antes da priorização e da exportação.
Arquivos principais:
- src/scoring/recuperabilidade.py
- src/pipeline/carregamento_inferencia.py
- src/estruturas/arquitetura_dados.py
E4 — Painel MVP em Streamlit
O painel foi conectado aos artefatos de modelos e ao pipeline de inferência. O relatório técnico descreve três módulos funcionais principais:
1. Ranking de devedores: tabela dinâmica organizada pelo score de recuperabilidade, com filtros por faixa e perfil tributário.
2. Mapa de calor de inadimplência: visualização territorial da concentração de registros por região/setor de Palmas–TO.
3. Projeção de arrecadação potencial: simulador para estimar valores potencialmente recuperáveis a partir de uma atuação focalizada.
A documentação complementar do repositório também registra a opção de ordenação por Heap Máximo, um simulador individual de contribuinte/débito e uma área de metodologia e auditoria.
Divisão de responsabilidades — Sprint 4
Integrante	Foco	Atividades documentadas
Sofia Barros	Split temporal, baselines e classificação (E1/E2)	Divisão temporal sem vazamento de dados; treinamento dos baselines de Regressão Logística e Árvore de Decisão; treinamento e tunagem de Random Forest e XGBoost; exportação dos modelos para /models.
Hyago Queiroz	Scoring, pipeline e gestão Git (E2/E3)	Desenvolvimento do scoring de recuperabilidade; integração do carregamento dos modelos serializados ao backend; gerenciamento de branches e Pull Requests.
Vitória Alves	Interface MVP (E4)	Construção do painel Streamlit conectado ao pipeline, com ranking, mapa de calor e projeção de arrecadação.
Maiara Xerente	Métricas, subgrupos e análise técnica (E2/E3)	Extração e interpretação das métricas; recortes por renda e região; justificativas algorítmicas e de conformidade LGPD.
Ludmylla Teixeira	Consolidação, auditoria e entrega (E3/fechamento)	Organização e revisão do notebook (EDA → pré-processamento → treino → avaliação); revisão do diário de bordo e dos commits; consolidação e entrega.


Execução relacionada à Sprint 4
# Criar e ativar ambiente virtual
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# Linux/macOS
source .venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Executar testes
python -m unittest discover tests

# Executar a CLI com o modelo e a base indicados no relatório
python src/main.py --modelo random_forest_debt_model.joblib --dados data/divida_ativa_palmas.csv

# Iniciar o painel
streamlit run app.py
# Alternativa documentada:
python src/main.py --dashboard
Os comandos dependem da presença dos arquivos de dados, modelos e módulos correspondentes na versão/branch utilizada. Consulte python src/main.py --help caso as opções disponíveis tenham sido alteradas.

Sprint 5 — Governança, ética, fairness e proteção social
Período registrado: 12/11/2026 a 25/11/2026, com encerramento e regularização documentados em 30/11/2026.
Objetivo: consolidar a documentação de governança, avaliar diferenças de desempenho entre subgrupos, formalizar as salvaguardas de proteção social e registrar os impactos e limitações do sistema.
E1 — Model Card
Documento docs/MODEL_CARD.md, estruturado com referência ao padrão de Model Cards. Registra:
- Uso pretendido e usos não recomendados;
- Características da base utilizada;
- Métricas e avaliação por subgrupos;
- Limitações e riscos conhecidos;
- Considerações sobre vieses;
- Informações para interpretação dos resultados;
- Canal e processo de contestação previstos na documentação.
E2 — Relatório de Impacto Algorítmico (RIA)
Documento docs/RIA.md, organizado em quatro eixos:
1. Mapeamento de aspectos da LGPD, base legal, retenção e anonimização;
2. Auditoria quantitativa de fairness, incluindo Paridade Demográfica e Igualdade de Oportunidade por renda, região e setor;
3. Direito à explicação e análise de fatores que contribuíram para resultados;
4. Impactos sociais e proposta de auditoria periódica.
Código e resultados relacionados:
- src/auditoria/fairness_explicabilidade.py
- docs/auditoria_fairness_resultados.json
E3 — Proteção formal do IPTU Social
A proteção social foi implementada como bloqueio no fluxo de scoring e priorização para os grupos descritos na documentação do projeto: idosos, aposentados, pensionistas e pessoas com deficiência de baixa renda. O bloqueio também é aplicado quando a elegibilidade não pode ser determinada com segurança (fail-closed).

A proteção é integrada aos módulos de scoring, pipeline, fila e painel, com testes específicos registrados em tests/test_iptu_social.py.

Nota: os critérios jurídicos municipais exatos de elegibilidade — como idade mínima, limite de renda e confirmação cadastral — permanecem sujeitos à validação institucional. O comportamento conservador de bloqueio para casos indeterminados foi adotado como salvaguarda do protótipo.
E4 — Portfólio e governança
A entrega de fechamento consolidou:
- README e documentação do projeto;
- Model Card;
- Relatório de Impacto Algorítmico;
- Backlog e matriz de rastreabilidade do Product Owner;
- Relatório de execução da Sprint 5;
- Diário de bordo;
- Resultados da auditoria de fairness.
Arquivos:
- docs/BACKLOG_PO_SPRINT5.md
- docs/RELATORIO_EXECUCAO_SPRINT5.md
- docs/diario_de_bordo_sprint5.md
Execução da auditoria e testes da Sprint 5
# Executar auditoria de fairness e explicabilidade
python -m src.auditoria.fairness_explicabilidade

# Executar a suíte de testes
python -m unittest discover -s tests -v
O README de fechamento registra uma suíte de 52 testes para essa etapa. O relatório da Sprint 4, por sua vez, registra 36 testes naquele momento de desenvolvimento. A quantidade de testes pode mudar conforme a branch e a versão do repositório.
7. Como instalar e executar
Pré-requisitos
- Python 3.12 ou superior;
- Git;
- PostgreSQL, caso deseje executar os scripts de persistência;
- Dependências listadas em requirements.txt.
Clonar o repositório
git clone https://github.com/24sofiabarros/projeto_integrador_II.git
cd projeto_integrador_II
Criar ambiente virtual
Windows PowerShell:
python -m venv .venv
.\.venv\Scripts\Activate.ps1
Linux/macOS:
python3 -m venv .venv
source .venv/bin/activate
Instalar dependências
python -m pip install --upgrade pip
pip install -r requirements.txt
Configurar variáveis de ambiente
Se for utilizar a coleta que depende de autenticação:
# Linux/macOS
cp .env.example .env
# Windows PowerShell
Copy-Item .env.example .env
Preencha o .env somente com credenciais autorizadas para o ambiente de desenvolvimento. Não envie tokens, senhas ou outros segredos ao Git. O arquivo .env deve permanecer fora do controle de versão.
Treinar os modelos
python models/train_models.py
Executar auditoria
python -m src.auditoria.fairness_explicabilidade
Executar a CLI
python src/main.py --modelo random_forest_debt_model.joblib --dados data/divida_ativa_palmas.csv
Executar o painel
streamlit run app.py
Depois da inicialização, o Streamlit informa o endereço local para abrir no navegador.
Executar os testes
python -m unittest discover -s tests -v
Executar scripts do banco PostgreSQL
Com o PostgreSQL instalado e o banco sitrib criado:
psql -U postgres -d sitrib -f src/banco/schema_3fn.sql
psql -U postgres -d sitrib -f src/banco/seed_piloto.sql
psql -U postgres -d sitrib -f src/banco/consultas_validacao.sql
8. Requisitos e funcionalidades: situação do protótipo
A tabela distingue o escopo originalmente especificado do que está documentado como implementado no protótipo. “Simulado” ou “parcial” não deve ser interpretado como integração produtiva.
Requisito	Situação documentada	Implementação no protótipo	Pendência para produção
RF01 — Autenticação/RBAC/MFA	Protótipo simulado	Tela de login e perfis demonstrativos; MFA simulado	Autenticação institucional real e autorização efetiva
RF02 — APIs externas	Backend desenvolvido, fora do painel	Cliente REST e ETL documentados	Integração autorizada com endpoints reais da SEFIN e demais órgãos
RF03/RF04 — Cruzamento e alertas	Protótipo simulado/parcial	Grafo no backend e fluxo demonstrativo de alertas	Cruzamentos reais, regras validadas e persistência
RF05 — Dashboard e mapas	MVP	KPIs, filtros, ranking e mapa de concentração	Conexão com banco institucional e dados reais
RF06 — Consulta unificada	Parcial	Busca e visualização demonstrativa com explicabilidade	Histórico completo e integrações externas
RF07 — Notificações	Protótipo simulado	Minuta administrativa demonstrativa	PDF oficial, validação e registro real de envio/ciência
RF08 — Portal do cidadão	Protótipo simulado	Consulta e guia ilustrativas	DAM/PIX bancário e protocolo integrado
RF09 — Simulação de arrecadação	MVP	Cenários de arrecadação e exportação CSV documentados	Séries históricas reais e exportações adicionais
RF10 — Auditoria	Protótipo simulado	Registro demonstrativo em sessão	Persistência imutável e controles institucionais


9. Privacidade, ética e segurança
O projeto considera a proteção de dados pessoais e fiscais desde a coleta até a apresentação dos resultados. Entre as medidas documentadas estão:
- Minimização de dados e mascaramento de CPF/CNPJ;
- Segredos de integração mantidos em variáveis de ambiente;
- Separação temporal de treino, validação e teste;
- Bloqueio de priorização para grupos protegidos pelo IPTU Social e casos de elegibilidade indeterminada;
- Avaliação de métricas por subgrupos;
- Documentação de limitações e explicabilidade;
- Preservação da revisão humana nas decisões administrativas.
As funcionalidades de autenticação institucional, integração com serviços reais e trilha de auditoria persistente ainda possuem pendências para uma implantação produtiva.
10. Limitações conhecidas
1. Dados: os modelos e o MVP foram desenvolvidos e avaliados com dados sintéticos/calibrados e não foram validados em operação real da SEFIN Palmas.
2. Generalização: métricas obtidas em dados sintéticos não garantem desempenho equivalente em dados reais.
3. Equidade: a auditoria registrada identificou diferenças de desempenho por faixa de renda. O documento de resultados relata diferença de 35,49 pontos percentuais em Paridade Demográfica e 21,41 pontos percentuais em Igualdade de Oportunidade entre os grupos de renda “Acima de 10 SM” e “Até 2 SM”, no recorte de teste de 2024 (n = 359). Também registra amostra reduzida em alguns setores, incluindo Taquari (n = 20).
4. Critérios do IPTU Social: os critérios jurídicos municipais exatos precisam de confirmação institucional. O protótipo adota bloqueio conservador quando a elegibilidade é indeterminada.
5. Integrações: conexão com APIs de produção, autenticação institucional e persistência de auditoria ainda não estão concluídas.
6. Decisão humana: o score é apoio analítico e não deve ser tratado como decisão automática de cobrança, protesto ou execução fiscal.
11. Documentação complementar
Documento	Conteúdo
docs/arquitetura_dados.md	Estruturas de dados e análise de complexidade
docs/integracao_api.md	Integração e autenticação de APIs
docs/relatorio_eda_inadimplencia.md	Análise exploratória
docs/MODEL_CARD.md	Documentação do modelo
docs/RIA.md	Relatório de Impacto Algorítmico
docs/auditoria_fairness_resultados.json	Resultados estruturados da auditoria
docs/BACKLOG_PO_SPRINT5.md	Backlog e rastreabilidade
docs/RELATORIO_EXECUCAO_SPRINT5.md	Relatório de execução da Sprint 5
docs/diario_de_bordo_sprint5.md	Diário de bordo


12. Equipe
Projeto desenvolvido por equipe acadêmica do Bacharelado Interdisciplinar em Inteligência Artificial da Universidade Federal do Tocantins (UFT), no âmbito do Projeto Integrador II.
- Hyago Queiroz
- Ludmylla Teixeira
- Maiara Ktidi Xerente
- Sofia Barros
- Vitória Alves
Repositório: https://github.com/24sofiabarros/projeto_integrador_II
13. Aviso de uso
Este repositório tem finalidade acadêmica e demonstrativa. Não deve ser utilizado para tomar decisões reais sobre contribuintes, impor cobranças, determinar elegibilidade a benefícios ou iniciar procedimentos administrativos/judiciais sem validação institucional, jurídica, técnica e humana. Dados, credenciais e informações pessoais reais não devem ser inseridos no repositório.
