import telebot

BOT_TOKEN = "9065421064:AAGYoQQvqQ4fDgZZiYS--6tIRZ5t0xF9b0M"
bot = telebot.TeleBot(BOT_TOKEN)


@bot.message_handler(commands=["start"])
def start_handler(message):
    name = message.from_user.first_name or "Do'stim"
    text = (
        f"<b>🥳 {name} Assalomu alekum\n"
        f"Siz bu bot orqali o'z profilingizni kuchaytirib oling ✨💖</b>"
    )
    # reply_to ishlatilmagani uchun tepada "metka" (javob bloki) chiqmaydi
    bot.send_message(message.chat.id, text, parse_mode="HTML")


bot.infinity_polling(skip_pending=True)
