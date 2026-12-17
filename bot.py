import telebot
from telebot import types

BOT_TOKEN = "9065421064:AAGYoQQvqQ4fDgZZiYS--6tIRZ5t0xF9b0M"
bot = telebot.TeleBot(BOT_TOKEN)

BOTS = [
    ("NakrutkaBot🚀", "AnonimBot🚀"),
    ("KinoBot🚀", "GurpaBot🚀"),
    ("SavedBot🚀", "CryptoBot🚀"),
    ("ReferalBot🚀", "StarsBot🚀"),
    ("NoʻmerBot🚀", "KonkursBot🚀"),
]


def build_bots_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    for left_bot, right_bot in BOTS:
        markup.row(
            types.InlineKeyboardButton(left_bot, callback_data=f"select_bot:{left_bot}"),
            types.InlineKeyboardButton(right_bot, callback_data=f"select_bot:{right_bot}"),
        )
    return markup


@bot.message_handler(commands=["start"])
def start_handler(message):
    text = (
        "<blockquote><b>Assalomu alekum.\n"
        "Hohlagan botingizni yaratishingiz mumkun. "
        "Quyidagi botlardan birini tanlang.</b></blockquote>"
    )
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="HTML",
        reply_markup=build_bots_keyboard(),
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("select_bot:"))
def bot_selected_handler(call):
    chosen_bot = call.data.split(":", 1)[1]
    bot.answer_callback_query(call.id, text=f"{chosen_bot} tanlandi")
    reply_text = f"<blockquote><b>Siz {chosen_bot} ni tanladingiz.</b></blockquote>"
    bot.send_message(call.message.chat.id, reply_text, parse_mode="HTML")


bot.infinity_polling(skip_pending=True)
