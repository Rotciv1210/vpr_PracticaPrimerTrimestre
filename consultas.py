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


def ejecutar_consulta(sql: str) -> pd.DataFrame:
    """Ejecuta una consulta SQL sobre la base de datos y devuelve un DataFrame."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        return pd.read_sql_query(sql, conn)
