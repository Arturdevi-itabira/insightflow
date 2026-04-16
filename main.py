from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(page_title="InsightFlow", layout="wide")

arquivo_dados = Path("data/processed/customer_shopping_clean.csv")

st.title("InsightFlow")
st.write("Dashboard de vendas")

if not arquivo_dados.exists():
    st.error("Arquivo tratado nao encontrado. Rode primeiro: python src/etl.py")
    st.stop()


# Carregar dados
df = pd.read_csv(arquivo_dados)
df["invoice_date"] = pd.to_datetime(df["invoice_date"])


# Filtros
st.sidebar.header("Filtros")

data_minima = df["invoice_date"].min().date()
data_maxima = df["invoice_date"].max().date()

data_inicio = st.sidebar.date_input(
    "Data inicial",
    value=data_minima,
    min_value=data_minima,
    max_value=data_maxima,
)

data_fim = st.sidebar.date_input(
    "Data final",
    value=data_maxima,
    min_value=data_minima,
    max_value=data_maxima,
)

categorias = sorted(df["category"].unique())
pagamentos = sorted(df["payment_method"].unique())
shoppings = sorted(df["shopping_mall"].unique())

categorias_escolhidas = st.sidebar.multiselect(
    "Categorias",
    categorias,
    default=categorias,
)

pagamentos_escolhidos = st.sidebar.multiselect(
    "Metodos de pagamento",
    pagamentos,
    default=pagamentos,
)

shoppings_escolhidos = st.sidebar.multiselect(
    "Shoppings",
    shoppings,
    default=shoppings,
)


# Aplicar filtros
df_filtrado = df.copy()

data_inicio = pd.to_datetime(data_inicio)
data_fim = pd.to_datetime(data_fim)

if data_inicio > data_fim:
    st.warning("A data inicial nao pode ser maior que a data final.")
    st.stop()

df_filtrado = df_filtrado[df_filtrado["invoice_date"] >= data_inicio]
df_filtrado = df_filtrado[df_filtrado["invoice_date"] <= data_fim]
df_filtrado = df_filtrado[df_filtrado["category"].isin(categorias_escolhidas)]
df_filtrado = df_filtrado[df_filtrado["payment_method"].isin(pagamentos_escolhidos)]
df_filtrado = df_filtrado[df_filtrado["shopping_mall"].isin(shoppings_escolhidos)]

if df_filtrado.empty:
    st.warning("Nenhum dado encontrado com esses filtros.")
    st.stop()


# KPIs principais
faturamento_total = df_filtrado["total_value"].sum()
ticket_medio = df_filtrado["total_value"].mean()
total_vendas = len(df_filtrado)
total_clientes = df_filtrado["customer_id"].nunique()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Faturamento Total", f"{faturamento_total:,.2f}")
col2.metric("Ticket Medio", f"{ticket_medio:,.2f}")
col3.metric("Total de Vendas", total_vendas)
col4.metric("Clientes Unicos", total_clientes)


# Serie temporal
st.subheader("Faturamento por Mes")

df_filtrado["mes"] = df_filtrado["invoice_date"].dt.to_period("M").astype(str)
faturamento_mes = df_filtrado.groupby("mes")["total_value"].sum()
st.line_chart(faturamento_mes)


# Graficos por categoria e shopping
coluna_grafico_1, coluna_grafico_2 = st.columns(2)

with coluna_grafico_1:
    st.subheader("Faturamento por Categoria")
    faturamento_categoria = df_filtrado.groupby("category")["total_value"].sum()
    faturamento_categoria = faturamento_categoria.sort_values(ascending=False)
    st.bar_chart(faturamento_categoria)

with coluna_grafico_2:
    st.subheader("Faturamento por Shopping")
    faturamento_shopping = df_filtrado.groupby("shopping_mall")["total_value"].sum()
    faturamento_shopping = faturamento_shopping.sort_values(ascending=False)
    st.bar_chart(faturamento_shopping)


# Tabela final
st.subheader("Dados Filtrados")
st.dataframe(df_filtrado.head(100))
