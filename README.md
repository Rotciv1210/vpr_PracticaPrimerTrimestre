#  Dashboard de ventas

Práctica del primer trimestre de **Big Data Aplicado**, realizada por **Víctor Pereira Rigal**.

Aplicación web hecha con [Streamlit](https://streamlit.io) que muestra, en una sola página, los datos más importantes de las ventas de una tienda de forma clara y visual.

## Índice

- [Project Description](#project-description)
- [How to install](#how-to-install)
- [How to execute](#how-to-execute)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Notas sobre los datos](#notas-sobre-los-datos)

## Project Description

El dashboard lee una base de datos SQLite (`datos/test.db`). Arriba muestra cuatro indicadores (pedidos, unidades vendidas, ingresos y porcentaje de pedidos sin fecha) y después tres gráficas. Cada gráfica permite desplegar la consulta SQL que se ha utilizado para obtenerla.

| # | Gráfica | Qué muestra |
|---|---------|-------------|
| 1 | Barras | Número de pedidos con la fecha a nulo frente a los que la tienen informada |
| 2 | Barras apiladas | Unidades vendidas de cada producto en cada día del último mes con datos |
| 3 | Tarta | Reparto de las unidades vendidas por categoría de producto en todo el histórico (incluidas las fechas nulas) |

Al final de la página hay una **consola de consultas** donde puedes escribir tu propia consulta SQL y ver el resultado en una tabla, con la opción de descargarlo en CSV. Hay botones con ejemplos para empezar, y en la barra lateral se ven las tablas y vistas de la base de datos con sus columnas.

La consola **solo permite leer datos (SELECT)**. Para ello tiene varias capas de protección:

1. Se comprueba que el texto es una única sentencia que empieza por `SELECT` o `WITH` y que no contiene palabras como `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, `ATTACH` o `PRAGMA`. Antes se quitan los comentarios y los textos entre comillas, para que una búsqueda como `WHERE nombre = 'delete'` no se rechace por error.
2. La base de datos se abre en modo solo lectura (`mode=ro` y `PRAGMA query_only`), así que SQLite rechazaría cualquier escritura aunque se colara.
3. Un autorizador de SQLite deniega cualquier acción que no sea leer.
4. Las consultas que tardan más de 5 segundos se cancelan y se muestran como máximo 1.000 filas.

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

**1. Construir la imagen** (desde la carpeta del proyecto):

```bash
podman build -t vpr-dashboard .
```

La primera vez tarda un poco más porque descarga la imagen base `ghcr.io/astral-sh/uv:python3.14-trixie-slim` e instala las dependencias.

> **Importante:** la imagen guarda una copia del código del momento en que se construye. Cada vez que cambies algún archivo, vuelve a ejecutar `podman build`; si no, seguirás viendo la versión anterior. Gracias a la caché de capas, solo se rehace lo que ha cambiado.

Para comprobar si la imagen ya existe y cuándo se creó:

```bash
podman images
```

Debe aparecer `localhost/vpr-dashboard` en la lista.

**2. Ejecutar el contenedor:**

```bash
podman run --rm -p 8501:8501 vpr-dashboard
```

- `-p 8501:8501` conecta el puerto 8501 del equipo con el del contenedor.
- `--rm` borra el contenedor al detenerlo, para que no se acumulen.

**3. Abrir la aplicación** en <http://127.0.0.1:8501>. Para detenerla, pulsa `Ctrl+C` en la terminal.

Las direcciones *Network URL* y *External URL* que muestra Streamlit al arrancar son internas del contenedor y no sirven desde el navegador.

#### Problemas frecuentes

| Problema | Solución |
|----------|----------|
| `http://localhost:8501` da `ERR_EMPTY_RESPONSE` | Usa `http://127.0.0.1:8501`. En Windows/WSL, `localhost` puede resolverse por IPv6 y Podman reenvía el puerto solo por IPv4. |
| Tampoco conecta con `127.0.0.1` | Ejecuta el contenedor con la red del equipo: `podman run --rm --network=host vpr-dashboard` |
| El puerto 8501 está ocupado | Cierra la app si la tienes abierta con `uv` o usa otro puerto: `podman run --rm -p 8502:8501 vpr-dashboard` y abre `http://127.0.0.1:8502` |
| Aviso `"/" is not a shared mount` | Es habitual en WSL y no afecta al proyecto. Se puede quitar con `sudo mount --make-rshared /` (hasta reiniciar WSL). |
| No se ven los últimos cambios | Reconstruye la imagen con `podman build -t vpr-dashboard .` |

## Estructura del proyecto

```
.
├── main.py            # Página de Streamlit: indicadores, gráficas y consola SQL
├── consultas.py       # Consultas SQL, validación y ejecución de solo lectura
├── .streamlit/
│   └── config.toml    # Tema visual (colores y tipografía)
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
