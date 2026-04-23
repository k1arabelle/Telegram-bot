import logging
import os

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    Update,
)
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

QUESTION_1, QUESTION_2, QUESTION_3 = range(3)

QUESTIONS = [
    "1) ✨ Що я роблю — і час ніби зупиняється?",
    "2) 🌿 Що я роблю краще за більшість людей навколо мене?",
    "3) 🔥 Що я робив(ла) би, навіть якби мені не платили?",
]

FINAL_MESSAGE = (
    "Дякую за відповіді.\n\n"
    "Мета: не знайти відповідь — а помітити реакцію тіла на кожне питання."
)
CHANNEL_URL = "https://t.me/ikiguides_alla"
RESTART_BUTTON_TEXT = "Пройти заново"
START_BUTTON_TEXT = "Почати"


async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    start_keyboard = ReplyKeyboardMarkup(
        [[START_BUTTON_TEXT]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await update.message.reply_text(
        "Привіт! 🤍\n"
        "Це м'який міні-опрос із 3 питань про тебе.\n"
        "Натисни кнопку нижче, коли будеш готовий(а) почати.",
        reply_markup=start_keyboard,
    )
    context.user_data.clear()
    return ConversationHandler.END


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["answers"] = []
    await update.message.reply_text(
        "Привіт! 🤍\n"
        "Це м'який міні-опрос із 3 питань про тебе.\n"
        "Відповідай вільно, від серця, по одному повідомленню.\n\n"
        "Не шукай «правильну» відповідь — просто відчуй, що відгукується.\n\n"
        f"{QUESTIONS[0]}"
    )
    return QUESTION_1


async def ask_second(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Напиши відповідь текстом, будь ласка ✍️")
        return QUESTION_1

    context.user_data["answers"].append(text)
    await update.message.reply_text(QUESTIONS[1])
    return QUESTION_2


async def ask_third(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Напиши відповідь текстом, будь ласка ✍️")
        return QUESTION_2

    context.user_data["answers"].append(text)
    await update.message.reply_text(QUESTIONS[2])
    return QUESTION_3


async def finish(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Напиши відповідь текстом, будь ласка ✍️")
        return QUESTION_3

    context.user_data["answers"].append(text)

    answers = context.user_data.get("answers", [])
    summary = (
        "Твої відповіді:\n\n"
        f"1) {answers[0] if len(answers) > 0 else '-'}\n\n"
        f"2) {answers[1] if len(answers) > 1 else '-'}\n\n"
        f"3) {answers[2] if len(answers) > 2 else '-'}\n\n"
    )

    final_text = (
        "Готово ✨\n"
        "Дякую тобі за щирість.\n\n"
        "Збережи ці відповіді й повернись до них через кілька днів.\n"
        "Зверни увагу, де було найбільше енергії, тепла і відгуку в тілі.\n\n"
        f"{summary}{FINAL_MESSAGE}"
    )
    await update.message.reply_text(final_text, reply_markup=ReplyKeyboardRemove())
    join_channel_markup = InlineKeyboardMarkup(
        [[InlineKeyboardButton("Перейти в канал ✨", url=CHANNEL_URL)]]
    )
    await update.message.reply_text(
        "Хочеш більше практик та підтримки? Приєднуйся до каналу:",
        reply_markup=join_channel_markup,
    )
    restart_keyboard = ReplyKeyboardMarkup(
        [[RESTART_BUTTON_TEXT]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await update.message.reply_text(
        "Якщо хочеш, можеш пройти опитування ще раз:",
        reply_markup=restart_keyboard,
    )
    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text("Опитування зупинено. Щоб почати знову: /start")
    return ConversationHandler.END


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "Не найден TELEGRAM_BOT_TOKEN. "
            "Перед запуском задай переменную окружения с токеном бота."
        )

    app = Application.builder().token(token).build()

    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("start", welcome),
            MessageHandler(filters.Regex(f"^{START_BUTTON_TEXT}$"), start),
            MessageHandler(filters.Regex(f"^{RESTART_BUTTON_TEXT}$"), start),
        ],
        states={
            QUESTION_1: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_second)],
            QUESTION_2: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_third)],
            QUESTION_3: [MessageHandler(filters.TEXT & ~filters.COMMAND, finish)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True,
    )

    app.add_handler(conv_handler)
    app.run_polling()


if __name__ == "__main__":
    main()
