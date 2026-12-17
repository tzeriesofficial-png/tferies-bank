import telebot
from telebot import types

BOT_TOKEN = "9065421064:AAGYoQQvqQ4fDgZZiYS--6tIRZ5t0xF9b0M"
bot = telebot.TeleBot(BOT_TOKEN)

users = {}          # user_id -> {"gender": ..., "age": ..., "city": ..., "state": ...}
waiting_queue = []  # qidirayotgan foydalanuvchilar ro'yxati
active_chats = {}   # user_id -> partner_id


def main_menu_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("🔎 Odam qidirish", "👤 Profilni o'zgartirish")
    return kb


def in_chat_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("❌ Chatni tugatish")
    return kb


def gender_keyboard():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.row("👨 Erkak", "👩 Ayol")
    return kb


@bot.message_handler(commands=["start"])
def start_cmd(message):
    uid = message.from_user.id
    if uid in active_chats:
        stop_chat(uid)

    users[uid] = {"gender": None, "age": None, "city": None, "state": "gender"}
    bot.send_message(
        message.chat.id,
        "<blockquote><b>Assalomu alaykum! Anonim tanishuv botiga xush kelibsiz.</b>\n"
        "Avval jinsingizni tanlang:</blockquote>",
        parse_mode="HTML",
        reply_markup=gender_keyboard(),
    )


@bot.message_handler(commands=["stop"])
def stop_cmd(message):
    uid = message.from_user.id
    if uid in active_chats:
        stop_chat(uid)
    elif uid in waiting_queue:
        waiting_queue.remove(uid)
        bot.send_message(
            message.chat.id,
            "<blockquote><b>Qidiruv bekor qilindi.</b></blockquote>",
            parse_mode="HTML",
            reply_markup=main_menu_keyboard(),
        )
    else:
        bot.send_message(
            message.chat.id,
            "<blockquote><b>Siz hozir suhbatda emassiz.</b></blockquote>",
            parse_mode="HTML",
            reply_markup=main_menu_keyboard(),
        )


def stop_chat(uid):
    partner_id = active_chats.pop(uid, None)
    if partner_id is not None:
        active_chats.pop(partner_id, None)
        bot.send_message(
            partner_id,
            "<blockquote><b>Suhbatdosh chatni tark etdi.</b></blockquote>",
            parse_mode="HTML",
            reply_markup=main_menu_keyboard(),
        )
    bot.send_message(
        uid,
        "<blockquote><b>Suhbat yakunlandi.</b></blockquote>",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(),
    )


def try_match(uid):
    if uid in active_chats:
        return
    if uid not in waiting_queue:
        waiting_queue.append(uid)

    # Navbatda boshqa odam borligini tekshiramiz
    for candidate_id in list(waiting_queue):
        if candidate_id != uid and candidate_id not in active_chats:
            waiting_queue.remove(uid)
            waiting_queue.remove(candidate_id)

            active_chats[uid] = candidate_id
            active_chats[candidate_id] = uid

            u1 = users.get(uid, {})
            u2 = users.get(candidate_id, {})

            bot.send_message(
                uid,
                f"<blockquote><b>Suhbatdosh topildi!</b>\n"
                f"Jinsi: {u2.get('gender', '-')} | Yoshi: {u2.get('age', '-')} | Shahar: {u2.get('city', '-')}\n"
                f"Yozishishingiz mumkin. Chiqish uchun /stop bosing.</blockquote>",
                parse_mode="HTML",
                reply_markup=in_chat_keyboard(),
            )
            bot.send_message(
                candidate_id,
                f"<blockquote><b>Suhbatdosh topildi!</b>\n"
                f"Jinsi: {u1.get('gender', '-')} | Yoshi: {u1.get('age', '-')} | Shahar: {u1.get('city', '-')}\n"
                f"Yozishishingiz mumkin. Chiqish uchun /stop bosing.</blockquote>",
                parse_mode="HTML",
                reply_markup=in_chat_keyboard(),
            )
            return

    bot.send_message(
        uid,
        "<blockquote><b>Suhbatdosh qidirilmoqda...</b>\n"
        "Boshqa odam ham qidirish bossa, darhol bog'lanasiz.</blockquote>",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(func=lambda m: True)
def handle_all(message):
    uid = message.from_user.id
    text = (message.text or "").strip()

    # Agar foydalanuvchi hozir anonim suhbatda bo'lsa
    if uid in active_chats:
        if text == "❌ Chatni tugatish":
            stop_chat(uid)
            return
        partner_id = active_chats[uid]
        bot.send_message(partner_id, f"<blockquote>{text}</blockquote>", parse_mode="HTML")
        return

    profile = users.setdefault(uid, {"gender": None, "age": None, "city": None, "state": None})
    state = profile.get("state")

    if state == "gender":
        if text in ("👨 Erkak", "👩 Ayol"):
            profile["gender"] = text
            profile["state"] = "age"
            bot.send_message(
                message.chat.id,
                "<blockquote><b>Yoshingizni yozing (masalan: 16):</b></blockquote>",
                parse_mode="HTML",
                reply_markup=types.ReplyKeyboardRemove(),
            )
        else:
            bot.send_message(
                message.chat.id,
                "<blockquote><b>Pastdagi tugmalardan birini tanlang:</b></blockquote>",
                parse_mode="HTML",
                reply_markup=gender_keyboard(),
            )
        return

    if state == "age":
        if not text.isdigit() or not (10 <= int(text) <= 99):
            bot.send_message(
                message.chat.id,
                "<blockquote><b>Iltimos, yoshingizni raqamda kiriting (masalan: 16):</b></blockquote>",
                parse_mode="HTML",
            )
            return
        profile["age"] = int(text)
        profile["state"] = "city"
        bot.send_message(
            message.chat.id,
            "<blockquote><b>Qaysi shahar yoki viloyatdansiz?</b>\n"
            "Masalan: Samarqand yoki Toshkent</blockquote>",
            parse_mode="HTML",
        )
        return

    if state == "city":
        if len(text) < 2:
            bot.send_message(
                message.chat.id,
                "<blockquote><b>Shahar nomini to'liqroq yozing (masalan: Samarqand):</b></blockquote>",
                parse_mode="HTML",
            )
            return
        profile["city"] = text
        profile["state"] = "ready"
        bot.send_message(
            message.chat.id,
            f"<blockquote><b>Ma'lumotlaringiz saqlandi!</b>\n"
            f"Jinsi: {profile['gender']}\n"
            f"Yoshi: {profile['age']}\n"
            f"Shahar: {profile['city']}</blockquote>",
            parse_mode="HTML",
            reply_markup=main_menu_keyboard(),
        )
        return

    # Asosiy menyu buyruqlari
    if text == "👤 Profilni o'zgartirish":
        profile["state"] = "gender"
        bot.send_message(
            message.chat.id,
            "<blockquote><b>Jinsingizni qaytadan tanlang:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=gender_keyboard(),
        )
        return

    if text == "🔎 Odam qidirish":
        if not profile.get("gender") or not profile.get("age") or not profile.get("city"):
            profile["state"] = "gender"
            bot.send_message(
                message.chat.id,
                "<blockquote><b>Avval jinsingizni tanlang:</b></blockquote>",
                parse_mode="HTML",
                reply_markup=gender_keyboard(),
            )
            return
        try_match(uid)
        return

    bot.send_message(
        message.chat.id,
        "<blockquote><b>Quyidagi tugmadan foydalaning:</b></blockquote>",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(),
    )


bot.infinity_polling(skip_pending=True)
