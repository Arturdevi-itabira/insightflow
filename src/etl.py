from pathlib import Path
import sqlite3

import pandas as pd


# Caminhos dos arquivos
arquivo_csv = Path("customer_shopping_data.csv")
pasta_processada = Path("data/processed")
pasta_banco = Path("data/database")

pasta_processada.mkdir(parents=True, exist_ok=True)
pasta_banco.mkdir(parents=True, exist_ok=True)

arquivo_tratado = pasta_processada / "customer_shopping_clean.csv"
banco_dados = pasta_banco / "insightflow.sqlite"


# Le os dados
df = pd.read_csv(arquivo_csv)

linhas_iniciais = len(df)
nulos_iniciais = int(df.isna().sum().sum())
duplicados_iniciais = int(df.duplicated().sum())


# Limpeza 
colunas_texto = [
    "invoice_no",
    "customer_id",
    "gender",
    "category",
    "payment_method",
    "invoice_date",
    "shopping_mall",
]

for coluna in colunas_texto:
    df[coluna] = df[coluna].fillna("").astype(str).str.strip()
    df[coluna] = df[coluna].replace("", None)

df = df.dropna()
df = df.drop_duplicates()
df = df.drop_duplicates(subset=["invoice_no"], keep="first")

df["gender"] = df["gender"].str.title()
df["category"] = df["category"].str.title()
df["payment_method"] = df["payment_method"].str.title()
df["shopping_mall"] = df["shopping_mall"].str.title()


# Padroniza numeros e datas
df["age"] = pd.to_numeric(df["age"], errors="coerce")
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["invoice_date"] = pd.to_datetime(df["invoice_date"], dayfirst=True, errors="coerce")

df = df.dropna(subset=["age", "quantity", "price", "invoice_date"])
df = df[(df["age"] >= 0) & (df["age"] <= 120)]
df = df[df["quantity"] > 0]
df = df[df["price"] >= 0]

df["age"] = df["age"].astype(int)
df["quantity"] = df["quantity"].astype(int)
df["price"] = df["price"].round(2)

# No arquivo, price se comporta como valor total da linha.
df["unit_price"] = (df["price"] / df["quantity"]).round(2)
df["total_value"] = df["price"]
df = df.drop(columns=["price"])
df["invoice_date"] = df["invoice_date"].dt.strftime("%Y-%m-%d")


# Salva uma versao tratada em CSV
df.to_csv(arquivo_tratado, index=False)


#Criar tabelas para o banco 
clientes = df[["customer_id", "gender", "age"]].drop_duplicates("customer_id")

categorias = df[["category"]].drop_duplicates()
categorias = categorias.sort_values("category")
categorias = categorias.reset_index(drop=True)
categorias.insert(0, "category_id", categorias.index + 1)

pagamentos = df[["payment_method"]].drop_duplicates()
pagamentos = pagamentos.sort_values("payment_method")
pagamentos = pagamentos.reset_index(drop=True)
pagamentos.insert(0, "payment_method_id", pagamentos.index + 1)

shoppings = df[["shopping_mall"]].drop_duplicates()
shoppings = shoppings.sort_values("shopping_mall")
shoppings = shoppings.reset_index(drop=True)
shoppings.insert(0, "shopping_mall_id", shoppings.index + 1)

vendas = df.merge(categorias, on="category", how="left")
vendas = vendas.merge(pagamentos, on="payment_method", how="left")
vendas = vendas.merge(shoppings, on="shopping_mall", how="left")

vendas = vendas[
    [
        "invoice_no",
        "customer_id",
        "category_id",
        "payment_method_id",
        "shopping_mall_id",
        "invoice_date",
        "quantity",
        "unit_price",
        "total_value",
    ]
]


#Grava no SQLite
if banco_dados.exists():
    banco_dados.unlink()

conexao = sqlite3.connect(banco_dados)

clientes.to_sql("clientes", conexao, if_exists="replace", index=False)
categorias.to_sql("categorias", conexao, if_exists="replace", index=False)
pagamentos.to_sql("metodos_pagamento", conexao, if_exists="replace", index=False)
shoppings.to_sql("shoppings", conexao, if_exists="replace", index=False)
vendas.to_sql("vendas", conexao, if_exists="replace", index=False)

conexao.close()


# Mostra o resumo no terminal
linhas_finais = len(df)
linhas_removidas = linhas_iniciais - linhas_finais
faturamento_total = df["total_value"].sum()

print(f"""
RESUMO DO ETL

Linhas no CSV original: {linhas_iniciais}
Linhas depois da limpeza: {linhas_finais}
Linhas removidas: {linhas_removidas}

Valores nulos encontrados no inicio: {nulos_iniciais}
Linhas duplicadas encontradas no inicio: {duplicados_iniciais}

Periodo dos dados: {df["invoice_date"].min()} ate {df["invoice_date"].max()}
Faturamento total: {faturamento_total:.2f}

Arquivos gerados:
- {arquivo_tratado}
- {banco_dados}
""")
