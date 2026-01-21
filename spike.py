===============================

Telegram Admin Approval Bot

Tested for Termux + Python 3.12

Library: python-telegram-bot==20.7

===============================

import sqlite3 from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

======== CONFIG ========

BOT_TOKEN = "7756376632:AAFdH6uGmSBOKWjFJrJEvO_LMC6b8k2sfos" ADMIN_ID = 1944789569  # replace with your Telegram numeric ID

======== DATABASE ========

conn = sqlite3.connect("users.db", check_same_thread=False) cursor = conn.cursor()

cursor.execute( """ CREATE TABLE IF NOT EXISTS users ( user_id INTEGER PRIMARY KEY, status TEXT ) """ ) conn.commit()

======== HELPER FUNCTIONS ========

def get_status(user_id: int): cursor.execute("SELECT status FROM users WHERE user_id=?", (user_id,)) row = cursor.fetchone() return row[0] if row else None

def set_status(user_id: int, status: str): cursor.execute( "REPLACE INTO users (user_id, status) VALUES (?, ?)", (user_id, status) ) conn.commit()

======== COMMANDS ========

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE): user = update.effective_user status = get_status(user.id)

if status == "approved":
    await update.message.reply_text("✅ Aap approved ho. Bot use kar sakte ho.")
    return

if status == "pending":
    await update.message.reply_text("⏳ Aapka request pehle se pending hai.")
    return

set_status(user.id, "pending")

keyboard = [[
    InlineKeyboardButton("✅ Approve", callback_data=f"approve_{user.id}"),
    InlineKeyboardButton("❌ Reject", callback_data=f"reject_{user.id}")
]]

await context.bot.send_message(
    chat_id=ADMIN_ID,
    text=(
        "🛂 New Approval Request\n\n"
        f"👤 Name: {user.full_name}\n"
        f"🆔 ID: {user.id}"
    ),
    reply_markup=InlineKeyboardMarkup(keyboard)
)

await update.message.reply_text("⏳ Aapka request admin ko bhej diya gaya hai.")

async def admin_action(update: Update, context: ContextTypes.DEFAULT_TYPE): query = update.callback_query await query.answer()

if query.from_user.id != ADMIN_ID:
    await query.edit_message_text("❌ Aap admin nahi ho.")
    return

action, user_id = query.data.split("_")
user_id = int(user_id)

if action == "approve":
    set_status(user_id, "approved")
    await context.bot.send_message(user_id, "🎉 Aap approve ho gaye ho!")
    await query.edit_message_text(f"✅ User {user_id} approved")

elif action == "reject":
    set_status(user_id, "rejected")
    await context.bot.send_message(user_id, "❌ Aapka request reject ho gaya")
    await query.edit_message_text(f"🚫 User {user_id} rejected")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE): if get_status(update.effective_user.id) != "approved": await update.message.reply_text("❌ Aap approved nahi ho.") return

await update.message.reply_text(
    "ℹ️ Commands:\n"
    "/start – Start bot\n"
    "/help – Help"
)

async def approved_users(update: Update, context: ContextTypes.DEFAULT_TYPE): if update.effective_user.id != ADMIN_ID: return

cursor.execute("SELECT user_id FROM users WHERE status='approved'")
users = cursor.fetchall()

if not users:
    await update.message.reply_text("No approved users")
    return

text = "✅ Approved Users:\n" + "\n".join(str(u[0]) for u in users)
await update.message.reply_text(text)

async def pending_users(update: Update, context: ContextTypes.DEFAULT_TYPE): if update.effective_user.id != ADMIN_ID: return

cursor.execute("SELECT user_id FROM users WHERE status='pending'")
users = cursor.fetchall()

if not users:
    await update.message.reply_text("No pending users")
    return

text = "⏳ Pending Users:\n" + "\n".join(str(u[0]) for u in users)
await update.message.reply_text(text)

======== MAIN ========

def main(): app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_cmd))
app.add_handler(CommandHandler("approved", approved_users))
app.add_handler(CommandHandler("pending", pending_users))
app.add_handler(CallbackQueryHandler(admin_action))

print("🤖 Bot running...")
app.run_polling()

if name == "main": main()