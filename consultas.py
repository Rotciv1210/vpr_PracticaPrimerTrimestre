"""Consultas SQL del dashboard y funciones para ejecutarlas."""

import re
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).resolve().parent / "datos" / "test.db"

# Indicadores generales que se muestran en la cabecera del dashboard
SQL_KPIS = """
SELECT
    COUNT(*) AS total_pedidos,
    COALESCE(SUM(quantity), 0) AS unidades_vendidas,
    ROUND(COALESCE(SUM(quantity * price), 0), 2) AS ingresos,
    COUNT(DISTINCT product_id) AS productos_distintos,
    SUM(CASE WHEN transaction_date IS NULL THEN 1 ELSE 0 END) AS pedidos_fecha_nula
FROM sales_uuid;
""".strip()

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

# Ejemplos que se ofrecen en la consola de consultas
EJEMPLOS = {
    "Top 10 productos": """
SELECT
    p.product_name AS producto,
    SUM(s.quantity) AS unidades
FROM sales_uuid s
JOIN products_uuid p ON s.product_id = p.product_id
GROUP BY producto
ORDER BY unidades DESC
LIMIT 10;
""".strip(),
    "Ventas por tienda": """
SELECT
    st.store_name AS tienda,
    st.location AS ubicacion,
    COUNT(*) AS pedidos,
    ROUND(SUM(s.quantity * s.price), 2) AS ingresos
FROM sales_uuid s
JOIN stores_uuid st ON s.store_id = st.store_id
GROUP BY tienda, ubicacion
ORDER BY ingresos DESC;
""".strip(),
    "Primeras ventas": "SELECT *\nFROM sales_uuid\nLIMIT 20;",
    "Catálogo": "SELECT *\nFROM products_uuid\nORDER BY category;",
}


def ejecutar_consulta(sql: str) -> pd.DataFrame:
    """Ejecuta una consulta SQL fija del dashboard y devuelve un DataFrame."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        return pd.read_sql_query(sql, conn)


def obtener_esquema() -> dict[str, list[tuple[str, str]]]:
    """Devuelve las tablas y vistas de la base de datos con sus columnas y tipos."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        tablas = [
            fila[0]
            for fila in conn.execute(
                "SELECT name, type FROM sqlite_master "
                "WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' "
                "ORDER BY type, name"
            )
        ]
        return {
            tabla: [
                (col[1], col[2] or "—")
                for col in conn.execute(f'PRAGMA table_info("{tabla}")')
            ]
            for tabla in tablas
        }


# ---------------------------------------------------------------------------
# Consola de consultas: solo se permiten sentencias SELECT
# ---------------------------------------------------------------------------


class ConsultaNoPermitida(ValueError):
    """La consulta del usuario no es una única sentencia SELECT."""


# Palabras que nunca pueden aparecer en una consulta de solo lectura
PALABRAS_PROHIBIDAS = (
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE",
    "ATTACH", "DETACH", "PRAGMA", "VACUUM", "REINDEX", "ANALYZE",
    "GRANT", "REVOKE", "BEGIN", "COMMIT", "ROLLBACK", "SAVEPOINT", "UPSERT",
)
_RE_PROHIBIDAS = re.compile(
    r"\b(" + "|".join(PALABRAS_PROHIBIDAS) + r")\b|\bREPLACE\s+INTO\b",
    re.IGNORECASE,
)

# Cadenas, identificadores entre comillas y comentarios. Se eliminan antes de
# analizar la consulta para que, por ejemplo, WHERE nombre = 'delete' no se
# confunda con un DELETE.
_RE_LITERALES_Y_COMENTARIOS = re.compile(
    r"'(?:[^']|'')*'"          # 'cadena'
    r'|"(?:[^"]|"")*"'         # "identificador"
    r"|\[[^\]]*\]"             # [identificador]
    r"|`[^`]*`"                # `identificador`
    r"|--[^\n]*"               # -- comentario de línea
    r"|/\*.*?(?:\*/|$)",       # /* comentario de bloque */
    re.DOTALL,
)

MAX_FILAS = 1000
TIEMPO_MAXIMO_S = 5


