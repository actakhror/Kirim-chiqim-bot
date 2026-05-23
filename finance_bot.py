import logging
import sqlite3
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# ===================== SOZLAMALAR =====================
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"  # @BotFather dan olingan token

# ===================== LOGGING =====================
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ===================== HOLATLAR =====================
(
    MAIN_MENU,
    ADD_INCOME_AMOUNT,
    ADD_INCOME_DESC,
    ADD_EXPENSE_AMOUNT,
    ADD_EXPENSE_DESC,
    ADD_DEBT_NAME,
    ADD_DEBT_AMOUNT,
    ADD_DEBT_TYPE,
    ADD_DEBT_NOTE,
    PAY_DEBT_SELECT,
    PAY_DEBT_AMOUNT,
) = range(11)

# ===================== DATABASE =====================
def init_db():
    conn = sqlite3.connect("finance.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL,  -- 'income' or 'expense'
            amount REAL NOT NULL,
            description TEXT,
            date TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS debts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            amount REAL NOT NULL,
            paid REAL DEFAULT 0,
            type TEXT NOT NULL,  -- 'bergan' (men berdim) or 'olgan' (men oldim)
            note TEXT,
            date TEXT NOT NULL,
            is_closed INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()

def get_conn():
    return sqlite3.connect("finance.db")

# ===================== KLAVIATURA =====================
def main_keyboard():
    buttons = [
        [KeyboardButton("➕ Kirim qo'shish"), KeyboardButton("➖ Chiqim qo'shish")],
        [KeyboardButton("🤝 Qarz qo'shish"), KeyboardButton("✅ Qarz to'lash")],
        [KeyboardButton("📊 Hisobot"), KeyboardButton("📋 Qarzlar ro'yxati")],
        [KeyboardButton("🗓 Bugungi hisobot")],
    ]
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

# ===================== /start =====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(
        f"Salom, {user.first_name}! 👋\n\n"
        "💰 *Moliyaviy Bot*ga xush kelibsiz!\n\n"
        "Bu bot orqali:\n"
        "• Kunlik kirim va chiqimlaringizni saqlaysiz\n"
        "• Qarzlaringizni kuzatasiz\n"
        "• Umumiy hisobot olasiz\n\n"
        "Quyidagi tugmalardan birini tanlang:",
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )
    return MAIN_MENU

# ===================== KIRIM =====================
async def add_income_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💵 *Kirim qo'shish*\n\nMiqdorni kiriting (so'mda):\nMasalan: 500000",
        parse_mode="Markdown"
    )
    return ADD_INCOME_AMOUNT

async def add_income_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(" ", "").replace(",", "")
    try:
        amount = float(text)
        if amount <= 0:
            raise ValueError
        context.user_data["income_amount"] = amount
        await update.message.reply_text("📝 Izoh kiriting (ixtiyoriy, o'tkazib yuborish uchun '-' yozing):")
        return ADD_INCOME_DESC
    except ValueError:
        await update.message.reply_text("❌ Noto'g'ri miqdor! Faqat son kiriting:")
        return ADD_INCOME_AMOUNT

async def add_income_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    desc = update.message.text.strip()
    if desc == "-":
        desc = "Kirim"
    amount = context.user_data["income_amount"]
    user_id = update.effective_user.id
    date = datetime.now().strftime("%Y-%m-%d %H:%M")

    conn = get_conn()
    conn.execute(
        "INSERT INTO transactions (user_id, type, amount, description, date) VALUES (?, ?, ?, ?, ?)",
        (user_id, "income", amount, desc, date)
    )
    conn.commit()
    conn.close()

    await update.message.reply_text(
        f"✅ *Kirim qo'shildi!*\n\n"
        f"💵 Miqdor: `{amount:,.0f}` so'm\n"
        f"📝 Izoh: {desc}\n"
        f"🗓 Sana: {date}",
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )
    return MAIN_MENU

# ===================== CHIQIM =====================
async def add_expense_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💸 *Chiqim qo'shish*\n\nMiqdorni kiriting (so'mda):\nMasalan: 150000",
        parse_mode="Markdown"
    )
    return ADD_EXPENSE_AMOUNT

