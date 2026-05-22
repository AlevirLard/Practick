from telebot import types

def main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("➕ Записать день", "📊 Статистика")
    markup.row("⚙️ Настройки", "ℹ️ Помощь")
    return markup

def mood_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=5)
    markup.add(
        types.InlineKeyboardButton("1 😞", callback_data="mood_1"),
        types.InlineKeyboardButton("2 😐", callback_data="mood_2"),
        types.InlineKeyboardButton("3 🙂", callback_data="mood_3"),
        types.InlineKeyboardButton("4 😊", callback_data="mood_4"),
        types.InlineKeyboardButton("5 🤩", callback_data="mood_5")
    )
    return markup

def hours_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("0.5 ч", "1 ч", "2 ч", "4 ч")
    markup.row("6 ч", "7 ч", "8 ч", "9 ч")
    markup.row("Другое...")
    return markup

def skip_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add("Пропустить")
    return markup

def stats_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📅 За неделю", callback_data="stats_week"),
        types.InlineKeyboardButton("🗓 За месяц", callback_data="stats_month"),
        types.InlineKeyboardButton("🔍 Мои инсайты", callback_data="stats_insights"),
        types.InlineKeyboardButton("📉 График", callback_data="stats_graph")
    )
    return markup
