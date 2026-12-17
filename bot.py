import telebot

TOKEN = "9065421064:AAGYoQQvqQ4fDgZZiYS--6tIRZ5t0xF9b0M"
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(message, "Salom! Chat bot ishga tushdi.")

@bot.message_handler(func=lambda m: True)
def echo_all(message):
    bot.reply_to(message, f"Siz yozdingiz: {message.text}")

bot.infinity_polling()
