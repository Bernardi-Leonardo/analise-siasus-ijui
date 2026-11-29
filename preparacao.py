import pandas as pd
import numpy as np

# 1. Carrega a base delimitada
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

# 2. Remove colunas 100% vazias
df = df.drop(columns=["estabelecimento_natureza", "microrregiao_estabelecimento"])

# 3. Trata idade ignorada (999 -> NaN) e cria faixas etárias (Desafio 04)
df["idade"] = df["idade"].replace(999, np.nan)
bins = [-1, 11, 17, 29, 59, 130]
labels = ["Criança (0-11)", "Adolescente (12-17)", "Jovem (18-29)", "Adulto (30-59)", "Idoso (60+)"]
df["faixa_etaria"] = pd.cut(df["idade"], bins=bins, labels=labels).astype(object).fillna("Não informado")

# 4. Padroniza sexo e preenche descrições ausentes
mapa_sexo = {"F": "Feminino", "M": "Masculino", "0": "Não informado"}
df["sexo"] = df["sexo"].map(mapa_sexo).fillna("Não informado")

colunas_texto = ["nome_mun_paciente", "uf_paciente", "desc_cbo", "desc_cid", "estabelecimento_fantasia"]
for col in colunas_texto:
    df[col] = df[col].fillna("Não informado")

# 5. Cria colunas derivadas para facilitar os indicadores (Desafios 01, 02 e 05)
df["origem_paciente"] = np.where(df["cod_mun_paciente"] == "431020", "Residente em Ijuí", "Outro município")
df["dif_qtd"] = df["qtd_apresentada"] - df["qtd_aprovada"]
df["dif_valor"] = df["valor_apresentado"] - df["valor_aprovado"]

# 6. Salva a base tratada
df.to_csv("siasus_ijui_limpo.csv", index=False, encoding="utf-8-sig")

print("=== PREPARAÇÃO CONCLUÍDA ===")
print(f"Linhas mantidas: {df.shape[0]} | Colunas finais: {df.shape[1]}")
print(f"Nova média de idade (sem código 999): {df['idade'].mean():.2f} anos")
print("\nDistribuição por Sexo:")
print(df["sexo"].value_counts())
print("\nDistribuição por Origem do Paciente:")
print(df["origem_paciente"].value_counts())