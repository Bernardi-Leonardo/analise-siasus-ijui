# Análise de Dados do SIASUS para Apoio à Gestão Municipal de Saúde — Ijuí/RS

Projeto prático desenvolvido na disciplina de **Banco de Dados** do curso de **Engenharia de Software (UNIJUÍ)**, com o objetivo de estruturar, tratar, analisar e visualizar os dados públicos de produção ambulatorial do Sistema Único de Saúde (**SIASUS/DATASUS**) referentes ao município de **Ijuí/RS (código IBGE `431020`)**.

---

## 1. Situação-Problema e Objetivo

A Secretaria Municipal de Saúde de Ijuí/RS precisa monitorar e avaliar os serviços ambulatoriais prestados tanto aos moradores locais quanto aos pacientes referenciados de outros municípios da região. Devido ao grande volume de registros brutos e às particularidades dos instrumentos de registro do SUS (BPA-I, BPA-C e APAC), os arquivos originais contêm códigos não padronizados, campos ausentes e chaves repetidas nas tabelas auxiliares.

**Objetivo:** Construir um fluxo reprodutível de engenharia e análise de dados — integrando **MySQL**, **Python (Pandas)** e **Matplotlib/Seaborn** — capaz de transformar a base bruta em indicadores gerenciais confiáveis e visualizações claras para apoiar a tomada de decisão.

---

## 2. Fontes de Dados e Período Analisado

* **Fonte Oficial:** Repositório de Dados Abertos do **DATASUS / Ministério da Saúde** (Sistema de Informações Ambulatoriais do SUS — **SIASUS**), complementado pelas tabelas auxiliares de estabelecimentos (`cadgerrs`), procedimentos (`tb_sigtaw`), ocupações (`cbo`), diagnósticos CID-10 (`s_cid`), municípios (`tb_municip`) e microrregiões (`tb_micibge` e `rl_municip_micibge`).
* **Recorte Geográfico:** Atendimentos realizados em estabelecimentos localizados no município de **Ijuí/RS** (`pa_ufmun = '431020'`).
* **Período Analisado:** Competência principal de processamento **`202608` (Agosto de 2026)**, abrangendo atendimentos realizados entre **maio e agosto de 2026 (`202605` a `202608`)** — correspondentes ao **2º e 3º trimestres (`2026T2` e `2026T3`)** e ao **3º e 4º bimestres (`2026B3` e `2026B4`)** — devido às reapresentações retroativas permitidas pelo faturamento ambulatorial do SUS.
* **Volume de Dados:** **75.192 registros** validados para Ijuí após o tratamento de integridade relacional na `VIEW` SQL.

---

## 3. Estrutura do Repositório

