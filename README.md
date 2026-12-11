# 📊 Dashboard de ventas

Práctica del primer trimestre de **Big Data Aplicado**, realizada por **Víctor Pereira Rigal**.

Aplicación web hecha con [Streamlit](https://streamlit.io) que muestra, en una sola página, los datos más importantes de las ventas de una tienda de forma clara y visual.

## Índice

- [Project Description](#project-description)
- [How to install](#how-to-install)
- [How to execute](#how-to-execute)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Notas sobre los datos](#notas-sobre-los-datos)

## Project Description

El dashboard lee una base de datos SQLite (`datos/test.db`) y muestra tres gráficas. Debajo de cada una aparece la consulta SQL que se ha utilizado para obtenerla.

| # | Gráfica | Qué muestra |
|---|---------|-------------|
| 1 | Barras | Número de pedidos con la fecha a nulo frente a los que la tienen informada |
| 2 | Barras apiladas | Unidades vendidas de cada producto en cada día del último mes con datos |
| 3 | Tarta | Reparto de las unidades vendidas por categoría de producto en todo el histórico (incluidas las fechas nulas) |

**Tecnologías:** Python 3.14, [uv](https://docs.astral.sh/uv/), Streamlit, pandas, Plotly y SQLite.

## How to install

Necesitas [Git](https://git-scm.com) y **una** de estas dos herramientas:

- [`uv`](https://docs.astral.sh/uv/getting-started/installation/), para ejecutarlo directamente.
- [`podman`](https://podman.io/docs/installation), para ejecutarlo en un contenedor.

```bash
# 1. Clonar el repositorio
git clone https://github.com/Rotciv1210/vpr_PracticaPrimerTrimestre.git
cd vpr_PracticaPrimerTrimestre
```

Si no tienes `uv`, se instala con:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

`uv` descarga solo la versión de Python necesaria (3.14) y las dependencias fijadas en `uv.lock` la primera vez que se ejecuta el proyecto, así que no hay que instalar nada más.

## How to execute

### Opción A: con `uv`

```bash
uv run streamlit run main.py
```

Abre <http://localhost:8501> en el navegador. Para detenerlo, pulsa `Ctrl+C` en la terminal.

### Opción B: con Podman

```bash
# Construir la imagen
podman build -t vpr-dashboard .

# Ejecutar el contenedor
podman run --rm -p 8501:8501 vpr-dashboard
```

Abre <http://127.0.0.1:8501> en el navegador. Para detenerlo, pulsa `Ctrl+C` en la terminal.

> **Nota:** si `http://localhost:8501` no responde (error `ERR_EMPTY_RESPONSE`), usa la dirección `127.0.0.1` en lugar de `localhost`. Puede ocurrir porque `localhost` se resuelve por IPv6 y Podman reenvía el puerto solo por IPv4.
> Si aun así no conecta, ejecuta el contenedor con la red del equipo: `podman run --rm --network=host vpr-dashboard`.

## Estructura del proyecto

```
.
├── main.py            # Página de Streamlit con las tres gráficas
├── consultas.py       # Consultas SQL y función para ejecutarlas
├── datos/
│   └── test.db        # Base de datos SQLite con las ventas
├── Dockerfile         # Imagen para ejecutar el proyecto con Podman
├── .dockerignore      # Ficheros que no se copian a la imagen
├── pyproject.toml     # Dependencias del proyecto
├── uv.lock            # Versiones exactas de las dependencias
└── README.md
```

## Notas sobre los datos

- **Fechas nulas:** más de la mitad de los pedidos no tienen fecha, por eso la primera gráfica los contabiliza aparte. Las gráficas que dependen de la fecha (la 2) solo usan los pedidos que sí la tienen.
- **Último mes:** se calcula automáticamente en SQL a partir de la fecha máxima. En estos datos corresponde a enero de 2026 y contiene una única venta, que además duplica el identificador de otra con fecha nula.
- **Productos sin catálogo:** algunas ventas apuntan a productos que no existen en la tabla de productos. En la tarta se agrupan como «Sin categoría» para no perder esas unidades.

## Autor

**Víctor Pereira Rigal**: práctica del primer trimestre, Big Data Aplicado.
