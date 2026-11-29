import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="darkgrid")

df = pd.read_csv(
    "siasus_ijui_limpo.csv",
    dtype={
        "mes_atendimento": str,
        "cnes": str,
        "cod_mun_paciente": str,
        "cod_procedimento": str,
        "cod_cid": str,
        "nivel_complexidade": str,
    },
)

# === GRÁFICO 1: Qualidade dos dados (Valores ausentes antes do tratamento / códigos não informados) ===
nao_inf = pd.Series({
    "CID não informado (0000)": (df["cod_cid"] == "0000").sum(),
    "Sexo não informado (BPA-C)": (df["sexo"] == "Não informado").sum(),
    "Município paciente inválido (999999)": (df["cod_mun_paciente"] == "999999").sum(),
    "Idade ignorada (999 -> NaN)": df["idade"].isna().sum(),
}).sort_values()

plt.figure(figsize=(10, 4.5))
nao_inf.plot(kind="barh", color="#2b5c8f")
plt.title("Registros sem identificação individual ou diagnóstico (SIASUS Ijuí)")
plt.xlabel("Quantidade de registros")
plt.ylabel("Atributo")
plt.tight_layout()
plt.savefig("grafico_01_qualidade.png", dpi=150)
plt.show()

# === GRÁFICO 2: Indicadores gerais (Apresentado vs. Aprovado - Desafio 01/02) ===
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

totais_qtd = pd.Series({
    "Apresentada": df["qtd_apresentada"].sum(),
    "Aprovada": df["qtd_aprovada"].sum(),
})
totais_qtd.plot(kind="bar", color=["#4c72b0", "#55a868"], ax=axes[0], rot=0)
axes[0].set_title("Quantidade total de procedimentos")
axes[0].set_ylabel("Quantidade")

totais_val = pd.Series({
    "Apresentado": df["valor_apresentado"].sum(),
    "Aprovado": df["valor_aprovado"].sum(),
})
totais_val.plot(kind="bar", color=["orange", "green"], ax=axes[1], rot=0)
axes[1].set_title("Valores financeiros totais (R$)")
axes[1].set_ylabel("Valor (R$)")

plt.tight_layout()
plt.savefig("grafico_02_totais.png", dpi=150)
plt.show()

# === GRÁFICO 3: Estabelecimentos (Desafio 02) ===
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

estab = df.groupby("estabelecimento_fantasia", as_index=False).agg(
    valor_aprovado=("valor_aprovado", "sum"),
    dif_valor=("dif_valor", "sum"),
)

top_estab_val = estab.nlargest(10, "valor_aprovado").sort_values("valor_aprovado")
axes[0].barh(top_estab_val["estabelecimento_fantasia"].str.slice(0, 32), top_estab_val["valor_aprovado"], color="#2b5c8f")
axes[0].set_title("Top 10 estabelecimentos por valor aprovado (R$)")
axes[0].set_xlabel("Valor aprovado (R$)")

top_estab_dif = estab.nlargest(10, "dif_valor").sort_values("dif_valor")
axes[1].barh(top_estab_dif["estabelecimento_fantasia"].str.slice(0, 32), top_estab_dif["dif_valor"], color="#c44e52")
axes[1].set_title("Top 10 maiores diferenças financeiras (R$)")
axes[1].set_xlabel("Diferença apresentado - aprovado (R$)")

plt.tight_layout()
plt.savefig("grafico_03_estabelecimentos.png", dpi=150)
plt.close()

# === GRÁFICO 4: Procedimentos e Ocupações (Desafio 03) ===
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

top_proc = (
    df.groupby("desc_procedimento", as_index=False)["valor_aprovado"]
    .sum()
    .nlargest(10, "valor_aprovado")
    .sort_values("valor_aprovado")
)
axes[0].barh(top_proc["desc_procedimento"].str.slice(0, 35), top_proc["valor_aprovado"], color="#4c72b0")
axes[0].set_title("Top 10 procedimentos por valor aprovado (R$)")
axes[0].set_xlabel("Valor aprovado (R$)")

top_cbo = (
    df.groupby("desc_cbo", as_index=False)["valor_aprovado"]
    .sum()
    .nlargest(10, "valor_aprovado")
    .sort_values("valor_aprovado")
)
axes[1].barh(top_cbo["desc_cbo"].str.slice(0, 35), top_cbo["valor_aprovado"], color="#55a868")
axes[1].set_title("Top 10 ocupações (CBO) por valor aprovado (R$)")
axes[1].set_xlabel("Valor aprovado (R$)")

plt.tight_layout()
plt.savefig("grafico_04_procedimentos_ocupacoes.png", dpi=150)
plt.close()

