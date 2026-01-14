import logging
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from telegram import ReplyKeyboardRemove
from services.service import (
    send_first_track, 
    delete_previous_message, 
    send_next_track, 
    rate_current_track
)

logger = logging.getLogger(__name__)

MUSIC = 1

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Старт диалога"""
    logger.info(f"Пользователь {update.effective_user.id} запустил бота")
    
    context.user_data.clear()
    
    await update.message.reply_text(
        "🎵 Добро пожаловать в музыкального бота!\n\n"
        "Используйте кнопки под треком для управления или команды:\n"
        "/like - нравится\n"
        "/dislike - не нравится\n"
        "/next - следующий трек\n\n"
        "Загружаю первый трек...",
        reply_markup=ReplyKeyboardRemove(),
    )
    
    await send_first_track(update, context)
    return MUSIC

async def handle_button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки плеера"""
    query = update.callback_query
    await query.answer()
    
    action = query.data
    
    if action in ['like', 'dislike']:

        rating_data = await rate_current_track(update, context, action)
        
        # Здесь можно в бд данные об оценке передать

        if rating_data:
            logger.info(f"Оценка для БД: {rating_data}")
        
        # Если дизлайк - переключаем трек
        if action == 'dislike':
            await delete_previous_message(context, query.message.chat_id)
            await send_next_track(update, context)
    
    elif action == 'next':
        await delete_previous_message(context, query.message.chat_id)
        await send_next_track(update, context)

# Команды для лайков и дизлайков
async def like_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /like - оценка трека как понравившегося"""
    
    rating_data = await rate_current_track(update, context, 'like')
    
    if rating_data:
        # Здесь можно передать rating_data в функцию для сохранения в БД
        # Пример: save_to_db(rating_data)
        logger.info(f"Команда /like: {rating_data}")
    else:
        await update.message.reply_text("⚠️ Нет активного трека. Используйте /start")

async def dislike_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /dislike - оценка трека как непонравившегося"""
    
    rating_data = await rate_current_track(update, context, 'dislike')
    
    if rating_data:
        # Здесь можно передать rating_data в функцию для сохранения в БД
        # Пример: save_to_db(rating_data)
        logger.info(f"Команда /dislike: {rating_data}")
        
        # Переключаем на следующий трек
        await delete_previous_message(context, update.message.chat_id)
        await send_next_track(update, context)
    else:
        await update.message.reply_text("⚠️ Нет активного трека. Используйте /start")

async def next_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /next - следующий трек"""
    await delete_previous_message(context, update.message.chat_id)
    await send_next_track(update, context)

# Для регистрации команд
def get_command_handlers():
    """Возвращает список обработчиков команд"""
    return [
        CommandHandler("like", like_command),
        CommandHandler("dislike", dislike_command),
        CommandHandler("next", next_command),
        CommandHandler("start", start),
    ]