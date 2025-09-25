import telebot, time, re
from datetime import datetime, timedelta

TOKEN = "8124918674:AAF7yLG8doIXocvZhCntvOOgmOCkFP1Qjd8"
OWNER_ID = 7576313549
bot = telebot.TeleBot(TOKEN)

admins = {}  # {user_id: expire_timestamp}

# ===== HELPERS =====
def is_admin(user_id):
    if user_id in admins and admins[user_id] > time.time():
        return True
    elif user_id in admins:
        del admins[user_id]  # expired
    return False

def parse_days(text):
    try:
        if text[-1].lower() == 'd':
            return int(text[:-1])
    except:
        return None
    return None

def get_user_id(username_or_id, chat_id):
    try:
        if username_or_id.isdigit():
            return int(username_or_id)
        if username_or_id.startswith('@'):
            members = bot.get_chat_administrators(chat_id) + bot.get_chat_members_count(chat_id)
            # fallback: username search (but Telegram API terbatas)
        return None
    except:
        return None

# ===== COMMANDS =====

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "🤖 BOT ADMIN SIAP JAGA GRUP...\nKetik /help buat liat semua perintah.")

@bot.message_handler(commands=['help'])
def help_cmd(message):
    help_text = (
        "🛠 DAFTAR PERINTAH:\n"
        "/start - Mulai bot\n"
        "/help - Liat semua perintah\n"
        "/ban <id/username> - Ban user\n"
        "/kick <id/username> - Kick user\n"
        "/cekid - Balas pesan user untuk dapet ID\n"
        "/addadmin <...d> - Tambah admin (contoh: /addadmin 5d)\n"
        "/listadmin - List semua admin + sisa hari\n"
        "/all - Tag semua member grup\n"
        "/deladmin <id> - Hapus admin\n"
    )
    bot.send_message(message.chat.id, help_text)

@bot.message_handler(commands=['cekid'])
def cekid(message):
    if message.reply_to_message:
        user = message.reply_to_message.from_user
        bot.reply_to(message, f"🔍 ID @{user.username} = {user.id}")
    else:
        bot.reply_to(message, "⚠️ Balas pesan user untuk dapet ID bro.")

@bot.message_handler(commands=['addadmin'])
def addadmin(message):
    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "❌ Lu bukan owner bro!")
        return
    if not message.reply_to_message:
        bot.reply_to(message, "⚠️ Balas pesan user yang mau dijadiin admin!")
        return
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "⚠️ Format salah, contoh: /addadmin 5d")
        return
    days = parse_days(args[1])
    if not days:
        bot.reply_to(message, "⚠️ Format salah, contoh: /addadmin 5d")
        return
    user = message.reply_to_message.from_user
    admins[user.id] = time.time() + days*86400
    bot.reply_to(message, f"✅ Admin @{user.username} ditambah, berlaku {days} hari")

@bot.message_handler(commands=['listadmin'])
def listadmin(message):
    text = "👮 Daftar Admin Aktif:\n"
    if not admins:
        text += "Belum ada admin."
    else:
        for uid, expire in admins.items():
            remain = int((expire - time.time()) / 86400)
            text += f"- {uid} sisa {remain} hari\n"
    bot.reply_to(message, text)

@bot.message_handler(commands=['deladmin'])
def deladmin(message):
    if message.from_user.id != OWNER_ID:
        bot.reply_to(message, "❌ Lu bukan owner bro!")
        return
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "⚠️ Format salah, contoh: /deladmin 12345678")
        return
    uid = int(args[1])
    if uid in admins:
        del admins[uid]
        bot.reply_to(message, f"✅ Admin {uid} dihapus.")
    else:
        bot.reply_to(message, "⚠️ User bukan admin.")

@bot.message_handler(commands=['kick'])
def kick_user(message):
    if not (message.from_user.id == OWNER_ID or is_admin(message.from_user.id)):
        bot.reply_to(message, "❌ Lu bukan admin bro!")
        return
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "⚠️ Format: /kick <id>")
        return
    try:
        user_id = int(args[1])
        bot.kick_chat_member(message.chat.id, user_id)
        bot.reply_to(message, f"✅ User {user_id} di-kick!")
    except Exception as e:
        bot.reply_to(message, f"⚠️ Gagal kick: {e}")

@bot.message_handler(commands=['ban'])
def ban_user(message):
    if not (message.from_user.id == OWNER_ID or is_admin(message.from_user.id)):
        bot.reply_to(message, "❌ Lu bukan admin bro!")
        return
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "⚠️ Format: /ban <id>")
        return
    try:
        user_id = int(args[1])
        bot.kick_chat_member(message.chat.id, user_id)
        bot.reply_to(message, f"⛔ User {user_id} di-ban!")
    except Exception as e:
        bot.reply_to(message, f"⚠️ Gagal ban: {e}")

@bot.message_handler(commands=['all'])
def tag_all(message):
    if not (message.from_user.id == OWNER_ID or is_admin(message.from_user.id)):
        bot.reply_to(message, "❌ Lu bukan admin bro!")
        return
    try:
        members = bot.get_chat_administrators(message.chat.id)
        text = ""
        for m in members:
            user = m.user
            text += f"@{user.username} "
        bot.send_message(message.chat.id, text)
    except Exception as e:
        bot.reply_to(message, f"⚠️ Gagal tag all: {e}")

# ===== AUTO-RECONNECT =====
def start_bot():
    while True:
        try:
            bot.polling(none_stop=True, timeout=60)
        except Exception as e:
            print(f"[ERROR] {e}")
            time.sleep(5)

start_bot()