import sqlite3

import streamlit as st

DB_PATH = "datos/test.db"

st.title("Dashboard de ventas")

with sqlite3.connect(DB_PATH) as conn:
    total = conn.execute("SELECT COUNT(*) FROM sales_uuid").fetchone()[0]

st.write(f"Conexión correcta con la base de datos: {total} ventas registradas.")
