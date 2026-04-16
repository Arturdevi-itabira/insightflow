from pathlib import Path
import sqlite3

import pandas as pd


banco_dados = Path("data/database/insightflow.sqlite")
pasta_saida = Path("data/analysis")
pasta_saida.mkdir(parents=True, exist_ok=True)


# Lendo os dados do banco
conexao = sqlite3.connect(banco_dados)

query = """
SELECT
    v.invoice_no,
    v.invoice_date,
    v.quantity,
    v.unit_price,
    v.total_value,
    cli.gender,
    cli.age,
    cat.category,
    pag.payment_method,
    shop.shopping_mall
FROM vendas v
JOIN clientes cli ON v.customer_id = cli.customer_id
JOIN categorias cat ON v.category_id = cat.category_id
JOIN metodos_pagamento pag ON v.payment_method_id = pag.payment_method_id
JOIN shoppings shop ON v.shopping_mall_id = shop.shopping_mall_id
"""

df = pd.read_sql_query(query, conexao)


# Estatisticas descritivas
estatisticas = df[["age", "quantity", "unit_price", "total_value"]].describe()
estatisticas.to_csv(pasta_saida / "estatisticas_descritivas.csv")


# Resumo por categoria
por_categoria = df.groupby("category")["total_value"].sum()
por_categoria = por_categoria.sort_values(ascending=False)
por_categoria = por_categoria.reset_index()
por_categoria.columns = ["categoria", "faturamento"]
por_categoria.to_csv(pasta_saida / "faturamento_por_categoria.csv", index=False)


# Resumo por forma de pagamento
por_pagamento = df.groupby("payment_method")["total_value"].sum()
por_pagamento = por_pagamento.sort_values(ascending=False)
por_pagamento = por_pagamento.reset_index()
por_pagamento.columns = ["metodo_pagamento", "faturamento"]
por_pagamento.to_csv(pasta_saida / "faturamento_por_pagamento.csv", index=False)


# Resumo por mes
df["mes"] = df["invoice_date"].str.slice(0, 7)
por_mes = df.groupby("mes")["total_value"].sum()
por_mes = por_mes.reset_index()
por_mes.columns = ["mes", "faturamento"]
por_mes.to_csv(pasta_saida / "faturamento_por_mes.csv", index=False)


# Correlacao entre colunas numericas
correlacao = df[["age", "quantity", "unit_price", "total_value"]].corr()
correlacao.to_csv(pasta_saida / "correlacao.csv")


# Outliers pelo metodo IQR
q1 = df["total_value"].quantile(0.25)
q3 = df["total_value"].quantile(0.75)
iqr = q3 - q1
limite_baixo = q1 - 1.5 * iqr
limite_alto = q3 + 1.5 * iqr

outliers = df[(df["total_value"] < limite_baixo) | (df["total_value"] > limite_alto)]
outliers = outliers.sort_values("total_value", ascending=False)
outliers.to_csv(pasta_saida / "outliers_total_value.csv", index=False)


# Algumas consultas SQL prontas tambem viram CSV
sql_categoria = """
SELECT
    c.category AS categoria,
    COUNT(*) AS total_vendas,
    ROUND(SUM(v.total_value), 2) AS faturamento
FROM vendas v
JOIN categorias c ON v.category_id = c.category_id
GROUP BY c.category
ORDER BY faturamento DESC
"""

sql_mes = """
SELECT
    SUBSTR(invoice_date, 1, 7) AS mes,
    COUNT(*) AS total_vendas,
    ROUND(SUM(total_value), 2) AS faturamento
FROM vendas
GROUP BY SUBSTR(invoice_date, 1, 7)
ORDER BY mes
"""

sql_ranking = """
SELECT
    c.category AS categoria,
    ROUND(SUM(v.total_value), 2) AS faturamento,
    RANK() OVER (ORDER BY SUM(v.total_value) DESC) AS posicao
FROM vendas v
JOIN categorias c ON v.category_id = c.category_id
GROUP BY c.category
ORDER BY posicao
"""

pd.read_sql_query(sql_categoria, conexao).to_csv(
    pasta_saida / "sql_faturamento_categoria.csv",
    index=False,
)
pd.read_sql_query(sql_mes, conexao).to_csv(
    pasta_saida / "sql_faturamento_mes.csv",
    index=False,
)
pd.read_sql_query(sql_ranking, conexao).to_csv(
    pasta_saida / "sql_ranking_categorias.csv",
    index=False,
)

conexao.close()


print("ANALISE FINALIZADA")
print("Linhas analisadas:", len(df))
print("Faturamento total:", round(df["total_value"].sum(), 2))
print("Ticket medio:", round(df["total_value"].mean(), 2))
print("Quantidade de outliers:", len(outliers))
print("Arquivos salvos em:", pasta_saida)
