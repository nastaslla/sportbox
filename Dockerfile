FROM python:3.12.7-alpine3.20 AS builder

ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1

RUN apk add --no-cache build-base libffi-dev gettext

COPY --from=ghcr.io/astral-sh/uv:alpine3.20 /usr/local/bin/uv /usr/local/bin/

WORKDIR /app

RUN --mount=type=cache,target=/g-root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --no-install-project --no-editable --no-dev


ADD . /app

RUN --mount=type=cache,target=/g-root/.cache/uv \
    uv sync --no-editable --no-dev

RUN /app/.venv/bin/python manage.py compilemessages && \
    /app/.venv/bin/python manage.py compilescss && \
    /app/.venv/bin/python manage.py collectstatic --noinput


FROM python:3.12.7-alpine3.20 AS final

WORKDIR /code

COPY --from=builder --chown=app:app /app /code
