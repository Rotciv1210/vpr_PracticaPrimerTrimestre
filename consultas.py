"""Consultas SQL del dashboard y función para ejecutarlas."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).parent / "datos" / "test.db"

# Gráfica 1: pedidos con fecha nula frente a pedidos con fecha válida
SQL_FECHAS = """
SELECT
    CASE
        WHEN transaction_date IS NULL THEN 'Fecha nula'
        ELSE 'Fecha válida'
    END AS estado_fecha,
    COUNT(*) AS num_pedidos
FROM sales_uuid
GROUP BY estado_fecha
ORDER BY num_pedidos DESC;
""".strip()

# Gráfica 2: cantidad vendida de cada producto por día en el último mes con datos
SQL_ULTIMO_MES = """
SELECT
    date(s.transaction_date) AS dia,
    p.product_name AS producto,
    SUM(s.quantity) AS cantidad_total
FROM sales_uuid s
INNER JOIN products_uuid p
    ON s.product_id = p.product_id
WHERE strftime('%Y-%m', s.transaction_date) = (
    SELECT strftime('%Y-%m', MAX(transaction_date))
    FROM sales_uuid
)
GROUP BY dia, producto
ORDER BY dia, cantidad_total DESC;
""".strip()

# Gráfica 3: unidades vendidas por categoría en todo el histórico (incluye fechas nulas)
SQL_CATEGORIAS = """
SELECT
    COALESCE(p.category, 'Sin categoría') AS categoria,
    SUM(s.quantity) AS unidades_vendidas
FROM sales_uuid s
LEFT JOIN products_uuid p
    ON s.product_id = p.product_id
GROUP BY categoria
ORDER BY unidades_vendidas DESC;
""".strip()

def ejecutar_consulta(sql: str) -> pd.DataFrame:
    """Ejecuta una consulta SQL sobre la base de datos y devuelve un DataFrame."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        return pd.read_sql_query(sql, conn)
