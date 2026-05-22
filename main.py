import telebot
from telebot import types
from telebot import apihelper
from config import TOKEN
import database as db
import keyboards as kb
import analytics as an

bot = telebot.TeleBot(TOKEN)
apihelper.proxy = {'https': 'http://167.71.218.151:80'}
states = {} 

def set_user_state(user_id, state, data=None):
    if user_id not in states:
        states[user_id] = {"state": None, "data": {}}
    if state is not None:
        states[user_id]["state"] = state
    if data:
        states[user_id]["data"].update(data)

def get_user_data(user_id):
    return states.get(user_id, {}).get("data", {})

def clear_user_state(user_id):
    if user_id in states:
        del states[user_id]

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    db.init_user(message.from_user.id)
    text = (
        "👋 Привет! Я бот для трекинга настроения и продуктивности.\n\n"
        "📋 Доступные команды:\n"
        "/add — Записать данные за сегодня\n"
        "/stats — Посмотреть аналитику\n"
        "/history — История последних записей\n"
        "/settings — Изменить время напоминаний\n"
        "/clear — Стереть все данные"
    )
    bot.send_message(message.chat.id, text, reply_markup=kb.main_keyboard())

@bot.message_handler(func=lambda m: m.text == "ℹ️ Помощь")
def help_btn(message):
    send_welcome(message)

@bot.message_handler(commands=['add'])
@bot.message_handler(func=lambda m: m.text == "➕ Записать день")
def start_add_flow(message):
    user_id = message.from_user.id
    clear_user_state(user_id)
    set_user_state(user_id, "WAITING_MOOD")
    bot.send_message(message.chat.id, "Оцени свое настроение сегодня от 1 до 5:", reply_markup=kb.mood_keyboard())

@bot.callback_query_handler(func=lambda call: call.data.startswith('mood_'))
def process_mood(call):
    user_id = call.from_user.id
    mood_val = int(call.data.split('_')[1])
    set_user_state(user_id, "WAITING_WORK", {"mood": mood_val})
    
    bot.answer_callback_query(call.id)
    bot.edit_message_text(f"Настроение принято: {mood_val}/5", call.message.chat.id, call.message.message_id)
    bot.send_message(call.message.chat.id, "Сколько часов ты потратил на полезную работу/учебу?", reply_markup=kb.hours_keyboard())

@bot.message_handler(func=lambda m: states.get(m.from_user.id, {}).get("state") == "WAITING_WORK")
def process_work(message):
    user_id = message.from_user.id
    text = message.text.replace(" ч", "")
    
    if text == "Другое...":
        bot.send_message(message.chat.id, "Введите точное количество часов (число):")
        return

    try:
        hours = float(text)
        set_user_state(user_id, "WAITING_SLEEP", {"work_hours": hours})
        bot.send_message(message.chat.id, "Сколько часов ты спал?", reply_markup=kb.hours_keyboard())
    except ValueError:
        bot.send_message(message.chat.id, "Пожалуйста, введите корректное число.")

@bot.message_handler(func=lambda m: states.get(m.from_user.id, {}).get("state") == "WAITING_SLEEP")
def process_sleep(message):
    user_id = message.from_user.id
    text = message.text.replace(" ч", "")
    
    if text == "Другое...":
        bot.send_message(message.chat.id, "Введите точное количество часов (число):")
        return

    try:
        hours = float(text)
        set_user_state(user_id, "WAITING_COMMENT", {"sleep_hours": hours})
        bot.send_message(message.chat.id, "Хочешь добавить комментарий?", reply_markup=kb.skip_keyboard())
    except ValueError:
        bot.send_message(message.chat.id, "Пожалуйста, введите корректное число.")

@bot.message_handler(func=lambda m: states.get(m.from_user.id, {}).get("state") == "WAITING_COMMENT")
def process_comment(message):
    user_id = message.from_user.id
    comment = None if message.text == "Пропустить" else message.text
    data = get_user_data(user_id)
    
    db.save_daily_log(user_id, data['mood'], data['work_hours'], data['sleep_hours'], comment)
    clear_user_state(user_id)
    bot.send_message(message.chat.id, "🎉 Данные успешно сохранены!", reply_markup=kb.main_keyboard())

@bot.message_handler(commands=['stats'])
@bot.message_handler(func=lambda m: m.text == "📊 Статистика")
def show_stats_menu(message):
    bot.send_message(message.chat.id, "Что ты хочешь узнать?", reply_markup=kb.stats_keyboard())

@bot.callback_query_handler(func=lambda call: call.data.startswith('stats_'))
def process_stats(call):
    user_id = call.from_user.id
    action = call.data.split('_')[1]
    bot.answer_callback_query(call.id)
    
    if action in ['week', 'month']:
        days = 7 if action == 'week' else 30
        res = db.get_avg_stats(user_id, days)
        if res and res['avg_mood'] is not None:
            text = (
                f"📊 Средние показатели за { 'неделю' if days==7 else 'месяц' }:\n\n"
                f"🧠 Настроение: {res['avg_mood']}/5\n"
                f"💼 Продуктивность: {res['avg_work']} ч/день\n"
                f"😴 Сон: {res['avg_sleep']} ч/день"
            )
        else:
            text = "Недостаточно данных для расчета статистики. ➕"
        bot.send_message(call.message.chat.id, text)

    elif action == 'insights':
        text = an.calculate_insights(user_id)
        bot.send_message(call.message.chat.id, text, parse_mode="Markdown")

    elif action == 'graph':
        buf = an.generate_trend_graph(user_id)
        if buf:
            bot.send_photo(call.message.chat.id, buf)
        else:
            bot.send_message(call.message.chat.id, "Нет данных для графика.")

@bot.message_handler(commands=['history'])
def show_history(message):
    rows = db.get_history_logs(message.from_user.id)
    if not rows:
        bot.send_message(message.chat.id, "История пуста.")
        return
    text = "🗓 **Последние 7 дней:**\n\n"
    for r in rows:
        text += f"📅 {r['log_date']:%d.%m} | Настроение: {r['mood']} | 💼: {r['work_hours']}ч | 😴: {r['sleep_hours']}ч\n"
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

@bot.message_handler(commands=['settings'])
@bot.message_handler(func=lambda m: m.text == "⚙️ Настройки")
def settings_handler(message):
    bot.send_message(message.chat.id, "Функция изменения времени напоминаний в разработке. Сейчас они установлены на 21:00.")

@bot.message_handler(commands=['clear'])
def clear_confirm(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("❌ Да, удалить всё", callback_data="confirm_clear"))
    bot.send_message(message.chat.id, "⚠️ Вы уверены, что хотите полностью стереть историю?", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == "confirm_clear")
def execute_clear(call):
    db.delete_all_user_data(call.from_user.id)
    bot.answer_callback_query(call.id)
    bot.edit_message_text("🗑 Все ваши данные были безвозвратно удалены.", call.message.chat.id, call.message.message_id)

if __name__ == '__main__':
    print("Бот запущен...")
    bot.infinity_polling()
