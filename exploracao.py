import pandas as pd

# Carrega o CSV tratando o '\N' (padrão de NULL do MySQL) e mantendo zeros à esquerda nos códigos
df = pd.read_csv(
    "siasus_ijui.csv",
    na_values=["\\N", ""],
    dtype={
        "mes_atendimento": str,
        "mes_processamento": str,
        "cnes": str,
        "cod_mun_estabelecimento": str,
        "cod_mun_paciente": str,
        "cod_procedimento": str,
        "tipo_financiamento": str,
        "subtipo_financiamento": str,
        "nivel_complexidade": str,
        "cod_cbo": str,
        "raca_cor": str,
        "cod_cid": str,
    },
)

# 01. Dimensões (linhas e colunas)
print("=== 01. DIMENSÕES ===")
print(f"Linhas: {df.shape[0]} | Colunas: {df.shape[1]}\n")

# 02. Tipos de dados
print("=== 02. TIPOS ===")
print(df.dtypes)

# 03. Distribuição (valores mais frequentes nas principais dimensões)
print("\n=== 03. DISTRIBUIÇÃO (TOP 5) ===")
colunas_dim = ["mes_atendimento", "estabelecimento_fantasia", "desc_procedimento", "desc_cbo", "sexo"]
for col in colunas_dim:
    print(f"\n-- {col} --")
    print(df[col].value_counts(dropna=False).head(5))

# 04. Estatísticas (média, mediana, mínimo e máximo das medidas)
print("\n=== 04. ESTATÍSTICAS ===")
colunas_med = ["idade", "qtd_apresentada", "qtd_aprovada", "valor_apresentado", "valor_aprovado"]
print(df[colunas_med].describe(percentiles=[0.5]))

# 05. Ausências (valores nulos ou vazios por coluna)
print("\n=== 05. AUSÊNCIAS (NULOS) ===")
nulos = df.isnull().sum()
print(nulos[nulos > 0])

# 06. Consistência (códigos especiais do DATASUS, duplicatas e regras)
print("\n=== 06. CONSISTÊNCIA ===")
print(f"Linhas exatamente duplicadas: {df.duplicated().sum()}")
print(f"Registros com idade = 999 (ignorada/BPA-C): {(df['idade'] == 999).sum()}")
print(f"Registros com sexo = '0' (não informado/BPA-C): {(df['sexo'] == '0').sum()}")
print(f"Registros com qtd_aprovada > qtd_apresentada: {(df['qtd_aprovada'] > df['qtd_apresentada']).sum()}")
print(f"Registros com valor_aprovado > valor_apresentado: {(df['valor_aprovado'] > df['valor_apresentado']).sum()}")