async def add_expense_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(" ", "").replace(",", "")
    try:
        amount = float(text)
        if amount <= 0:
            raise ValueError
        context.user_data["expense_amount"] = amount
        await update.message.reply_text("📝 Izoh kiriting (ixtiyoriy, o'tkazib yuborish uchun '-' yozing):")
        return ADD_EXPENSE_DESC
    except ValueError:
        await update.message.reply_text("❌ Noto'g'ri miqdor! Faqat son kiriting:")
        return ADD_EXPENSE_AMOUNT

async def add_expense_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    desc = update.message.text.strip()
    if desc == "-":
        desc = "Chiqim"
    amount = context.user_data["expense_amount"]
    user_id = update.effective_user.id
    date = datetime.now().strftime("%Y-%m-%d %H:%M")

    conn = get_conn()
    conn.execute(
        "INSERT INTO transactions (user_id, type, amount, description, date) VALUES (?, ?, ?, ?, ?)",
        (user_id, "expense", amount, desc, date)
    )
    conn.commit()
    conn.close()

    await update.message.reply_text(
        f"✅ *Chiqim qo'shildi!*\n\n"
        f"💸 Miqdor: `{amount:,.0f}` so'm\n"
        f"📝 Izoh: {desc}\n"
        f"🗓 Sana: {date}",
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )
    return MAIN_MENU

# ===================== QARZ QO'SHISH =====================
async def add_debt_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    buttons = [
        [KeyboardButton("📤 Men berdim (berganim)"), KeyboardButton("📥 Men oldim (olganchim)")],
    ]
    await update.message.reply_text(
        "🤝 *Qarz qo'shish*\n\nQarz turi:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(buttons, resize_keyboard=True, one_time_keyboard=True)
    )
    return ADD_DEBT_TYPE

async def add_debt_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if "berdim" in text:
        context.user_data["debt_type"] = "bergan"
    elif "oldim" in text:
        context.user_data["debt_type"] = "olgan"
    else:
        await update.message.reply_text("❌ Iltimos, tugmadan tanlang!")
        return ADD_DEBT_TYPE

    await update.message.reply_text("👤 Qarz olgan/bergan kishining ismini kiriting:")
    return ADD_DEBT_NAME

async def add_debt_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["debt_name"] = update.message.text.strip()
    await update.message.reply_text("💰 Qarz miqdorini kiriting (so'mda):")
    return ADD_DEBT_AMOUNT

async def add_debt_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(" ", "").replace(",", "")
    try:
        amount = float(text)
        if amount <= 0:
            raise ValueError
        context.user_data["debt_amount"] = amount
        await update.message.reply_text("📝 Izoh kiriting (ixtiyoriy, '-' yozing o'tkazib yuborish uchun):")
        return ADD_DEBT_NOTE
    except ValueError:
        await update.message.reply_text("❌ Noto'g'ri miqdor! Faqat son kiriting:")
        return ADD_DEBT_AMOUNT

async def add_debt_note(update: Update, context: ContextTypes.DEFAULT_TYPE):
    note = update.message.text.strip()
    if note == "-":
        note = ""
    user_id = update.effective_user.id
    name = context.user_data["debt_name"]
    amount = context.user_data["debt_amount"]
    dtype = context.user_data["debt_type"]
    date = datetime.now().strftime("%Y-%m-%d %H:%M")

    conn = get_conn()
    conn.execute(
        "INSERT INTO debts (user_id, name, amount, type, note, date) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, name, amount, dtype, note, date)
    )
    conn.commit()
    conn.close()

    emoji = "📤" if dtype == "bergan" else "📥"
    dtype_text = "Bergani (menga qaytarishi kerak)" if dtype == "bergan" else "Olgani (men qaytarishim kerak)"

    await update.message.reply_text(
        f"✅ *Qarz qo'shildi!*\n\n"
        f"{emoji} Tur: {dtype_text}\n"
        f"👤 Kishi: {name}\n"
        f"💰 Miqdor: `{amount:,.0f}` so'm\n"
        f"📝 Izoh: {note if note else '—'}\n"
        f"🗓 Sana: {date}",
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )
    return MAIN_MENU

