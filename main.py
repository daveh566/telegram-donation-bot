from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CallbackQueryHandler,
    CommandHandler,
    filters
)
from config import BOT_TOKEN, SUPER_ADMIN_ID
from database import cur, conn
from handlers.members import new_member
from handlers.donations import button_handler, receive_proof
from handlers.admin import admin_action, admin_panel


cur.execute("INSERT OR IGNORE INTO admins VALUES (?)", (SUPER_ADMIN_ID,))
conn.commit()


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, new_member))
    app.add_handler(CallbackQueryHandler(button_handler, pattern="submit"))
    app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, receive_proof))
    app.add_handler(CallbackQueryHandler(admin_action, pattern="approve|reject"))
    app.add_handler(CommandHandler("admin", admin_panel))

    print("🤖 Bot running...")
    app.run_polling()


if __name__ == "__main__":
    main()
