# iRobot Lead Bot (MVP)

Telegram bot for:
- quick iRobot model selection quiz;
- sending customer lead to manager chat.

## 1) Create Telegram bot

1. Open [@BotFather](https://t.me/BotFather) in Telegram.
2. Run `/newbot`.
3. Copy bot token.

## 2) Configure environment

In `bot` folder:

1. Copy `.env.example` to `.env`.
2. Fill values:

```env
BOT_TOKEN=your_token
MANAGER_CHAT_ID=123456789
```

How to get `MANAGER_CHAT_ID`:
- open [@userinfobot](https://t.me/userinfobot);
- send any message and copy your numeric Telegram ID.

## 3) Install and run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## 4) Bot flow

- User sends `/start`.
- Bot asks:
  - home area;
  - pets;
  - mopping need;
  - budget.
- Bot recommends a model and asks for contact.
- Bot forwards lead to manager chat.

## Deploy on Railway

Репозиторий: [tgbot_irobot](https://github.com/ekaterinasnegireva2-cyber/tgbot_irobot).

1. В [Railway](https://railway.app) создай проект → **Deploy from GitHub** → выбери этот репозиторий.
2. В сервисе открой **Variables** и добавь:
   - `BOT_TOKEN` — токен из [@BotFather](https://t.me/BotFather);
   - `MANAGER_CHAT_ID` — числовой Telegram ID менеджера (например через [@userinfobot](https://t.me/userinfobot)).
3. Файл `railway.toml` задаёт **start command** `python main.py` и перезапуск при падении. HTTP healthcheck не используется (бот только polling).
4. После деплоя смотри логи: должно быть «Бот запускается…» и запросы к `api.telegram.org` без ошибок.

Локальный `.env` на Railway не нужен — только переменные в панели.

## Notes

- This is MVP logic with simple score-based recommendation.
- You can customize models and scoring in `models.py`.