# ===================== QARZ TO'LASH =====================
async def pay_debt_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conn = get_conn()
    debts = conn.execute(
        "SELECT id, name, amount, paid, type FROM debts WHERE user_id=? AND is_closed=0",
        (user_id,)
    ).fetchall()
    conn.close()

    if not debts:
        await update.message.reply_text(
            "📭 Ochiq qarzlar yo'q!",
            reply_markup=main_keyboard()
        )
        return MAIN_MENU

    text = "✅ *Qarz to'lash*\n\nQarz ID sini kiriting:\n\n"
    for d in debts:
        did, name, amount, paid, dtype = d
        remaining = amount - paid
        emoji = "📤" if dtype == "bergan" else "📥"
        text += f"{emoji} ID: `{did}` | {name} | Qolgan: `{remaining:,.0f}` so'm\n"

    context.user_data["open_debts"] = {d[0]: d for d in debts}
    await update.message.reply_text(text, parse_mode="Markdown")
    return PAY_DEBT_SELECT

async def pay_debt_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        debt_id = int(update.message.text.strip())
        open_debts = context.user_data.get("open_debts", {})
        if debt_id not in open_debts:
            await update.message.reply_text("❌ Bunday ID yo'q! Qaytadan kiriting:")
            return PAY_DEBT_SELECT
        context.user_data["pay_debt_id"] = debt_id
        d = open_debts[debt_id]
        remaining = d[2] - d[3]
        await update.message.reply_text(
            f"💰 To'lov miqdorini kiriting (so'mda):\nQolgan qarz: `{remaining:,.0f}` so'm",
            parse_mode="Markdown"
        )
        return PAY_DEBT_AMOUNT
    except ValueError:
        await update.message.reply_text("❌ Faqat son kiriting:")
        return PAY_DEBT_SELECT

async def pay_debt_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().replace(" ", "").replace(",", "")
    try:
        pay_amount = float(text)
        if pay_amount <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text("❌ Noto'g'ri miqdor!")
        return PAY_DEBT_AMOUNT

    debt_id = context.user_data["pay_debt_id"]
    user_id = update.effective_user.id
    conn = get_conn()
    debt = conn.execute("SELECT amount, paid, name FROM debts WHERE id=? AND user_id=?", (debt_id, user_id)).fetchone()

    if not debt:
        conn.close()
        await update.message.reply_text("❌ Xatolik!", reply_markup=main_keyboard())
        return MAIN_MENU

    total, paid, name = debt
    new_paid = paid + pay_amount
    is_closed = 1 if new_paid >= total else 0

    conn.execute("UPDATE debts SET paid=?, is_closed=? WHERE id=?", (new_paid, is_closed, debt_id))
    conn.commit()
    conn.close()

    status = "🎉 To'liq to'landi!" if is_closed else f"Qolgan: `{total - new_paid:,.0f}` so'm"
    await update.message.reply_text(
        f"✅ *To'lov amalga oshirildi!*\n\n"
        f"👤 Kishi: {name}\n"
        f"💰 To'langan: `{pay_amount:,.0f}` so'm\n"
        f"{status}",
        parse_mode="Markdown",
        reply_markup=main_keyboard()
    )
    return MAIN_MENU

# ===================== HISOBOT =====================
async def show_report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conn = get_conn()

    income = conn.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id=? AND type='income'", (user_id,)
    ).fetchone()[0] or 0

    expense = conn.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id=? AND type='expense'", (user_id,)
    ).fetchone()[0] or 0

    # Oxirgi 5 ta tranzaksiya
    recent = conn.execute(
        "SELECT type, amount, description, date FROM transactions WHERE user_id=? ORDER BY id DESC LIMIT 5",
        (user_id,)
    ).fetchall()

    conn.close()

    balance = income - expense
    balance_emoji = "🟢" if balance >= 0 else "🔴"

    text = (
        f"📊 *Umumiy Hisobot*\n\n"
        f"💵 Jami kirim: `{income:,.0f}` so'm\n"
        f"💸 Jami chiqim: `{expense:,.0f}` so'm\n"
        f"{balance_emoji} Balans: `{balance:,.0f}` so'm\n\n"
        f"📋 *Oxirgi 5 ta amal:*\n"
    )

    if recent:
        for t in recent:
            ttype, amount, desc, date = t
            emoji = "💵" if ttype == "income" else "💸"
            sign = "+" if ttype == "income" else "-"
            text += f"{emoji} {sign}`{amount:,.0f}` — {desc} ({date[:10]})\n"
    else:
        text += "Hali hech narsa yo'q.\n"

    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_keyboard())
    return MAIN_MENU

