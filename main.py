import plotly.express as px
import streamlit as st

from consultas import SQL_CATEGORIAS, SQL_FECHAS, SQL_ULTIMO_MES, ejecutar_consulta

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
st.write("Unidades vendidas de cada producto en cada día del último mes con datos.")

df_mes = ejecutar_consulta(SQL_ULTIMO_MES)

if df_mes.empty:
    st.warning("No hay ventas con fecha para mostrar.")
else:
    mes = df_mes["dia"].min()[:7]
    st.caption(f"Último mes con datos: **{mes}** (calculado automáticamente con MAX de la fecha).")

    fig_mes = px.bar(
        df_mes,
        x="dia",
        y="cantidad_total",
        color="producto",
        text="cantidad_total",
        labels={
            "dia": "Día",
            "cantidad_total": "Unidades vendidas",
            "producto": "Producto",
        },
        title=f"Unidades vendidas por producto y día ({mes})",
    )
    fig_mes.update_xaxes(type="category", categoryorder="category ascending")
    st.plotly_chart(fig_mes, width="stretch")

st.info(
    "Nota sobre los datos: la fecha más reciente (29/01/2026) corresponde a una "
    "única venta, duplicada de otra con fecha nula. Por eso el último mes "
    "contiene muy pocos registros."
)

st.subheader("Consulta SQL utilizada")
st.code(SQL_ULTIMO_MES, language="sql")

st.header("3. Ventas por categoría de producto")
st.write(
    "Reparto de las unidades vendidas por categoría desde que hay histórico, "
    "incluyendo los pedidos con fecha nula."
)

df_categorias = ejecutar_consulta(SQL_CATEGORIAS)

fig_categorias = px.pie(
    df_categorias,
    names="categoria",
    values="unidades_vendidas",
    color="categoria",
    color_discrete_map={"Sin categoría": "#616161"},
    color_discrete_sequence=px.colors.qualitative.Set3,
    title="Unidades vendidas por categoría de producto",
    labels={"categoria": "Categoría", "unidades_vendidas": "Unidades vendidas"},
)
fig_categorias.update_traces(
    sort=False,
    textposition="inside",
    textinfo="percent",
    marker_line_color="white",
    marker_line_width=1.5,
)
fig_categorias.update_layout(legend_title_text="Categoría")
st.plotly_chart(fig_categorias, width="stretch")

st.caption(
    "«Sin categoría» agrupa las ventas cuyo producto no existe en el catálogo de productos."
)

st.subheader("Consulta SQL utilizada")
st.code(SQL_CATEGORIAS, language="sql")
