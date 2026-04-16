# InsightFlow

Projeto para Análise de vendas

## ETL

O foco desta parte foi fazer o ETL:

- ler o arquivo `customer_shopping_data.csv`;
- tratar valores nulos e duplicados;
- padronizar datas;
- calcular preco unitario e valor total da venda;
- salvar um CSV tratado;
- criar um banco SQLite com tabelas separadas.

## Como rodar

```powershell
.\venv\Scripts\python.exe .\src\etl.py
```

## Tabelas do banco

- `clientes`
- `categorias`
- `metodos_pagamento`
- `shoppings`
- `vendas`

## Analise

Depois do ETL, rode:

```powershell
.\venv\Scripts\python.exe .\src\analise.py
```

Esse script gera arquivos de analise em `data/analysis`.

## Dashboard

Para abrir o dashboard:

```powershell
.\venv\Scripts\streamlit.exe run .\main.py
```
