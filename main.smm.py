import telebot
import random
import time
from threading import Thread

TOKEN = "YOUR_BOT_TOKEN"
bot = telebot.TeleBot(TOKEN)

USERS = {}              # Logged-in users
PREMIUM_USERS = []      # Premium users list
ADMIN_ID = 123456789    # Change to your Telegram ID

running_signal = {}     # Track running signals per user

from telebot.types import ReplyKeyboardMarkup

# =========================
# Keyboards
# =========================
def main_menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("📊 Get Signal", "💎 Premium")
    markup.add("👤 My ID")
    return markup

# =========================
# START & LOGIN
# =========================
@bot.message_handler(commands=['start'])
def start(msg):
    bot.send_message(msg.chat.id, "🔐 Enter Password to login:")

@bot.message_handler(func=lambda m: m.text == "9900")
def login(msg):
    USERS[msg.chat.id] = True
    bot.send_message(msg.chat.id, "✅ Login Successful!", reply_markup=main_menu())

@bot.message_handler(func=lambda m: m.text not in ["📊 Get Signal","💎 Premium","👤 My ID","9900"])
def wrong(msg):
    if msg.chat.id not in USERS:
        bot.send_message(msg.chat.id, "❌ Wrong password! Enter correct password: 9900")

# =========================
# MY ID
# =========================
@bot.message_handler(func=lambda m: m.text == "👤 My ID")
def myid(msg):
    bot.send_message(msg.chat.id, f"🆔 Your ID: {msg.chat.id}")

# =========================
# PREMIUM
# =========================
@bot.message_handler(func=lambda m: m.text == "💎 Premium")
def premium(msg):
    bot.send_message(msg.chat.id, "💎 Premium নিতে admin এর সাথে যোগাযোগ করুন")

# =========================
# SIGNAL GENERATOR
# =========================
def generate_signal():
    signal_type = random.choice(["🟢 BUY", "🔴 SELL"])
    confidence = random.randint(75, 90)
    profit = random.randint(confidence-10, confidence)
    loss = 100 - profit
    return signal_type, profit, loss

# Signal loop per user
def signal_loop(chat_id):
    running_signal[chat_id] = True
    
    while running_signal.get(chat_id):
        signal, profit, loss = generate_signal()
        text = f"""
📊 QUOTEX SIGNAL (2026)

{signal}

⏱ Timeframe: 1 Minute
🔥 Estimated Profit: {profit}%
⚠️ Estimated Loss: {loss}%
"""
        bot.send_message(chat_id, text)
        time.sleep(60)  # Wait 1 minute before next signal

# =========================
# START SIGNAL
# =========================
@bot.message_handler(func=lambda m: m.text == "📊 Get Signal")
def start_signal(msg):
    if running_signal.get(msg.chat.id):
        bot.send_message(msg.chat.id, "⛔ Signal already running...")
        return
    
    bot.send_message(msg.chat.id, "🚀 Signal Started...")
    Thread(target=signal_loop, args=(msg.chat.id,)).start()

# =========================
# STOP SIGNAL (Optional)
# =========================
@bot.message_handler(commands=['stop'])
def stop_signal(msg):
    if running_signal.get(msg.chat.id):
        running_signal[msg.chat.id] = False
        bot.send_message(msg.chat.id, "🛑 Signal Stopped")
    else:
        bot.send_message(msg.chat.id, "❌ No signal running")

# =========================
# ADMIN PANEL
# =========================
@bot.message_handler(commands=['admin'])
def admin(msg):
    if msg.chat.id == ADMIN_ID:
        bot.send_message(msg.chat.id, "👑 Admin Panel Active")
    else:
        bot.send_message(msg.chat.id, "❌ You are not Admin")

# =========================
# Run Bot
# =========================
bot.infinity_polling()
