import sqlite3
import time

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from consultas import (
    EJEMPLOS,
    MAX_FILAS,
    SQL_CATEGORIAS,
    SQL_FECHAS,
    SQL_KPIS,
    SQL_ULTIMO_MES,
    ConsultaNoPermitida,
    ejecutar_consulta,
    ejecutar_consulta_usuario,
    obtener_esquema,
)

AUTOR = "Víctor Pereira Rigal"

# Paleta común para todas las gráficas
VERDE = "#0E7C66"
AZUL = "#2E86AB"
NARANJA = "#E4572E"
GRIS = "#8A8F98"
PALETA = [VERDE, AZUL, "#F2A541", NARANJA, "#7B6D8D", "#3D9970", "#C05746", "#6C8EAD",
          "#B5838D", "#4A6C6F", "#D9A441", "#5C7AEA"]

st.set_page_config(page_title="Dashboard de ventas", page_icon="📊", layout="wide")

# ---------------------------------------------------------------------------
# Estilos
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    .block-container {{ padding-top: 3.5rem; padding-bottom: 4rem; max-width: 1200px; }}

    .hero {{
        background: linear-gradient(120deg, #0B5D4D 0%, {VERDE} 55%, #2E86AB 100%);
        color: #fff; border-radius: 18px; padding: 2rem 2.25rem; margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(14, 124, 102, .18);
    }}
    .hero h1 {{ color: #fff; font-size: 2.1rem; margin: 0 0 .35rem 0; padding: 0; }}
    .hero p {{ margin: 0; opacity: .88; font-size: 1.02rem; }}
    .hero .etiqueta {{
        display: inline-block; background: rgba(255,255,255,.16); border-radius: 999px;
        padding: .2rem .75rem; font-size: .8rem; letter-spacing: .04em;
        text-transform: uppercase; margin-bottom: .8rem;
    }}

    [data-testid="stMetric"] {{
        background: #fff; border: 1px solid #E3E0D7; border-radius: 14px;
        padding: 1rem 1.2rem; box-shadow: 0 1px 2px rgba(0,0,0,.04);
    }}
    [data-testid="stMetricLabel"] p {{ color: #5B616B; font-size: .85rem; }}
    [data-testid="stMetricValue"] {{ font-weight: 700; }}

    .seccion {{ display: flex; align-items: center; gap: .75rem; margin: 2.2rem 0 .3rem 0; }}
    .seccion .num {{
        background: {VERDE}; color: #fff; border-radius: 10px; width: 2.1rem; height: 2.1rem;
        display: flex; align-items: center; justify-content: center; font-weight: 700;
        flex-shrink: 0;
    }}
    .seccion h2 {{ margin: 0; padding: 0; font-size: 1.45rem; }}
    .subtitulo {{ color: #5B616B; margin: 0 0 1rem 0; }}

    .stTextArea textarea {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: .92rem; background: #1E2329; color: #E6E6E6; border-radius: 10px;
    }}
    .stTextArea textarea::placeholder {{ color: #8A8F98; }}

    .pie {{ color: #8A8F98; font-size: .85rem; text-align: center; margin-top: 3rem; }}
    </style>
    """,
    unsafe_allow_html=True,
)


def titulo_seccion(numero: str, titulo: str, subtitulo: str, ancla: str) -> None:
    st.markdown(
        f'<div class="seccion" id="{ancla}"><div class="num">{numero}</div>'
        f"<h2>{titulo}</h2></div><p class='subtitulo'>{subtitulo}</p>",
        unsafe_allow_html=True,
    )


def estilizar(fig: go.Figure, alto: int = 420) -> go.Figure:
    """Aplica el mismo aspecto a todas las gráficas."""
    fig.update_layout(
        template="plotly_white",
        height=alto,
        margin=dict(l=10, r=10, t=50, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", size=13, color="#1F2328"),
        title=dict(font=dict(size=16), x=0, xanchor="left"),
        hoverlabel=dict(bgcolor="#fff", font_size=13),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E9E6DE")
    return fig


def mostrar_sql(sql: str) -> None:
    with st.expander("Ver consulta SQL utilizada"):
        st.code(sql, language="sql")


@st.cache_data
def cargar(sql: str):
    return ejecutar_consulta(sql)


@st.cache_data
def cargar_esquema():
    return obtener_esquema()


# ---------------------------------------------------------------------------
# Barra lateral: índice y esquema de la base de datos
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 📊 Dashboard de ventas")
    st.caption(f"{AUTOR} · Big Data Aplicado")
    st.markdown(
        "**Índice**\n\n"
        "1. [Calidad de las fechas](#fechas)\n"
        "2. [Ventas del último mes](#ultimo-mes)\n"
        "3. [Ventas por categoría](#categorias)\n"
        "4. [Consulta tus datos](#consola)"
    )
    st.divider()
    st.markdown("**Tablas y vistas**")
    for tabla, columnas in cargar_esquema().items():
        with st.expander(f"🗂️ {tabla}"):
            st.markdown("\n".join(f"- `{col}` · {tipo}" for col, tipo in columnas))

# ---------------------------------------------------------------------------
# Cabecera e indicadores
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="hero">
        <span class="etiqueta">Práctica del primer trimestre · Big Data Aplicado</span>
        <h1>Dashboard de ventas</h1>
        <p>Calidad de los datos, evolución reciente y reparto por categorías · {AUTOR}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

kpis = cargar(SQL_KPIS).iloc[0]
total = int(kpis["total_pedidos"])
nulos = int(kpis["pedidos_fecha_nula"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Pedidos", f"{total:,}".replace(",", "."))
c2.metric("Unidades vendidas", f"{int(kpis['unidades_vendidas']):,}".replace(",", "."))
c3.metric(
    "Ingresos",
    f"{kpis['ingresos']:,.2f} €".replace(",", "X").replace(".", ",").replace("X", "."),
)
c4.metric(
    "Pedidos sin fecha",
    f"{nulos / total:.0%}" if total else "—",
    help=f"{nulos} de {total} pedidos tienen la fecha a nulo.",
)

# ---------------------------------------------------------------------------
# 1. Fechas
# ---------------------------------------------------------------------------
titulo_seccion(
    "1",
    "Calidad de los datos: fechas de los pedidos",
    "¿Cuántos pedidos tienen la fecha informada y cuántos la tienen a nulo?",
    "fechas",
)

df_fechas = cargar(SQL_FECHAS)

with st.container(border=True):
    fig_fechas = px.bar(
        df_fechas,
        x="estado_fecha",
        y="num_pedidos",
        color="estado_fecha",
        color_discrete_map={"Fecha válida": VERDE, "Fecha nula": NARANJA},
        text="num_pedidos",
        labels={"estado_fecha": "Estado de la fecha", "num_pedidos": "Número de pedidos"},
        title="Pedidos según el estado de su fecha",
    )
    fig_fechas.update_traces(textposition="outside", marker_line_width=0, width=0.5)
    fig_fechas.update_layout(
        showlegend=False, yaxis_range=[0, df_fechas["num_pedidos"].max() * 1.18]
    )
    st.plotly_chart(estilizar(fig_fechas), width="stretch")
    mostrar_sql(SQL_FECHAS)

# ---------------------------------------------------------------------------
# 2. Último mes
# ---------------------------------------------------------------------------
titulo_seccion(
    "2",
    "Ventas por producto en el último mes",
    "Unidades vendidas de cada producto en cada día del último mes con datos.",
    "ultimo-mes",
)

df_mes = cargar(SQL_ULTIMO_MES)

with st.container(border=True):
    if df_mes.empty:
        st.warning("No hay ventas con fecha para mostrar.")
    else:
        mes = df_mes["dia"].min()[:7]
        st.caption(
            f"Último mes con datos: **{mes}** (calculado automáticamente con MAX de la fecha)."
        )
        fig_mes = px.bar(
            df_mes,
            x="dia",
            y="cantidad_total",
            color="producto",
            text="cantidad_total",
            color_discrete_sequence=PALETA,
            labels={"dia": "Día", "cantidad_total": "Unidades vendidas", "producto": "Producto"},
            title=f"Unidades vendidas por producto y día ({mes})",
        )
        fig_mes.update_xaxes(type="category", categoryorder="category ascending")
        fig_mes.update_traces(marker_line_width=0)
        # Con pocos días las barras quedan demasiado anchas: se dejan más finas
        fig_mes.update_layout(bargap=0.6 if df_mes["dia"].nunique() <= 3 else 0.2)
        st.plotly_chart(estilizar(fig_mes), width="stretch")

    st.info(
        "Nota sobre los datos: la fecha más reciente (29/01/2026) corresponde a una "
        "única venta, duplicada de otra con fecha nula. Por eso el último mes "
        "contiene muy pocos registros.",
        icon="ℹ️",
    )
    mostrar_sql(SQL_ULTIMO_MES)

# ---------------------------------------------------------------------------
# 3. Categorías
# ---------------------------------------------------------------------------
titulo_seccion(
    "3",
    "Ventas por categoría de producto",
    "Reparto de las unidades vendidas por categoría desde que hay histórico, "
    "incluyendo los pedidos con fecha nula.",
    "categorias",
)

df_categorias = cargar(SQL_CATEGORIAS)

with st.container(border=True):
    col_graf, col_tabla = st.columns([3, 2], vertical_alignment="center")
    with col_graf:
        fig_categorias = px.pie(
            df_categorias,
            names="categoria",
            values="unidades_vendidas",
            color="categoria",
            color_discrete_map={"Sin categoría": GRIS},
            color_discrete_sequence=PALETA,
            hole=0.55,
            title="Unidades vendidas por categoría de producto",
            labels={"categoria": "Categoría", "unidades_vendidas": "Unidades vendidas"},
        )
        fig_categorias.update_traces(
            sort=False,
            textposition="inside",
            textinfo="percent",
            marker_line_color="white",
            marker_line_width=2,
        )
        fig_categorias.update_layout(legend_title_text="Categoría")
        fig_categorias.add_annotation(
            text=f"<b>{int(df_categorias['unidades_vendidas'].sum())}</b><br>unidades",
            showarrow=False,
            font=dict(size=15),
        )
        st.plotly_chart(estilizar(fig_categorias, alto=440), width="stretch")
    with col_tabla:
        st.dataframe(
            df_categorias,
            hide_index=True,
            width="stretch",
            column_config={
                "categoria": st.column_config.TextColumn("Categoría"),
                "unidades_vendidas": st.column_config.ProgressColumn(
                    "Unidades",
                    format="%d",
                    min_value=0,
                    max_value=int(df_categorias["unidades_vendidas"].max()),
                ),
            },
        )

    st.caption(
        "«Sin categoría» agrupa las ventas cuyo producto no existe en el catálogo de productos."
    )
    mostrar_sql(SQL_CATEGORIAS)

# ---------------------------------------------------------------------------
# 4. Consola de consultas (solo SELECT)
# ---------------------------------------------------------------------------
titulo_seccion(
    "4",
    "Consulta tus datos",
    "Escribe tu propia consulta SQL. Solo se permiten consultas de lectura (SELECT): "
    "INSERT, UPDATE, DELETE, DROP y similares se rechazan.",
    "consola",
)

if "sql_usuario" not in st.session_state:
    st.session_state["sql_usuario"] = EJEMPLOS["Top 10 productos"]


def cargar_ejemplo(nombre: str) -> None:
    st.session_state["sql_usuario"] = EJEMPLOS[nombre]
    st.session_state.pop("resultado", None)


with st.container(border=True):
    st.caption("Ejemplos para empezar:")
    cols = st.columns(len(EJEMPLOS))
    for col, nombre in zip(cols, EJEMPLOS):
        col.button(nombre, on_click=cargar_ejemplo, args=(nombre,), width="stretch")

    with st.form("consola_sql", border=False):
        st.text_area(
            "Consulta SQL",
            key="sql_usuario",
            height=200,
            placeholder="SELECT * FROM sales_uuid LIMIT 10;",
            label_visibility="collapsed",
        )
        ejecutar = st.form_submit_button("▶ Ejecutar consulta", type="primary")

    if ejecutar:
        inicio = time.perf_counter()
        try:
            df_res, recortado = ejecutar_consulta_usuario(st.session_state["sql_usuario"])
            st.session_state["resultado"] = {
                "df": df_res,
                "recortado": recortado,
                "ms": (time.perf_counter() - inicio) * 1000,
            }
        except ConsultaNoPermitida as error:
            st.session_state.pop("resultado", None)
            st.error(f"🚫 Consulta no permitida: {error}")
        except sqlite3.Error as error:
            st.session_state.pop("resultado", None)
            st.error(f"⚠️ Error en la consulta: {error}")

    resultado = st.session_state.get("resultado")
    if resultado:
        df_res = resultado["df"]
        m1, m2, m3 = st.columns(3)
        m1.metric("Filas", len(df_res))
        m2.metric("Columnas", len(df_res.columns))
        m3.metric("Tiempo", f"{resultado['ms']:.0f} ms")

        if resultado["recortado"]:
            st.warning(f"Se muestran solo las primeras {MAX_FILAS} filas.")

        if df_res.empty:
            st.info("La consulta no ha devuelto ninguna fila.")
        else:
            st.dataframe(df_res, hide_index=True, width="stretch")
            st.download_button(
                "⬇ Descargar CSV",
                df_res.to_csv(index=False).encode("utf-8"),
                file_name="resultado_consulta.csv",
                mime="text/csv",
            )

st.markdown(
    f"<p class='pie'>Hecho con Streamlit, pandas, Plotly y SQLite · {AUTOR}</p>",
    unsafe_allow_html=True,
)