def validar_select(sql: str) -> str:
    """Comprueba que el texto es una única sentencia SELECT.

    Devuelve la consulta lista para ejecutar o lanza ConsultaNoPermitida
    explicando el motivo.
    """
    limpio = _RE_LITERALES_Y_COMENTARIOS.sub(" ", sql).strip()
    limpio = limpio.rstrip(";").strip()

    if not limpio:
        raise ConsultaNoPermitida("Escribe una consulta antes de ejecutarla.")
    if ";" in limpio:
        raise ConsultaNoPermitida("Solo se puede ejecutar una sentencia cada vez.")

    primera = limpio.split(None, 1)[0].upper()
    if primera not in ("SELECT", "WITH"):
        raise ConsultaNoPermitida(
            f"Solo se permiten consultas SELECT (la consulta empieza por «{primera}»)."
        )

    prohibida = _RE_PROHIBIDAS.search(limpio)
    if prohibida:
        palabra = " ".join(prohibida.group(0).upper().split())
        raise ConsultaNoPermitida(
            f"La consulta contiene «{palabra}», que no está permitido: solo se puede leer."
        )

    return sql.strip()


# Acciones que SQLite puede pedir al ejecutar una consulta de solo lectura.
# Cualquier otra (escribir, crear, pragmas...) se deniega.
_ACCIONES_PERMITIDAS = {
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
    getattr(sqlite3, "SQLITE_RECURSIVE", 33),  # CTE recursivas (WITH RECURSIVE)
}


def _autorizador_solo_lectura(accion: int, *_args) -> int:
    return sqlite3.SQLITE_OK if accion in _ACCIONES_PERMITIDAS else sqlite3.SQLITE_DENY


def _nombres_unicos(columnas: list[str]) -> list[str]:
    """Renombra columnas repetidas (p. ej. SELECT * con JOIN) para poder mostrarlas."""
    vistas: dict[str, int] = {}
    resultado = []
    for col in columnas:
        if col in vistas:
            vistas[col] += 1
            resultado.append(f"{col}_{vistas[col]}")
        else:
            vistas[col] = 0
            resultado.append(col)
    return resultado


def ejecutar_consulta_usuario(
    sql: str, max_filas: int = MAX_FILAS, tiempo_maximo_s: float = TIEMPO_MAXIMO_S
) -> tuple[pd.DataFrame, bool]:
    """Ejecuta una consulta escrita por el usuario con varias capas de protección.

    1. validar_select: rechaza todo lo que no sea una única sentencia SELECT.
    2. La base de datos se abre en modo solo lectura (mode=ro) y con
       PRAGMA query_only, así que SQLite rechaza cualquier escritura.
    3. Un autorizador deniega cualquier acción que no sea leer.
    4. Las consultas que tardan demasiado se interrumpen y el resultado se
       limita a max_filas filas.

    Devuelve el DataFrame y si el resultado se ha recortado.
    """
    consulta = validar_select(sql)
    uri = DB_PATH.as_uri() + "?mode=ro"

    with closing(sqlite3.connect(uri, uri=True)) as conn:
        conn.execute("PRAGMA query_only = ON")
        conn.set_authorizer(_autorizador_solo_lectura)

        inicio = time.monotonic()
        conn.set_progress_handler(
            lambda: 1 if time.monotonic() - inicio > tiempo_maximo_s else 0, 10_000
        )

        try:
            cursor = conn.execute(consulta)
            columnas = [d[0] for d in cursor.description or []]
            filas = cursor.fetchmany(max_filas + 1)
        except sqlite3.DatabaseError as error:
            if "interrupted" in str(error):
                raise sqlite3.OperationalError(
                    f"La consulta se ha cancelado por tardar más de {tiempo_maximo_s:g} s."
                ) from error
            if "not authorized" in str(error):
                raise ConsultaNoPermitida(
                    "La consulta intenta hacer algo distinto de leer datos."
                ) from error
            raise

    recortado = len(filas) > max_filas
    df = pd.DataFrame(filas[:max_filas], columns=_nombres_unicos(columnas))
    return df, recortado
