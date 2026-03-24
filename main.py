import asyncio
from dataclasses import dataclass
import logging
import sys

from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from config import load_settings
from models import ROBOTS, RobotModel

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

AREA, PETS, MOPPING, BUDGET, CONTACT = range(5)


@dataclass
class QuizAnswers:
    large_area: bool
    pets: bool
    mopping: bool
    budget: str


def pick_robot(answers: QuizAnswers) -> RobotModel:
    def score(robot: RobotModel) -> int:
        total = 0
        if answers.large_area:
            total += robot.score_large_area
        if answers.pets:
            total += robot.score_pets
        if answers.mopping:
            total += robot.score_mopping
        if answers.budget == "mid":
            total += robot.score_budget_mid
        if answers.budget == "high":
            total += robot.score_budget_high
        return total

    sorted_models = sorted(ROBOTS, key=score, reverse=True)
    return sorted_models[0]


def yes_no_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([["Да", "Нет"]], resize_keyboard=True, one_time_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Здравствуйте! Помогу подобрать робот-пылесос iRobot под вашу квартиру.\n\n"
        "Площадь дома больше 70 м²?",
        reply_markup=yes_no_keyboard(),
    )
    return AREA


def parse_yes_no(text: str) -> bool | None:
    normalized = text.strip().lower()
    if normalized in ("да", "yes"):
        return True
    if normalized in ("нет", "no"):
        return False
    return None


async def ask_pets(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    parsed = parse_yes_no(update.message.text)
    if parsed is None:
        await update.message.reply_text("Нажмите «Да» или «Нет».", reply_markup=yes_no_keyboard())
        return AREA

    context.user_data["large_area"] = parsed
    await update.message.reply_text("Есть ли дома животные?", reply_markup=yes_no_keyboard())
    return PETS


async def ask_mopping(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    parsed = parse_yes_no(update.message.text)
    if parsed is None:
        await update.message.reply_text("Нажмите «Да» или «Нет».", reply_markup=yes_no_keyboard())
        return PETS

    context.user_data["pets"] = parsed
    await update.message.reply_text(
        "Нужна ли влажная уборка (мытьё полов)?",
        reply_markup=yes_no_keyboard(),
    )
    return MOPPING


async def ask_budget(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    parsed = parse_yes_no(update.message.text)
    if parsed is None:
        await update.message.reply_text("Нажмите «Да» или «Нет».", reply_markup=yes_no_keyboard())
        return MOPPING

    context.user_data["mopping"] = parsed
    keyboard = ReplyKeyboardMarkup(
        [["До 1500 BYN"], ["1500–2500 BYN"], ["2500+ BYN"]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await update.message.reply_text("Выберите ориентировочный бюджет:", reply_markup=keyboard)
    return BUDGET


def parse_budget(value: str) -> str | None:
    normalized = (
        value.strip()
        .lower()
        .replace("–", "-")
        .replace("—", "-")
    )
    if normalized == "до 1500 byn":
        return "low"
    if normalized == "1500-2500 byn":
        return "mid"
    if normalized == "2500+ byn":
        return "high"
    return None


async def ask_contact(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    budget = parse_budget(update.message.text)
    if budget is None:
        keyboard = ReplyKeyboardMarkup(
            [["До 1500 BYN"], ["1500–2500 BYN"], ["2500+ BYN"]],
            resize_keyboard=True,
            one_time_keyboard=True,
        )
        await update.message.reply_text("Выберите бюджет кнопкой ниже.", reply_markup=keyboard)
        return BUDGET

    context.user_data["budget"] = budget
    answers = QuizAnswers(
        large_area=context.user_data["large_area"],
        pets=context.user_data["pets"],
        mopping=context.user_data["mopping"],
        budget=context.user_data["budget"],
    )
    recommendation = pick_robot(answers)
    context.user_data["recommendation"] = recommendation.name

    await update.message.reply_text(
        f"Рекомендуемая модель: {recommendation.name}\n"
        f"{recommendation.description}\n\n"
        "Оставьте телефон или @username — менеджер свяжется с вами.",
        reply_markup=ReplyKeyboardRemove(),
    )
    return CONTACT


async def save_lead(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    settings = context.bot_data["settings"]
    customer_contact = update.message.text.strip()
    user = update.effective_user

    lead_text = (
        "Новая заявка (бот iRobot)\n\n"
        f"Имя: {user.full_name}\n"
        f"Username: @{user.username if user.username else 'нет'}\n"
        f"Telegram ID: {user.id}\n"
        f"Контакт: {customer_contact}\n"
        f"Модель: {context.user_data.get('recommendation', 'не указано')}\n"
        f"Больше 70 м²: {context.user_data.get('large_area')}\n"
        f"Животные: {context.user_data.get('pets')}\n"
        f"Влажная уборка: {context.user_data.get('mopping')}\n"
        f"Бюджет: {context.user_data.get('budget')}"
    )

    await context.bot.send_message(chat_id=settings.manager_chat_id, text=lead_text)
    await update.message.reply_text("Спасибо! Менеджер скоро свяжется с вами.")
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Диалог отменён.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END


def _ensure_event_loop() -> None:
    """Python 3.12+ may not create a default loop on the main thread."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        if sys.platform == "win32" and sys.version_info < (3, 14):
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        asyncio.set_event_loop(asyncio.new_event_loop())


def main() -> None:
    _ensure_event_loop()
    settings = load_settings()
    app = Application.builder().token(settings.bot_token).build()
    app.bot_data["settings"] = settings

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            AREA: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_pets)],
            PETS: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_mopping)],
            MOPPING: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_budget)],
            BUDGET: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_contact)],
            CONTACT: [MessageHandler(filters.TEXT & ~filters.COMMAND, save_lead)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    logger.info("Бот запускается...")
    app.run_polling()


if __name__ == "__main__":
    main()
