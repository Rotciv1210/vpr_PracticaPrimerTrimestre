import sqlite3

import streamlit as st

DB_PATH = "datos/test.db"

st.title("Dashboard de ventas")

with sqlite3.connect(DB_PATH) as conn:
    total = conn.execute("SELECT COUNT(*) FROM sales_uuid").fetchone()[0]

st.write(f"Conexión correcta con la base de datos: {total} ventas registradas.")
import streamlit as st

AUTOR = "Víctor Pereira Rigal"

st.set_page_config(page_title="Dashboard de ventas", page_icon="📊", layout="wide")

st.title(f"📊 Dashboard de ventas · {AUTOR}")
st.caption("Práctica del primer trimestre · Big Data Aplicado")

st.header("1. Calidad de los datos: fechas de los pedidos")
st.info("Gráfica pendiente de implementar.")

st.header("2. Ventas por producto en el último mes")
st.info("Gráfica pendiente de implementar.")

st.header("3. Ventas por categoría de producto")
st.info("Gráfica pendiente de implementar.")
