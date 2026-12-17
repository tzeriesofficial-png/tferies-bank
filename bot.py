import telebot

TOKEN = "9065421064:AAGYoQQvqQ4fDgZZiYS--6tIRZ5t0xF9b0M"
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=["start"])
def start(message):
    name = message.from_user.first_name or "Do'st"
    text = (
        f"🥳 {name} Assalomu alekum\n"
        "Siz bu bot orqali o'z profilingizni kuchaytirib oling 💖"
    )
    bot.reply_to(message, text)

@bot.message_handler(func=lambda m: True)
def echo_all(message):
    bot.reply_to(message, f"Siz yozdingiz: {message.text}")

bot.infinity_polling()
