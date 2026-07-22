import os
import random
import telebot
from telebot import types

# وەرگرتنی توکن و ئەی پی ئەی کی لە سایتەکەی Tranger Cloud بە شێوەی خۆکار
TOKEN = os.getenv("TELEGRAM_TOKEN")
bot = telebot.TeleBot(TOKEN)

# پاسووردی چاتی تایبەت (دەتوانیت لێرەدا دەستکاری بکەیت)
BOT_PASSWORD = "123"

user_states = {}

# نموونەی پرسیارەکان (دەتوانیت تا ٨٠٠ پرسیار بۆ هەر بەشێک زیاد بکەیت)
questions_data = {
    "ئاینی": [
        {
            "q": "چەند سوورەت لە قورئانی پیرۆزدا هەیە؟",
            "options": ["١١٢", "١١٤", "١١٠", "١٢٠"],
            "correct": "١١٤",
        },
        {
            "q": "گورەترین سوورەت لە قورئاندا کامەیە؟",
            "options": ["البقرة", "آل عمران", "النساء", "المائدة"],
            "correct": "البقرة",
        },
    ],
    "گشتی": [
        {
            "q": "پایتەختی وڵاتی فەرەنسا کامەیە؟",
            "options": ["لەندەن", "مەدرید", "پاریس", "بەرلین"],
            "correct": "پاریس",
        },
        {
            "q": "خێرا ترین گیانلەبەر لە وشکاییدا کامەیە؟",
            "options": ["شێر", "پڵنگ", "گورگ", "چیاکەنی (ڕاوکەر)"],
            "correct": "چیاکەنی (ڕاوکەر)",
        },
    ],
    "وەرزشی": [
        {
            "q": "جامی جیهانی ٢٠٢٢ لە چ وڵاتێک بەڕێوەچوو؟",
            "options": ["بەڕازیل", "قەتەر", "ڕووسیا", "فەرەنسا"],
            "correct": "قەتەر",
        },
        {
            "q": "چەند یاریزان لە یارییەکی تۆپی پێدا لە یاریگادان بۆ یەک تیپ؟",
            "options": ["٩", "١٠", "١١", "١٢"],
            "correct": "١١",
        },
    ],
}


@bot.message_handler(commands=["start"])
def send_welcome(message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if message.chat.type == "private":
        user_states[user_id] = {"auth": False, "score": 0, "current_q": None}
        bot.send_message(
            chat_id,
            "بەخێر بێیت بۆ بۆتەکە! 🌹\nتکایە پاسوورد بنووسە بۆ چالاککردنی بۆتەکە:",
        )
        return

    send_main_menu(chat_id)


@bot.message_handler(func=lambda message: message.chat.type == "private")
def handle_private_chat(message):
    user_id = message.from_user.id

    if user_id not in user_states:
        user_states[user_id] = {"auth": False, "score": 0, "current_q": None}

    if not user_states[user_id]["auth"]:
        if message.text == BOT_PASSWORD:
            user_states[user_id]["auth"] = True
            bot.send_message(
                message.chat.id,
                "پاسووردەکە دروستە! بەخێر بێیت، فەرموو مێنوی سەرەکی:",
            )
            send_main_menu(message.chat.id)
        else:
            bot.send_message(
                message.chat.id, "❌ پاسوورد هەڵەیە! تکایە دووبارە بنووسە:"
            )
        return


def send_main_menu(chat_id):
    markup = types.InlineKeyboardMarkup(row_width=1)

    owner_btn = types.InlineKeyboardButton(
        "👨‍💻 ئۆنەری بۆت", url="https://t.me/itz_Aran07"
    )
    add_group_btn = types.InlineKeyboardButton(
        "➕ زیادم کە بۆ گرووپ",
        url="https://t.me/itz_Aran07_bot?startgroup=true",
    )

    q_religious = types.InlineKeyboardButton(
        "☪️ پرسیاری ئاینی", callback_data="cat_ئاینی"
    )
    q_general = types.InlineKeyboardButton(
        "🌐 پرسیاری گشتی", callback_data="cat_گشتی"
    )
    q_sport = types.InlineKeyboardButton(
        "⚽ پرسیاری وەرزشی", callback_data="cat_وەرزشی"
    )

    markup.add(owner_btn, add_group_btn, q_religious, q_general, q_sport)
    bot.send_message(
        chat_id, "فەرموو بەشی مەبەست هەڵبژێرە یان بۆتەکە زیاد بکە:", reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    user_id = call.from_user.id
    chat_id = call.message.chat.id

    if user_id not in user_states:
        user_states[user_id] = {"auth": True, "score": 0, "current_q": None}

    data = call.data

    if data.startswith("cat_"):
        category = data.split("_")[1]
        if category in questions_data:
            q_item = random.choice(questions_data[category])

            options = q_item["options"].copy()
            random.shuffle(options)

            user_states[user_id]["current_q"] = {
                "correct": q_item["correct"],
                "options": options,
            }

            markup = types.InlineKeyboardMarkup(row_width=2)
            buttons = [
                types.InlineKeyboardButton(opt, callback_data=f"ans_{opt}")
                for opt in options
            ]
            markup.add(*buttons)

            bot.edit_message_text(
                chat_id=chat_id,
                message_id=call.message.message_id,
                text=f"❓ پرسیار: {q_item['q']}",
                reply_markup=markup,
            )

    elif data.startswith("ans_"):
        selected_ans = data.split("_", 1)[1]
        current_data = user_states[user_id].get("current_q")

        if not current_data:
            bot.answer_callback_query(call.id, "تکایە سەرەتا پرسیارێک هەڵبژێرە!")
            return

        correct_ans = current_data["correct"]

        if selected_ans == correct_ans:
            user_states[user_id]["score"] += 1
            score = user_states[user_id]["score"]
            bot.answer_callback_query(
                call.id, f"✅ دروستە! خاڵێک زیاد بوو. کۆی خاڵەکانت: {score}"
            )
        else:
            user_states[user_id]["score"] = 0
            bot.answer_callback_query(
                call.id,
                "❌ هەڵەیە! خاڵەکانت سفر بونەوە.",
                show_alert=True,
            )


if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling()
