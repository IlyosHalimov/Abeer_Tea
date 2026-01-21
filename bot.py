import telebot
import sqlite3
from datetime import datetime

TOKEN = "8556818474:AAFGb-Ztr-x2ESsHTIeCMAI5oemQdadPs0A"       # BotFather bergan tokenni shu yerga yoz
ADMIN_ID = 123456789           # O'z Telegram ID'ingni shu yerga yoz

bot = telebot.TeleBot(TOKEN)

# Baza yaratish
conn = sqlite3.connect("feedback.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    product_like TEXT,
    reason TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)""")
conn.commit()

@bot.message_handler(commands=['start'])
def start(message):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("✅ Ha, yoqdi", "❌ Yo‘qmadi")
    bot.send_message(message.chat.id, "Salom! Siz Abeer Tea degustatsiya botidasiz 🍵\nMahsulotimiz yoqdimi?", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text in ["✅ Ha, yoqdi", "❌ Yo‘qmadi"])
def first_answer(message):
    cursor.execute("INSERT INTO feedback (user_id, product_like, timestamp) VALUES (?, ?, ?)", 
                   (message.from_user.id, message.text, datetime.now()))
    conn.commit()

    if message.text == "✅ Ha, yoqdi":
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row("🌿 Ta’mi", "☕ Hid/aromati", "💸 Narxi", "📦 Qadoqlanishi")
        bot.send_message(message.chat.id, "Qaysi tomoni yoqdi?", reply_markup=markup)
    else:
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row("😕 Ta’mi", "😐 Narxi", "😶 Qadoqlanishi")
        bot.send_message(message.chat.id, "Nima uchun yoqmadi?", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text in [
    "🌿 Ta’mi","☕ Hid/aromati","💸 Narxi","📦 Qadoqlanishi",
    "😕 Ta’mi","😐 Narxi","😶 Qadoqlanishi"
])
def reason_answer(message):
    try:
        # Oxirgi yozuvni topamiz
        cursor.execute("SELECT id FROM feedback WHERE user_id=? ORDER BY id DESC LIMIT 1", (message.from_user.id,))
        row = cursor.fetchone()
        if row:
            last_id = row[0]
            cursor.execute("UPDATE feedback SET reason=? WHERE id=?", (message.text, last_id))
            conn.commit()
        bot.send_message(message.chat.id, "Rahmat! Sizning fikringiz biz uchun juda muhim 🙏")
    except Exception as e:
        bot.send_message(message.chat.id, f"Xatolik yuz berdi: {e}")

@bot.message_handler(commands=['stats'])
def stats(message):
    if message.from_user.id == ADMIN_ID:
        cursor.execute("SELECT product_like, COUNT(*) FROM feedback GROUP BY product_like")
        rows = cursor.fetchall()
        result = "📊 Statistikalar:\n"
        for row in rows:
            result += f"{row[0]}: {row[1]} ta\n"
        bot.send_message(message.chat.id, result)
    else:
        bot.send_message(message.chat.id, "Bu komanda faqat admin uchun.")

@bot.message_handler(commands=['feedback'])
def feedback_list(message):
    if message.from_user.id == ADMIN_ID:
        cursor.execute("SELECT product_like, reason, timestamp FROM feedback ORDER BY id DESC LIMIT 10")
        rows = cursor.fetchall()
        result = "📝 Oxirgi 10 ta fikr:\n"
        for row in rows:
            result += f"{row[2]} ➝ {row[0]}, {row[1]}\n"
        bot.send_message(message.chat.id, result)
    else:
        bot.send_message(message.chat.id, "Bu komanda faqat admin uchun.")

bot.polling()
