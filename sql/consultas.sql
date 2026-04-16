-- Total geral
SELECT
    COUNT(*) AS total_vendas,
    ROUND(SUM(total_value), 2) AS faturamento_total,
    ROUND(AVG(total_value), 2) AS ticket_medio
FROM vendas;


-- Faturamento por categoria
SELECT
    c.category AS categoria,
    COUNT(*) AS total_vendas,
    ROUND(SUM(v.total_value), 2) AS faturamento
FROM vendas v
JOIN categorias c ON v.category_id = c.category_id
GROUP BY c.category
ORDER BY faturamento DESC;


-- Faturamento por mes
SELECT
    SUBSTR(invoice_date, 1, 7) AS mes,
    COUNT(*) AS total_vendas,
    ROUND(SUM(total_value), 2) AS faturamento
FROM vendas
GROUP BY SUBSTR(invoice_date, 1, 7)
ORDER BY mes;


-- Ranking das categorias por faturamento
SELECT
    c.category AS categoria,
    ROUND(SUM(v.total_value), 2) AS faturamento,
    RANK() OVER (ORDER BY SUM(v.total_value) DESC) AS posicao
FROM vendas v
JOIN categorias c ON v.category_id = c.category_id
GROUP BY c.category
ORDER BY posicao;


-- Crescimento mensal usando window function
WITH vendas_mes AS (
    SELECT
        SUBSTR(invoice_date, 1, 7) AS mes,
        SUM(total_value) AS faturamento
    FROM vendas
    GROUP BY SUBSTR(invoice_date, 1, 7)
)
SELECT
    mes,
    ROUND(faturamento, 2) AS faturamento,
    ROUND(LAG(faturamento) OVER (ORDER BY mes), 2) AS faturamento_mes_anterior,
    ROUND(faturamento - LAG(faturamento) OVER (ORDER BY mes), 2) AS diferenca
FROM vendas_mes
ORDER BY mes;


-- Top 3 shoppings por mes
WITH vendas_shopping_mes AS (
    SELECT
        SUBSTR(v.invoice_date, 1, 7) AS mes,
        s.shopping_mall AS shopping,
        SUM(v.total_value) AS faturamento
    FROM vendas v
    JOIN shoppings s ON v.shopping_mall_id = s.shopping_mall_id
    GROUP BY SUBSTR(v.invoice_date, 1, 7), s.shopping_mall
),
ranking AS (
    SELECT
        mes,
        shopping,
        faturamento,
        ROW_NUMBER() OVER (
            PARTITION BY mes
            ORDER BY faturamento DESC
        ) AS posicao
    FROM vendas_shopping_mes
)
SELECT
    mes,
    shopping,
    ROUND(faturamento, 2) AS faturamento,
    posicao
FROM ranking
WHERE posicao <= 3
ORDER BY mes, posicao;
