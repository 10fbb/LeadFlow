# LeadFlow

Portfolio project: a Telegram lead-capture bot, REST API and lightweight CRM dashboard in one Python application.

![LeadFlow manager dashboard](docs/screenshots/admin.png)

More screenshots: [landing page](docs/screenshots/landing.png) · [OpenAPI documentation](docs/screenshots/api-docs.png)

Telegram bot flow: [start](docs/screenshots/bot-start.png) · [questionnaire](docs/screenshots/bot-form.png) · [completed lead](docs/screenshots/bot-complete.png)

## Features

- Telegram questionnaire built with aiogram FSM;
- contact sharing and manager notifications;
- public website lead form;
- FastAPI REST API with automatic OpenAPI documentation;
- protected manager dashboard;
- lead statuses: new, in progress, won and lost;
- SQLite storage with transactions and indexes;
- Docker Compose deployment for the web app and bot;
- automated API and web tests.

## Stack

Python 3.12, FastAPI, aiogram 3, Pydantic Settings, SQLite, Jinja2, Docker, pytest.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
python -m app.seed_demo
uvicorn app.main:app --reload
```

Open:

- landing page: <http://127.0.0.1:8000/>
- manager dashboard: <http://127.0.0.1:8000/admin>
- API documentation: <http://127.0.0.1:8000/docs>

The demo credentials are read from `.env`. Never use the example password in production.

## Telegram bot

Create a bot through BotFather, put the token into `TELEGRAM_BOT_TOKEN` and optionally set `MANAGER_CHAT_ID`. Then run:

```bash
python -m app.bot
```

The bot asks for a name, phone, requested service and comment, saves the lead and optionally sends a notification to the manager.

## Tests

```bash
python -m pytest -q
```

## Docker

```bash
docker compose up --build
```

The public repository must not contain `.env`, the SQLite database, real Telegram tokens or customer data.
