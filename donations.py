import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database import conn, cur
from config import SUPER_ADMIN_ID, APPROVAL_TIMEOUT_MINUTES


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "submit":
        context.user_data["awaiting_proof"] = True
        await query.message.reply_text(
            "📤 Send your M-Pesa proof now:\n"
            "• Screenshot OR\n"
            "• Transaction code"
        )


async def receive_proof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("awaiting_proof"):
        return

    user = update.effective_user
    proof = update.message.text or "📸 Screenshot submitted"

    cur.execute(
        "INSERT INTO donations VALUES (?, ?, ?)",
        (user.id, proof, datetime.utcnow().isoformat())
    )
    conn.commit()

    context.user_data["awaiting_proof"] = False

    buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Approve", callback_data=f"approve:{user.id}"),
            InlineKeyboardButton("❌ Reject", callback_data=f"reject:{user.id}")
        ]
    ])

    await context.bot.send_message(
        SUPER_ADMIN_ID,
        f"💰 Donation Proof Submitted\n\n"
        f"👤 @{user.username}\n"
        f"🧾 {proof}",
        reply_markup=buttons
    )

    await update.message.reply_text(
        "✅ Proof received.\n"
        "⏳ Awaiting admin approval."
    )

    asyncio.create_task(timeout_check(user.id))


async def timeout_check(user_id: int):
    await asyncio.sleep(APPROVAL_TIMEOUT_MINUTES * 60)
    cur.execute("SELECT approved FROM users WHERE user_id=?", (user_id,))
    row = cur.fetchone()
    if row and row[0] == 0:
        pass