# ===================== QARZLAR RO'YXATI =====================
async def show_debts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conn = get_conn()

    bergan = conn.execute(
        "SELECT name, amount, paid FROM debts WHERE user_id=? AND type='bergan' AND is_closed=0",
        (user_id,)
    ).fetchall()

    olgan = conn.execute(
        "SELECT name, amount, paid FROM debts WHERE user_id=? AND type='olgan' AND is_closed=0",
        (user_id,)
    ).fetchall()

    conn.close()

    text = "📋 *Qarzlar Ro'yxati*\n\n"

    text += "📤 *Men berganlarim (menga qaytarish kerak):*\n"
    if bergan:
        total_bergan = 0
        for b in bergan:
            name, amount, paid = b
            remaining = amount - paid
            total_bergan += remaining
            text += f"  👤 {name}: `{remaining:,.0f}` so'm\n"
        text += f"  📌 Jami: `{total_bergan:,.0f}` so'm\n"
    else:
        text += "  Yo'q ✅\n"

    text += "\n📥 *Men olganlarim (men qaytarish kerak):*\n"
    if olgan:
        total_olgan = 0
        for o in olgan:
            name, amount, paid = o
            remaining = amount - paid
            total_olgan += remaining
            text += f"  👤 {name}: `{remaining:,.0f}` so'm\n"
        text += f"  📌 Jami: `{total_olgan:,.0f}` so'm\n"
    else:
        text += "  Yo'q ✅\n"

    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_keyboard())
    return MAIN_MENU

# ===================== BUGUNGI HISOBOT =====================
async def today_report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_conn()

    income = conn.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id=? AND type='income' AND date LIKE ?",
        (user_id, f"{today}%")
    ).fetchone()[0] or 0

    expense = conn.execute(
        "SELECT SUM(amount) FROM transactions WHERE user_id=? AND type='expense' AND date LIKE ?",
        (user_id, f"{today}%")
    ).fetchone()[0] or 0

    txns = conn.execute(
        "SELECT type, amount, description, date FROM transactions WHERE user_id=? AND date LIKE ? ORDER BY id DESC",
        (user_id, f"{today}%")
    ).fetchall()

    conn.close()

    balance = income - expense
    balance_emoji = "🟢" if balance >= 0 else "🔴"

    text = (
        f"🗓 *Bugungi Hisobot ({today})*\n\n"
        f"💵 Kirim: `{income:,.0f}` so'm\n"
        f"💸 Chiqim: `{expense:,.0f}` so'm\n"
        f"{balance_emoji} Balans: `{balance:,.0f}` so'm\n\n"
    )

    if txns:
        text += "📋 *Bugungi amallar:*\n"
        for t in txns:
            ttype, amount, desc, date = t
            emoji = "💵" if ttype == "income" else "💸"
            sign = "+" if ttype == "income" else "-"
            text += f"{emoji} {sign}`{amount:,.0f}` — {desc} ({date[11:16]})\n"
    else:
        text += "Bugun hech narsa kiritilmagan."

    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_keyboard())
    return MAIN_MENU

# ===================== BEKOR QILISH =====================
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Bekor qilindi.", reply_markup=main_keyboard())
    return MAIN_MENU

# ===================== ASOSIY =====================
def main():
    init_db()

    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            MAIN_MENU: [
                MessageHandler(filters.Regex("^➕ Kirim qo'shish$"), add_income_start),
                MessageHandler(filters.Regex("^➖ Chiqim qo'shish$"), add_expense_start),
                MessageHandler(filters.Regex("^🤝 Qarz qo'shish$"), add_debt_start),
                MessageHandler(filters.Regex("^✅ Qarz to'lash$"), pay_debt_start),
                MessageHandler(filters.Regex("^📊 Hisobot$"), show_report),
                MessageHandler(filters.Regex("^📋 Qarzlar ro'yxati$"), show_debts),
                MessageHandler(filters.Regex("^🗓 Bugungi hisobot$"), today_report),
            ],
            ADD_INCOME_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_income_amount)],
            ADD_INCOME_DESC: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_income_desc)],
            ADD_EXPENSE_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_expense_amount)],
            ADD_EXPENSE_DESC: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_expense_desc)],
            ADD_DEBT_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_debt_type)],
            ADD_DEBT_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_debt_name)],
            ADD_DEBT_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_debt_amount)],
            ADD_DEBT_NOTE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_debt_note)],
            PAY_DEBT_SELECT: [MessageHandler(filters.TEXT & ~filters.COMMAND, pay_debt_select)],
            PAY_DEBT_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, pay_debt_amount)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)

    print("✅ Bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()
