# efimov_tgbot_llm

Двухсервисная система LLM-консультаций:

- `auth_service` выпускает JWT, хранит пользователей и даёт Swagger на `http://0.0.0.0:8000/docs#/`.
- `bot_service` принимает JWT от пользователя в Telegram, валидирует токен локально, публикует задачи в RabbitMQ через Celery и получает ответы от OpenRouter.

## Архитектура

### Auth Service

- `app/main.py` собирает FastAPI-приложение и `/health`.
- `app/core` содержит настройки, JWT и HTTP-ошибки.
- `app/db` содержит SQLAlchemy base, session и модель `User`.
- `app/repositories` инкапсулирует доступ к данным.
- `app/usecases` содержит логику регистрации, логина и получения профиля.
- `app/api/routes/auth.py` реализует `POST /auth/register`, `POST /auth/login`, `GET /auth/me`.

### Bot Service

- `app/main.py` поднимает FastAPI `/health`.
- `app/core/jwt.py` только валидирует токен, не выпускает его.
- `app/infra/redis.py` даёт единый Redis-клиент.
- `app/infra/celery_app.py` настраивает Celery с RabbitMQ broker и Redis backend.
- `app/bot/handlers.py` реализует `/token <jwt>` и обработку обычного текста.
- `app/tasks/llm_tasks.py` обрабатывает фоновый LLM-запрос и отправляет ответ пользователю.
- `app/services/openrouter_client.py` изолирует HTTP-интеграцию с OpenRouter.

## Установка и запуск через uv

### Auth Service

1. Перейти в сервис:

```bash
cd auth_service
```

2. Создать виртуальное окружение:

```bash
uv venv
```

3. Активировать окружение:

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

4. Установить зависимости:

```bash
uv pip compile pyproject.toml -o requirements.txt
uv pip install -r requirements.txt
```

5. Создать `.env`:

```bash
cp .env.example .env
```

6. Запустить сервер:

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

После запуска:

- Swagger UI: `http://127.0.0.1:8000/docs`

### Bot Service

1. Перейти в сервис:

```bash
cd bot_service
```

2. Создать виртуальное окружение:

```bash
uv venv
```

3. Активировать окружение:

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

4. Установить зависимости:

```bash
uv pip compile pyproject.toml -o requirements.txt
uv pip install -r requirements.txt
```

5. Создать `.env`:

```bash
cp .env.example .env
```

6. Запустить FastAPI health API:

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

7. Запустить Celery worker:

```bash
uv run celery -A app.infra.celery_app:celery_app worker --loglevel=info
```

8. Запустить Telegram polling:

```bash
uv run python run_bot.py
```

## Запуск через Docker Compose

```bash
docker compose up --build
```

После старта будут доступны:

- Swagger Auth Service: `http://localhost:8000/docs#/`
- Health Bot API: `http://localhost:8001/health`
- RabbitMQ UI: `http://localhost:15672` (`guest` / `guest`)

## Переменные окружения

Шаблоны окружения:

- `auth_service/.env.example`
- `bot_service/.env.example`

## Пользовательский сценарий

1. Зарегистрировать пользователя в Auth Service.
2. Выполнить логин в Swagger и получить JWT.
3. Отправить боту `/token <jwt>`.
4. Отправить обычное сообщение боту.
5. Хэндлер проверит JWT из Redis, отправит задачу в RabbitMQ, Celery вызовет OpenRouter и отправит ответ в Telegram.

## Тесты

Auth Service:

```bash
cd auth_service

uv run pytest
```

Bot Service:

```bash
cd bot_service

uv run pytest
```

Покрыты сценарии:

- unit-тесты хеширования паролей и JWT в `auth_service`
- интеграционный HTTP-flow регистрации, логина и `/auth/me`
- unit-тесты JWT-проверки в `bot_service`
- мок-тесты aiogram handlers с `fakeredis` и `pytest-mock`
- интеграционный тест OpenRouter клиента через `respx`

## Скриншоты для сдачи

### Swagger Auth Service: регистрация

![Swagger registration](docs/screenshots/registration.png)

### Swagger Auth Service: логин

![Swagger login](docs/screenshots/login.png)

### Swagger Auth Service: авторизация

![Swagger authorization](docs/screenshots/authorization.png)

### Swagger Auth Service: `/auth/me`

![Swagger get me](docs/screenshots/get_me.png)

### Telegram-бот: приём токена и ответ LLM

![Telegram bot](docs/screenshots/bot.png)

### RabbitMQ Management UI

![RabbitMQ overview](docs/screenshots/rabbitmq.png)

### Celery worker logs

![Celery logs](docs/screenshots/celery.png)

### Docker Compose runtime

![Docker compose](docs/screenshots/docker.png)

### Тесты Auth Service

![Auth tests](docs/screenshots/auth_tests.png)

### Тесты Bot Service

![Bot tests](docs/screenshots/bot_tests.png)
