import os
import io
import logging
from pathlib import Path
from telegram import Update, InputFile
from telegram.ext import ContextTypes
from bot.keyboards import create_player_keyboard

logger = logging.getLogger(__name__)

def get_music_files() -> list:
    """Возвращает список mp3 файлов из папки services/data"""
    music_folder = Path("services/data")
    
    if not music_folder.exists() or not music_folder.is_dir():
        return []
    
    try:
        audio_extensions = ['.mp3', '.MP3', '.m4a', '.ogg', '.wav']
        audio_files = []
        
        for ext in audio_extensions:
            files = list(music_folder.glob(f"*{ext}"))
            audio_files.extend(files)
        
        mp3_files = sorted(audio_files, key=lambda x: x.name.lower())
        return [str(f.absolute()) for f in mp3_files]
        
    except Exception:
        return []

def get_track_by_index(index: int) -> dict:
    """
    Возвращает информацию о треке по индексу.
    """
    mp3_files = get_music_files()
    
    if not mp3_files or index < 0 or index >= len(mp3_files):
        return None
    
    track_path = mp3_files[index]
    track_name = os.path.basename(track_path)
    
    return {
        'path': track_path,
        'name': track_name,
        'display_name': os.path.splitext(track_name)[0],
        'index': index,
        'total': len(mp3_files)
    }

async def send_track(
    update: Update, 
    context: ContextTypes.DEFAULT_TYPE, 
    track_index: int = None
) -> dict:
    """
    Отправляет трек пользователю.
    """
    # Получаем текущий индекс или следующий трек
    if track_index is None:
        track_index = context.user_data.get('current_track_index', -1) + 1
    
    # Если индекс выходит за пределы, начинаем сначала
    mp3_files = get_music_files()
    if mp3_files and track_index >= len(mp3_files):
        track_index = 0
    
    # Получаем информацию о треке
    track_info = get_track_by_index(track_index)
    
    if not track_info:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="⚠️ Треки не найдены"
        )
        return None
    
    try:
        # Проверяем существование файла и его размер
        if not os.path.exists(track_info['path']) or os.path.getsize(track_info['path']) == 0:
            return None
        
        # Читаем файл
        with open(track_info['path'], 'rb') as f:
            audio_data = f.read()
        
        # Создаем поток из байтов
        audio_stream = io.BytesIO(audio_data)
        audio_stream.name = track_info['name']
        
        # Определяем chat_id
        if update.message:
            chat_id = update.message.chat_id
        elif update.callback_query:
            chat_id = update.callback_query.message.chat_id
        else:
            chat_id = update.effective_chat.id
        
        # Отправляем аудио
        message = await context.bot.send_audio(
            chat_id=chat_id,
            audio=InputFile(audio_stream, filename=track_info['name']),
            title=track_info['display_name'],
            caption=f"🎵 Трек {track_index + 1}/{track_info['total']}",
            reply_markup=create_player_keyboard(),
            read_timeout=30,
            write_timeout=30,
            connect_timeout=30
        )
        
        # Сохраняем информацию в context для будущих команд
        context.user_data['current_track'] = track_info
        context.user_data['current_track_index'] = track_index
        context.user_data['last_message_id'] = message.message_id
        
        return {
            **track_info,
            'message_id': message.message_id,
            'chat_id': chat_id
        }
        
    except Exception:
        return None

async def send_first_track(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправляет первый трек пользователю"""
    return await send_track(update, context, 0)

async def send_next_track(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправляет следующий трек"""
    current_index = context.user_data.get('current_track_index', -1)
    return await send_track(update, context, current_index + 1)

async def rate_current_track(update: Update, context: ContextTypes.DEFAULT_TYPE, rating: str) -> dict:
    """
    Оценивает текущий трек.
    rating: 'like' или 'dislike'
    
    Возвращает данные для сохранения в БД:
    - user_id: ID пользователя
    - track_data: информация о треке
    - rating: оценка
    """
    track_info = context.user_data.get('current_track')
    
    if not track_info:
        return None
    
    # Данные для передачи в БД
    rating_data = {
        'user_id': update.effective_user.id,
        'track_data': {
            'name': track_info['name'],
            'display_name': track_info['display_name'],
            'path': track_info['path'],
            'index': track_info['index']
        },
        'rating': rating,  # 'like' или 'dislike'
        'timestamp': update.effective_message.date.isoformat() if update.effective_message else None
    }
    
    return rating_data

async def delete_previous_message(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    """Удаляет предыдущее сообщение с треком"""
    last_message_id = context.user_data.get('last_message_id')
    
    if last_message_id:
        try:
            await context.bot.delete_message(
                chat_id=chat_id,
                message_id=last_message_id
            )
        except Exception:
            pass