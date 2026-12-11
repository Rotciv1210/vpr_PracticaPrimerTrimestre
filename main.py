import plotly.express as px
import streamlit as st

from consultas import SQL_FECHAS, ejecutar_consulta

AUTOR = "Víctor Pereira Rigal"

st.set_page_config(page_title="Dashboard de ventas", page_icon="📊", layout="wide")

st.title(f"📊 Dashboard de ventas · {AUTOR}")
st.caption("Práctica del primer trimestre · Big Data Aplicado")

st.header("1. Calidad de los datos: fechas de los pedidos")
st.write("¿Cuántos pedidos tienen la fecha informada y cuántos la tienen a nulo?")

df_fechas = ejecutar_consulta(SQL_FECHAS)

fig_fechas = px.bar(
    df_fechas,
    x="estado_fecha",
    y="num_pedidos",
    color="estado_fecha",
    color_discrete_map={"Fecha válida": "#2E86AB", "Fecha nula": "#E4572E"},
    text="num_pedidos",
    labels={"estado_fecha": "Estado de la fecha", "num_pedidos": "Número de pedidos"},
    title="Pedidos según el estado de su fecha",
)
fig_fechas.update_traces(textposition="outside")
fig_fechas.update_layout(showlegend=False, yaxis_range=[0, df_fechas["num_pedidos"].max() * 1.15])
st.plotly_chart(fig_fechas, width="stretch")

st.subheader("Consulta SQL utilizada")
st.code(SQL_FECHAS, language="sql")

st.header("2. Ventas por producto en el último mes")
st.info("Gráfica pendiente de implementar.")

st.header("3. Ventas por categoría de producto")
st.info("Gráfica pendiente de implementar.")
