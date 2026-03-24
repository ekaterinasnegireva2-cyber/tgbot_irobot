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

## Notes

- This is MVP logic with simple score-based recommendation.
- You can customize models and scoring in `models.py`.
