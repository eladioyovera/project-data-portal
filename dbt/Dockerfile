# Proyecto dbt para el entorno local (ADR-0021): construye el DuckDB sintético una vez y termina.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy \
    DBT_PROFILES_DIR=/srv/dbt DBT_DUCKDB_PATH=/data/foncodes_local.duckdb DBT_SEND_ANONYMOUS_USAGE_STATS=false
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv
RUN useradd --create-home --uid 10001 dbt && mkdir -p /data && chown dbt /data
WORKDIR /srv/dbt
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY --chown=dbt . .
# WORKDIR lo crea root: dbt necesita escribir dbt_packages/, target/ y logs/.
RUN chown dbt /srv/dbt
ENV PATH="/srv/dbt/.venv/bin:$PATH"
USER dbt
RUN dbt deps --quiet
# /data es un volumen: el backend lo monta en solo lectura.
CMD ["dbt", "build", "--target", "local", "--quiet"]
