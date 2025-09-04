from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from config import CASTES

def get_main_menu(user_status=None, user_caste=None):
    """Главное меню бота с персонализацией"""
    keyboard_layout = []
    
    if user_status == 'verified':
        keyboard_layout.extend([
            [KeyboardButton(text="👤 Мой профиль"), KeyboardButton(text="📊 Статистика клана")],
            [KeyboardButton(text="💬 Чат касты"), KeyboardButton(text="📚 Ресурсы касты")],
            [KeyboardButton(text="❓ Помощь"), KeyboardButton(text="👥 Администрация")]
        ])
    else:
        keyboard_layout.extend([
            [KeyboardButton(text="🚀 Вступить в клан")],
            [KeyboardButton(text="ℹ️ Информация"), KeyboardButton(text="📊 Мой статус")],
            [KeyboardButton(text="❓ Помощь"), KeyboardButton(text="👥 Администрация")]
        ])
    
    # Админ панель только для администраторов (скрыта от обычных пользователей)
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=keyboard_layout,
        resize_keyboard=True,
        one_time_keyboard=False
    )
    return keyboard

def get_castes_keyboard():
    """Клавиатура выбора касты"""
    keyboard = []
    
    # Разбиваем касты по 2 в ряд для удобства
    caste_items = list(CASTES.items())
    for i in range(0, len(caste_items), 2):
        row = []
        for j in range(2):
            if i + j < len(caste_items):
                caste_id, caste_data = caste_items[i + j]
                row.append(InlineKeyboardButton(
                    text=caste_data['name'],
                    callback_data=f"caste_{caste_id}"
                ))
        keyboard.append(row)
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_caste_info_keyboard(caste_id: str):
    """Клавиатура для информации о касте"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Выбрать эту касту", callback_data=f"select_{caste_id}")],
        [InlineKeyboardButton(text="🔙 Назад к выбору", callback_data="back_to_castes")]
    ])
    return keyboard

def get_test_keyboard(options: list, question_num: int):
    """Клавиатура для вопросов теста"""
    keyboard = []
    for i, option in enumerate(options):
        keyboard.append([InlineKeyboardButton(
            text=f"{chr(65 + i)}. {option}",
            callback_data=f"answer_{question_num}_{i}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_test_result_keyboard(passed: bool):
    """Клавиатура результатов теста"""
    if passed:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎉 Отлично!", callback_data="test_passed")]
        ])
    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Пересдать тест", callback_data="retake_test")],
            [InlineKeyboardButton(text="🔙 Выбрать другую касту", callback_data="back_to_castes")]
        ])
    return keyboard

def get_admin_keyboard():
    """Расширенная клавиатура для админ-панели"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👥 Пользователи", callback_data="admin_users"),
            InlineKeyboardButton(text="📝 Заявки", callback_data="admin_pending")
        ],
        [
            InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats"),
            InlineKeyboardButton(text="🔍 Поиск", callback_data="admin_search")
        ],
        [
            InlineKeyboardButton(text="📈 Аналитика", callback_data="admin_analytics"),
            InlineKeyboardButton(text="⚙️ Настройки", callback_data="admin_settings")
        ],
        [
            InlineKeyboardButton(text="📢 Рассылка", callback_data="admin_broadcast"),
            InlineKeyboardButton(text="🗂️ Экспорт", callback_data="admin_export")
        ],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
    ])
    return keyboard

def get_user_management_keyboard():
    """Клавиатура для управления пользователями"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Верифицированные", callback_data="users_verified"),
            InlineKeyboardButton(text="⏳ На проверке", callback_data="users_pending")
        ],
        [
            InlineKeyboardButton(text="❌ Отклоненные", callback_data="users_declined"),
            InlineKeyboardButton(text="👤 Все", callback_data="users_all")
        ],
        [
            InlineKeyboardButton(text="🎯 По кастам", callback_data="users_by_caste"),
            InlineKeyboardButton(text="📅 По дате", callback_data="users_by_date")
        ],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")]
    ])
    return keyboard

def get_analytics_keyboard():
    """Клавиатура для аналитики"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 Общая статистика", callback_data="analytics_general"),
            InlineKeyboardButton(text="🎯 По кастам", callback_data="analytics_castes")
        ],
        [
            InlineKeyboardButton(text="📈 Динамика регистраций", callback_data="analytics_registrations"),
            InlineKeyboardButton(text="⏱️ Время тестов", callback_data="analytics_test_times")
        ],
        [
            InlineKeyboardButton(text="🏆 Достижения", callback_data="analytics_achievements"),
            InlineKeyboardButton(text="📝 Качество ответов", callback_data="analytics_answers")
        ],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")]
    ])
    return keyboard

def get_broadcast_keyboard():
    """Клавиатура для рассылки"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📢 Всем пользователям", callback_data="broadcast_all"),
            InlineKeyboardButton(text="✅ Верифицированным", callback_data="broadcast_verified")
        ],
        [
            InlineKeyboardButton(text="⏳ Ожидающим", callback_data="broadcast_pending"),
            InlineKeyboardButton(text="🎯 По касте", callback_data="broadcast_caste")
        ],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")]
    ])
    return keyboard

def get_verification_keyboard(user_id: int):
    """Клавиатура для верификации пользователя"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Одобрить", callback_data=f"approve_{user_id}")],
        [InlineKeyboardButton(text="❌ Отклонить", callback_data=f"decline_{user_id}")],
        [InlineKeyboardButton(text="👤 Профиль", callback_data=f"profile_{user_id}")]
    ])
    return keyboard

def get_age_confirmation_keyboard():
    """Клавиатура подтверждения возраста"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Да, мне есть 16 лет", callback_data="age_confirmed")],
        [InlineKeyboardButton(text="❌ Нет, мне меньше 16", callback_data="age_denied")]
    ])
    return keyboard

def get_faq_keyboard():
    """Клавиатура для FAQ"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔥 Общие вопросы", callback_data="faq_general")],
        [InlineKeyboardButton(text="🏛️ О кастах", callback_data="faq_castes")],
        [InlineKeyboardButton(text="📝 О тестировании", callback_data="faq_testing")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="faq_back")]
    ])
    return keyboard

def get_progress_bar(current_step, total_steps):
    """Создает визуальный прогресс-бар"""
    filled = "🟩" * current_step
    empty = "⬜" * (total_steps - current_step)
    return f"{filled}{empty} {current_step}/{total_steps}"

def get_back_keyboard():
    """Клавиатура с кнопкой назад"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="go_back")]
    ])
    return keyboard
