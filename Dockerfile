FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim

# Instalar sin dependencias de desarrollo y sin avisos de enlaces
ENV UV_NO_DEV=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1

WORKDIR /app

# 1) Primero solo los ficheros de dependencias: si el código cambia
#    pero las dependencias no, esta capa se reutiliza y la construcción es rápida
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked

# 2) Después, el código y la base de datos
COPY . .

EXPOSE 8501

CMD ["uv", "run", "--no-sync", "streamlit", "run", "main.py", \
     "--server.address=0.0.0.0", \
     "--server.port=8501", \
     "--server.headless=true", \
     "--browser.gatherUsageStats=false"]