```text
├── view_siasus_ijui.sql                  # Script SQL de criação da VIEW deduplicada no MySQL
├── extrair_mysql.py                      # Conexão direta ao MySQL e extração da VIEW para CSV
├── exploracao.py                         # Análise exploratória inicial (dimensões, tipos, nulos e códigos)
├── preparacao.py                         # Limpeza, tratamento de variáveis e geração da base tratada
├── analise.py                            # Cálculo dos indicadores estratégicos (itens 3.1 a 3.6)
├── graficos.py                           # Geração automatizada das 7 visualizações em alta resolução
├── siasus_ijui.csv                       # Base extraída diretamente da VIEW do MySQL (75.192 linhas)
├── siasus_ijui_limpo.csv                 # Base tratada pronta para análise (75.192 linhas x 30 colunas)
├── grafico_01_qualidade.png              # Diagnóstico de registros sem diagnóstico ou perfil individual
├── grafico_02_totais.png                 # Comparativo global: apresentado vs. aprovado (qtd. e R$)
├── grafico_03_estabelecimentos.png       # Top 10 estabelecimentos por valor aprovado e diferenças
├── grafico_04_procedimentos_ocupacoes.png# Top 10 procedimentos e ocupações (CBO) por valor aprovado
├── grafico_05_demografia_fluxo.png       # Perfil por faixa etária/sexo e top 10 municípios de origem
├── grafico_06_complexidade_areas.png     # Distribuição por nível de complexidade e áreas críticas
└── grafico_07_temporal.png               # Evolução temporal da produção e gasto médio por procedimento

4. Metodologia e Tratamento de Dados
4.1. Modelagem Relacional e Deduplicação (view_siasus_ijui.sql)
Durante a auditoria relacional, identificou-se que tabelas auxiliares do DATASUS (como s_cid) possuíam códigos duplicados (ex.: código J450), o que multiplicava registros em LEFT JOIN diretos (76.755 linhas contra 75.192 registros reais na tabela pars). A VIEW vw_siasus_ijui foi estruturada com subconsultas agregadas (GROUP BY) em todas as tabelas auxiliares, garantindo integridade 1:1 e preservando exatamente os 75.192 registros originais.

4.2. Limpeza e Enriquecimento (preparacao.py)
Preservação de registros consolidados (BPA-C): Identificou-se que 3.557 registros (4,63%) representam produção consolidada sem identificação individual do paciente (sexo = '0', idade = 999 e cod_mun_paciente = '999999'), além de linhas com atributos idênticos por ausência de identificador de paciente na base pública. Esses registros foram mantidos para não subestimar o volume físico e financeiro do município.

Correção de idade ignorada: O código sentinela 999 foi convertido para NaN, corrigindo a média etária real dos pacientes atendidos de 64,23 para 54,97 anos.

Novas variáveis analíticas: Criação de faixas etárias padronizadas (Criança, Adolescente, Jovem, Adulto, Idoso), classificação de origem (Residente em Ijuí vs. Outro município), granularidade temporal (ano_bimestre e ano_trimestre) e diferenças entre produção apresentada e aprovada (dif_qtd e dif_valor).

5. Instruções de Execução
Pré-requisitos
MySQL Server 8.0+ com o banco siasus_ijui carregado e a VIEW criada via view_siasus_ijui.sql.

Python 3.10+ com as bibliotecas instaladas:
pip install pandas numpy matplotlib seaborn mysql-connector-python

Passo a Passo
1 - Criar/atualizar a VIEW no MySQL:
Execute o script view_siasus_ijui.sql no MySQL Workbench para gerar a visão vw_siasus_ijui (75.192 registros).

2 - Extrair os dados do MySQL para CSV:
python extrair_mysql.py

(Informe o usuário e a senha do MySQL quando solicitado no terminal para gerar siasus_ijui.csv.)

3 - Executar a exploração e a limpeza dos dados:
python exploracao.py
python preparacao.py

4 - Gerar os indicadores estratégicos e os gráficos:
python analise.py
python graficos.py

6. Principais Resultados e Limitações
Indicadores Globais: Foram apresentados 437.815 procedimentos (R$ 5.676.173,11) e aprovados 339.803 procedimentos (R$ 5.341.587,00), com glosa/diferença acumulada de R$ 334.586,11 e gasto médio geral de R$ 15,72 por procedimento aprovado.

Concentração Institucional: Entre os 11 estabelecimentos ativos, o Hospital de Clínicas Ijuí (57,29%, R$ 3.060.316,28) e a 17ª Coordenadoria Regional de Saúde (16,96%, R$ 905.952,76) concentram 74,25% de todo o recurso aprovado. O Hospital Bom Pastor Ijuí lidera em volume de registros (30.387), mas apresenta diferença de R$ 95.314,20 entre valores apresentados e aprovados.

Polo Regional de Saúde: 54,70% dos registros (41.128) correspondem a pacientes de fora de Ijuí ou consolidados, destacando-se Panambi (3.125), Jóia (3.063), Catuípe (2.461) e Crissiumal (2.339).

Procedimentos, Ocupações e Complexidade: A Alta Complexidade absorve 68,79% do orçamento (R$ 3.674.348,34). Lideram os gastos a Hemodiálise (R$ 396.474,32) e os medicamentos de alto custo Mepolizumabe (R$ 347.208,44) e Omalizumabe (R$ 304.643,20), colocando a ocupação de Farmacêutico no topo financeiro (R$ 909.558,72).

Áreas Prioritárias: A Oncologia responde por 32,35% do total aprovado (R$ 1.727.929,44). A Atenção Básica registra 11.291 procedimentos aprovados com valor faturado igual a R$ 0,00, pois seu financiamento no SUS ocorre por transferência fundo a fundo.

Limitações: Como a base concentra-se majoritariamente na competência 202608 (58.929 registros) somada a reapresentações retroativas, a série temporal permite comparar o faturamento recente e a evolução do custo médio por procedimento, mas não estabelece sazonalidade anual. Além disso, 52.542 registros possuem CID 0000 (não informado), comportamento esperado em exames laboratoriais e dispensação farmacêutica.