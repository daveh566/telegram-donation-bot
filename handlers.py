from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ChatPermissions
from telegram.ext import ContextTypes
from database import conn, cur


async def new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat

    for user in update.message.new_chat_members:
        cur.execute(
            "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
            (user.id, user.username)
        )
        conn.commit()

        await context.bot.restrict_chat_member(
            chat.id,
            user.id,
            ChatPermissions(can_send_messages=False)
        )

        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("💰 Submit M-Pesa Proof", callback_data="submit")]
        ])

        await context.bot.send_message(
            chat.id,
            f"👋 Welcome {user.first_name}\n\n"
            "🚫 Donation required before chatting.\n"
            "Tap below after donating.",
            reply_markup=keyboard
        )
