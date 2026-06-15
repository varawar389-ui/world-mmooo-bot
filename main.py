import random
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8941143627:AAEvlADSpMwMTzb1O6d8Vm82tpq4K0dMEM8"
CHANNEL_ID = "@WARA_WAR1"
DATA_FILE = "data.json"

# ---------------- DATA ----------------
def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

users = load_data()
wars_history = []

# ---------------- EQUIPMENT ----------------
EQUIPMENT = {
    "infantry": 1,
    "rifle": 2,
    "spear": 2,
    "cavalry_light": 4,
    "cavalry_heavy": 6,
    "artillery_light": 8,
    "artillery_heavy": 12,
    "royal_guard": 15,
    "commander": 20
}

# ---------------- START ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.chat_id)

    if uid not in users:
        users[uid] = {
            "country": None,
            "castle_hp": 100,
            "army": {
                "infantry": 100,
                "rifle": 80,
                "spear": 60,
                "cavalry_light": 40,
                "cavalry_heavy": 20,
                "artillery_light": 10,
                "artillery_heavy": 5,
                "royal_guard": 5,
                "commander": 1
            },
            "wins": 0,
            "losses": 0
        }
        save_data()

    await update.message.reply_text("🌍 نام کشور خود را وارد کنید:")

# ---------------- SET COUNTRY ----------------
async def set_country(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.chat_id)

    if uid in users and users[uid]["country"] is None:
        users[uid]["country"] = update.message.text
        save_data()
        await update.message.reply_text(f"✅ کشور ساخته شد: {update.message.text}")

# ---------------- POWER ----------------
def power(u):
    return sum(u["army"][k] * v for k, v in EQUIPMENT.items())

# ---------------- ATTACK + SIEGE ----------------
async def attack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    attacker_id = str(update.message.chat_id)
    attacker = users.get(attacker_id)

    if not attacker:
        return

    defenders = [u for u in users.keys() if u != attacker_id]
    if not defenders:
        await update.message.reply_text("❌ دشمنی وجود ندارد")
        return

    defender_id = random.choice(defenders)
    defender = users[defender_id]

    await update.message.reply_text("⚔️ حمله شروع شد...")

    atk_power = power(attacker)
    def_power = power(defender)

    # 🏰 SIEGE SYSTEM
    damage = random.randint(5, 30)
    defender["castle_hp"] -= damage

    if defender["castle_hp"] <= 0:
        siege_result = "🏰 قلعه سقوط کرد!"
        defender["castle_hp"] = 100
    else:
        siege_result = f"🏰 قلعه آسیب دید ({defender['castle_hp']} HP)"

    # RESULT
    if atk_power > def_power:
        result = "🏆 پیروزی مهاجم"
        attacker["wins"] += 1
        defender["losses"] += 1
    else:
        result = "🛡 دفاع موفق"
        attacker["losses"] += 1
        defender["wins"] += 1

    wars_history.append({
        "attacker": attacker["country"],
        "defender": defender["country"],
        "result": result
    })

    save_data()

    msg = (
        f"⚔️ گزارش نبرد\n\n"
        f"⚔️ {attacker['country']} vs 🛡 {defender['country']}\n\n"
        f"{result}\n"
        f"🏰 وضعیت محاصره: {siege_result}"
    )

    await update.message.reply_text(msg)

    await context.bot.send_message(
        chat_id=CHANNEL_ID,
        text=msg
    )

# ---------------- HISTORY ----------------
async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not wars_history:
        await update.message.reply_text("📜 جنگی ثبت نشده")
        return

    text = "📜 تاریخچه جنگ‌ها:\n\n"

    for w in wars_history[-10:]:
        text += f"⚔️ {w['attacker']} vs {w['defender']} → {w['result']}\n"

    await update.message.reply_text(text)

# ---------------- MAIN ----------------
app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("attack", attack))
app.add_handler(CommandHandler("history", history))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, set_country))

print("🔥 War Bot Running...")
app.run_polling()
