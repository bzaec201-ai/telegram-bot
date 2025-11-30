import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

# ---------------------------
# 🔐 ВСТАВ СЮДИ СВІЙ ТОКЕН
TOKEN = "8582872364:AAHx4W-Zpd6rNS1w-hyzmPxqTVbGWIP9ltc"
# ---------------------------

# Канали-спонсори
CHANNELS = {
    "MyVlog": -1003186274341,
    "CryptoNasa": -1003250632469,
    "MyMeme": -1003416845606,
    "TradeNow": -1003409719223,
    "CryptoSet": -1003309378263,
}

# Посилання на канали
SUB_LINKS = {
    "MyVlog": "https://t.me/+R9Tf_qTkd0U1NDI0",
    "CryptoNasa": "https://t.me/+_TF7FVBwVZ41YzQ0",
    "MyMeme": "https://t.me/+UMCbywAak5xiNGY0",
    "TradeNow": "https://t.me/+KAfg3Jb8fI5jOGFk",
    "CryptoSet": "https://t.me/+vnOYLB-Kie1mMjE0",
}

# Канал для одноразового доступу
TARGET_CHANNEL = -1003317786221

# Збереження одноразових посилань користувачів
user_links = {}

# ---------------------------
# ➤ /start
# ---------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "Перед просмотром у нас к вам небольшая просьба 💛\n"
        "Пожалуйста, подпишитесь на всех наших спонсоров — "
        "благодаря им мы можем создавать для вас интересный и качественный контент 🙌✨"
    )

    keyboard = [
        [InlineKeyboardButton("Подписаться", url=SUB_LINKS["MyVlog"])],
        [InlineKeyboardButton("Подписаться", url=SUB_LINKS["CryptoNasa"])],
        [InlineKeyboardButton("Подписаться", url=SUB_LINKS["MyMeme"])],
        [InlineKeyboardButton("Подписаться", url=SUB_LINKS["TradeNow"])],
        [InlineKeyboardButton("Подписаться", url=SUB_LINKS["CryptoSet"])],
        [InlineKeyboardButton("Проверить подписку ✅", callback_data="check_subs")],
    ]

    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

# ---------------------------
# ➤ Перевірка підписок та генерація посилання
# ---------------------------
async def check_subscriptions_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    not_subscribed = []

    # Перевірка всіх каналів-спонсорів
    for name, chat_id in CHANNELS.items():
        try:
            member = await context.bot.get_chat_member(chat_id, user_id)
            if member.status not in ["member", "administrator", "creator"]:
                not_subscribed.append(name)
        except:
            not_subscribed.append(name)

    # Якщо користувач не підписаний на канали
    if not_subscribed:
        keyboard = [[InlineKeyboardButton("Подписаться", url=SUB_LINKS[ch])] for ch in not_subscribed]
        keyboard.append([InlineKeyboardButton("Проверить подписку ✅", callback_data="check_subs")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        text = "⚠️ Пожалуйста, подпишитесь на все каналы, чтобы получить доступ."
        await query.message.reply_text(text, reply_markup=reply_markup)
        return

    # Перевірка TARGET_CHANNEL
    user_link = user_links.get(user_id)
    in_channel = False
    try:
        member = await context.bot.get_chat_member(TARGET_CHANNEL, user_id)
        if member.status in ["member", "administrator", "creator"]:
            in_channel = True
    except:
        in_channel = False

    # Якщо користувач в каналі і має лінк (підключився) → повідомлення про доступ
    if in_channel:
        await query.message.reply_text(
            "Вы уже имеете доступ к каналу. "
            "Если возникла ошибка, пишите в техподдержку.",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("Написать", url="https://t.me/both777Z")]]
            )
        )
        # Видаляємо посилання, бо воно використане
        if user_id in user_links:
            user_links.pop(user_id)
        return

    # Якщо користувач раніше згенерував посилання, але ще не приєднався
    if user_link:
        await query.message.reply_text(f"Ваш персональный доступ:\n👉 {user_link}")
        return

    # Генеруємо нове одноразове посилання
    invite = await context.bot.create_chat_invite_link(
        chat_id=TARGET_CHANNEL,
        member_limit=1,
        creates_join_request=False
    )
    user_links[user_id] = invite.invite_link

    await query.message.reply_text(
        f"🎉 Отлично! Вы подписались на всех спонсоров!\nВаш персональный доступ:\n👉 {invite.invite_link}"
    )

# ---------------------------
# ➤ Запуск бота
# ---------------------------
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(check_subscriptions_button, pattern="check_subs"))

    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()