# === GRÁFICO 5: Perfil Demográfico e Fluxo Regional (Desafios 04 e 05) ===
fig, axes = plt.subplots(1, 2, figsize=(15, 6))

ordem_faixas = ["Criança (0-11)", "Adolescente (12-17)", "Jovem (18-29)", "Adulto (30-59)", "Idoso (60+)", "Não informado"]
demo = df.groupby(["faixa_etaria", "sexo"], as_index=False)["cnes"].count().rename(columns={"cnes": "registros"})
sns.barplot(data=demo, x="faixa_etaria", y="registros", hue="sexo", order=ordem_faixas, ax=axes[0])
axes[0].set_title("Atendimentos por faixa etária e sexo")
axes[0].set_xlabel("Faixa etária")
axes[0].set_ylabel("Quantidade de registros")
axes[0].tick_params(axis="x", rotation=20)

top_mun = (
    df.groupby("nome_mun_paciente", as_index=False)["cnes"]
    .count()
    .rename(columns={"cnes": "registros"})
    .nlargest(10, "registros")
    .sort_values("registros")
)
axes[1].barh(top_mun["nome_mun_paciente"], top_mun["registros"], color="#8172b3")
axes[1].set_title("Top 10 municípios de origem dos pacientes")
axes[1].set_xlabel("Quantidade de registros")

plt.tight_layout()
plt.savefig("grafico_05_demografia_fluxo.png", dpi=150)
plt.close()

# === GRÁFICO 6: Complexidade e Áreas Prioritárias (Desafio 06) ===
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

mapa_cpl = {"1": "Atenção Básica", "2": "Média Complexidade", "3": "Alta Complexidade", "0": "Não se aplica"}
df["desc_complexidade"] = df["nivel_complexidade"].map(mapa_cpl).fillna(df["nivel_complexidade"])
cpl = df.groupby("desc_complexidade", as_index=False)["valor_aprovado"].sum().sort_values("valor_aprovado")
axes[0].barh(cpl["desc_complexidade"], cpl["valor_aprovado"], color="#dd8452")
axes[0].set_title("Valor aprovado por nível de complexidade (R$)")
axes[0].set_xlabel("Valor aprovado (R$)")

cond_onco = (
    df["cod_cid"].str.startswith(("C", "D0", "D1", "D2", "D3", "D4"), na=False)
    | df["cod_procedimento"].str.startswith(("0304", "0416"), na=False)
    | df["desc_cbo"].str.contains("oncolog|radioterap", case=False, na=False)
)
cond_mental = (
    df["cod_cid"].str.startswith("F", na=False)
    | df["cod_procedimento"].str.startswith("030108", na=False)
    | df["desc_cbo"].str.contains("psiquiatr|psicolog", case=False, na=False)
)
cond_ab = df["nivel_complexidade"] == "1"

areas = pd.Series({
    "Atenção Básica": df[cond_ab]["valor_aprovado"].sum(),
    "Saúde Mental": df[cond_mental]["valor_aprovado"].sum(),
    "Oncologia": df[cond_onco]["valor_aprovado"].sum(),
})
areas.plot(kind="barh", color="#64b5cd", ax=axes[1])
axes[1].set_title("Valor aprovado nas áreas prioritárias (R$)")
axes[1].set_xlabel("Valor aprovado (R$)")

plt.tight_layout()
plt.savefig("grafico_06_complexidade_areas.png", dpi=150)
plt.close()

print("Todos os 6 gráficos foram gerados com sucesso!")

# === GRÁFICO 7: Evolução Temporal e Gasto Médio por Procedimento (Desafio 01 / 05) ===
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

temp = (
    df.groupby("mes_atendimento", as_index=False)
    .agg(qtd_aprovada=("qtd_aprovada", "sum"), valor_aprovado=("valor_aprovado", "sum"))
    .sort_values("mes_atendimento")
)
temp["gasto_medio"] = (temp["valor_aprovado"] / temp["qtd_aprovada"].replace(0, float("nan"))).astype(float)

axes[0].bar(temp["mes_atendimento"], temp["qtd_aprovada"], color="#4c72b0")
axes[0].set_title("Quantidade aprovada por competência (YYYYMM)")
axes[0].set_xlabel("Competência")
axes[0].set_ylabel("Quantidade aprovada")

axes[1].plot(temp["mes_atendimento"], temp["gasto_medio"], marker="o", linewidth=2.5, color="#dd8452")
axes[1].set_title("Evolução do gasto médio por procedimento aprovado (R$)")
axes[1].set_xlabel("Competência")
axes[1].set_ylabel("Gasto médio (R$)")

plt.tight_layout()
plt.savefig("grafico_07_temporal.png", dpi=150)
plt.close()

print("Todos os 7 gráficos foram atualizados com os 75.192 registos!")