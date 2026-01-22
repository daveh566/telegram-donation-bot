from telegram import Update, ChatPermissions
from telegram.ext import ContextTypes
from database import conn, cur, is_admin


async def admin_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    admin = query.from_user

    if not is_admin(admin.id):
        await query.answer("Unauthorized", show_alert=True)
        return

    action, user_id = query.data.split(":")
    user_id = int(user_id)
    chat_id = query.message.chat_id

    if action == "approve":
        await context.bot.restrict_chat_member(
            chat_id,
            user_id,
            ChatPermissions(can_send_messages=True)
        )
        cur.execute("UPDATE users SET approved=1 WHERE user_id=?", (user_id,))
        conn.commit()
        await query.edit_message_text("✅ User approved and unmuted.")

    elif action == "reject":
        await query.edit_message_text("❌ Donation rejected.")


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    cur.execute("SELECT COUNT(*) FROM users WHERE approved=0")
    pending = cur.fetchone()[0]

    await update.message.reply_text(
        f"🛠 Admin Panel\n\n"
        f"⏳ Pending approvals: {pending}"
    )
