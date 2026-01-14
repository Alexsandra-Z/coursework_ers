import logging
from telegram.ext import ApplicationBuilder, CallbackQueryHandler
from bot.bot import handle_button_callback, get_command_handlers
from bot.config import BOT_TOKEN

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

def run_bot():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Регистрируем команды
    command_handlers = get_command_handlers()
    for handler in command_handlers:
        app.add_handler(handler)
    
    # Регистрируем обработчик кнопок
    app.add_handler(CallbackQueryHandler(handle_button_callback))

    print("🤖 Бот запущен")
    app.run_polling()

if __name__ == "__main__":
    run_bot()