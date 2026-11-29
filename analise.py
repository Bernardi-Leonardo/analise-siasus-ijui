import numpy as np
import pandas as pd

# Carrega a base limpa mantendo os códigos identificadores como texto
df = pd.read_csv(
    "siasus_ijui_limpo.csv",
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

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

# Colunas auxiliares de granularidade temporal (Ano, Bimestre e Trimestre)
df["ano"] = df["mes_atendimento"].str.slice(0, 4)
df["mes_num"] = df["mes_atendimento"].str.slice(4, 6).astype(int)
df["ano_bimestre"] = df["ano"] + "B" + ((df["mes_num"] - 1) // 2 + 1).astype(str)
df["ano_trimestre"] = df["ano"] + "T" + ((df["mes_num"] - 1) // 3 + 1).astype(str)

# === 3.1. VOLUME E EVOLUÇÃO TEMPORAL (MÊS, BIMESTRE E TRIMESTRE) ===
print("=== 3.1A. EVOLUÇÃO MENSAL E GASTO MÉDIO POR PROCEDIMENTO ===")
temporal = (
    df.groupby("mes_atendimento", as_index=False)
    .agg(
        total_registros=("cnes", "count"),
        qtd_apresentada=("qtd_apresentada", "sum"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_apresentado=("valor_apresentado", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
    )
    .sort_values("mes_atendimento")
)
temporal["gasto_medio_proc"] = np.where(
    temporal["qtd_aprovada"] > 0,
    (temporal["valor_aprovado"] / temporal["qtd_aprovada"]).round(2),
    0.0,
)
print(temporal.to_string(index=False))

print("\n=== 3.1B. PRODUÇÃO POR BIMESTRE ===")
bimestral = (
    df.groupby("ano_bimestre", as_index=False)
    .agg(
        total_registros=("cnes", "count"),
        qtd_apresentada=("qtd_apresentada", "sum"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
    )
    .sort_values("ano_bimestre")
)
print(bimestral.to_string(index=False))

print("\n=== 3.1C. PRODUÇÃO POR TRIMESTRE ===")
trimestral = (
    df.groupby("ano_trimestre", as_index=False)
    .agg(
        total_registros=("cnes", "count"),
        qtd_apresentada=("qtd_apresentada", "sum"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
    )
    .sort_values("ano_trimestre")
)
print(trimestral.to_string(index=False))

# === 3.2. PRODUÇÃO POR ESTABELECIMENTO DE SAÚDE ===
print("\n=== 3.2. RANKING DE PRODUÇÃO POR ESTABELECIMENTO ===")
estab = (
    df.groupby(["cnes", "estabelecimento_fantasia"], as_index=False)
    .agg(
        total_registros=("cnes", "count"),
        qtd_apresentada=("qtd_apresentada", "sum"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_apresentado=("valor_apresentado", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
        diferenca_valor=("dif_valor", "sum"),
    )
    .sort_values("valor_aprovado", ascending=False)
)
estab["part_valor_%"] = (estab["valor_aprovado"] / estab["valor_aprovado"].sum() * 100).round(2)
print(estab.to_string(index=False))

# === 3.3. PROCEDIMENTOS E OCUPAÇÕES (TOP 10 POR VALOR APROVADO) ===
print("\n=== 3.3A. TOP 10 PROCEDIMENTOS POR VALOR APROVADO ===")
proc = (
    df.groupby(["cod_procedimento", "desc_procedimento"], as_index=False)
    .agg(
        registros=("cnes", "count"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
    )
    .sort_values("valor_aprovado", ascending=False)
    .head(10)
)
proc["desc_procedimento"] = proc["desc_procedimento"].str.slice(0, 45)
print(proc.to_string(index=False))

print("\n=== 3.3B. TOP 10 OCUPAÇÕES (CBO) POR VALOR APROVADO ===")
ocup = (
    df.groupby(["cod_cbo", "desc_cbo"], as_index=False)
    .agg(
        registros=("cnes", "count"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
    )
    .sort_values("valor_aprovado", ascending=False)
    .head(10)
)
ocup["desc_cbo"] = ocup["desc_cbo"].str.slice(0, 45)
print(ocup.to_string(index=False))

# === 3.4. PERFIL DEMOGRÁFICO E EPIDEMIOLÓGICO ===
print("\n=== 3.4A. PERFIL POR FAIXA ETÁRIA E SEXO ===")
demo = (
    df.groupby(["faixa_etaria", "sexo"], as_index=False)
    .agg(
        registros=("cnes", "count"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
    )
    .sort_values(["faixa_etaria", "registros"], ascending=[True, False])
)
print(demo.to_string(index=False))

print("\n=== 3.4B. TOP 10 DIAGNÓSTICOS (CID-10) POR REGISTROS ===")
cid = (
    df.groupby(["cod_cid", "desc_cid"], as_index=False)
    .agg(
        registros=("cnes", "count"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
    )
    .sort_values("registros", ascending=False)
    .head(10)
)
cid["desc_cid"] = cid["desc_cid"].str.slice(0, 45)
print(cid.to_string(index=False))

# === 3.5. FLUXOS REGIONAIS E RECURSOS FINANCEIROS ===
print("\n=== 3.5A. ORIGEM DOS PACIENTES (RESIDENTES EM IJUÍ VS. OUTROS MUNICÍPIOS) ===")
origem = df.groupby("origem_paciente", as_index=False).agg(
    registros=("cnes", "count"),
    qtd_aprovada=("qtd_aprovada", "sum"),
    valor_aprovado=("valor_aprovado", "sum"),
)
origem["part_reg_%"] = (origem["registros"] / len(df) * 100).round(2)
print(origem.to_string(index=False))

print("\n=== 3.5B. TOP 10 MUNICÍPIOS DE ORIGEM DOS PACIENTES ===")
fluxo = (
    df.groupby(["cod_mun_paciente", "nome_mun_paciente", "uf_paciente"], as_index=False)
    .agg(
        registros=("cnes", "count"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
    )
    .sort_values("registros", ascending=False)
    .head(10)
)
fluxo["part_reg_%"] = (fluxo["registros"] / len(df) * 100).round(2)
print(fluxo.to_string(index=False))

print("\n=== 3.5C. RESUMO FINANCEIRO GERAL (APRESENTADO VS. APROVADO) ===")
resumo_fin = pd.DataFrame([{
    "qtd_apresentada": df["qtd_apresentada"].sum(),
    "qtd_aprovada": df["qtd_aprovada"].sum(),
    "dif_qtd": df["dif_qtd"].sum(),
    "valor_apresentado": df["valor_apresentado"].sum(),
    "valor_aprovado": df["valor_aprovado"].sum(),
    "dif_valor": df["dif_valor"].sum(),
    "gasto_medio_geral_proc": round(df["valor_aprovado"].sum() / df["qtd_aprovada"].sum(), 2),
}])
print(resumo_fin.to_string(index=False))

# === 3.6. RECURSOS POR COMPLEXIDADE E FOCO EM ÁREAS CRÍTICAS ===
print("\n=== 3.6A. RECURSOS POR NÍVEL DE COMPLEXIDADE ===")
mapa_cpl = {
    "1": "1 - Atenção Básica",
    "2": "2 - Média Complexidade",
    "3": "3 - Alta Complexidade",
    "0": "0 - Não se aplica",
}
df["desc_complexidade"] = df["nivel_complexidade"].map(mapa_cpl).fillna(df["nivel_complexidade"])
cpl = (
    df.groupby("desc_complexidade", as_index=False)
    .agg(
        registros=("cnes", "count"),
        qtd_apresentada=("qtd_apresentada", "sum"),
        qtd_aprovada=("qtd_aprovada", "sum"),
        valor_apresentado=("valor_apresentado", "sum"),
        valor_aprovado=("valor_aprovado", "sum"),
    )
    .sort_values("valor_aprovado", ascending=False)
)
cpl["part_valor_%"] = (cpl["valor_aprovado"] / cpl["valor_aprovado"].sum() * 100).round(2)
print(cpl.to_string(index=False))

print("\n=== 3.6B. ÁREAS CRÍTICAS (APRESENTADO VS. APROVADO) ===")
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

areas = []
for nome, filtro in [("Oncologia", cond_onco), ("Saúde Mental", cond_mental), ("Atenção Básica", cond_ab)]:
    sub = df[filtro]
    areas.append({
        "area_critica": nome,
        "registros": len(sub),
        "qtd_apresentada": sub["qtd_apresentada"].sum(),
        "qtd_aprovada": sub["qtd_aprovada"].sum(),
        "valor_apresentado": sub["valor_apresentado"].sum(),
        "valor_aprovado": sub["valor_aprovado"].sum(),
        "dif_valor": sub["dif_valor"].sum(),
        "part_valor_%": round(sub["valor_aprovado"].sum() / df["valor_aprovado"].sum() * 100, 2),
    })
print(pd.DataFrame(areas).to_string(index=False))