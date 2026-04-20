FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_CACHE_DIR=/tmp/uv-cache

WORKDIR /service

RUN pip install --no-cache-dir uv

COPY pyproject.toml ./
RUN uv venv
ENV PATH="/service/.venv/bin:$PATH"
RUN uv pip compile pyproject.toml -o requirements.txt
RUN uv pip install -r requirements.txt

COPY app ./app
COPY run_bot.py ./run_bot.py
COPY .env.example ./.env.example
COPY .env ./.env

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
