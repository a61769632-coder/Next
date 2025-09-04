import asyncio
import logging
import random
import csv
import io
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram import F
from aiogram.utils.markdown import hbold, hcode

from config import BOT_TOKEN, ADMIN_IDS, CASTES, MIN_AGE, MAX_AGE, PASSING_SCORE, POINTS_PER_QUESTION, QUESTIONS_PER_TEST, ADMINS_INFO, REGISTRATION_STEPS, FAQ_DATA, MOTIVATIONAL_QUOTES, ACHIEVEMENTS, REMINDER_DELAY_HOURS, INVITE_LINK
from database import Database
from keyboards import *
from states import RegistrationStates, TestStates, AdminStates
from test_data import get_test_questions

# Настройка логирования с корректной кодировкой
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Инициализация базы данных
db = Database(
    users_file='data/users.json', 
    tests_file='data/tests.json', 
    pending_file='data/pending_verification.json',
    access_db_path=r"C:\Users\Адмін\Desktop\Новая папка (4)\бд для бота.accdb"
)

@dp.message(Command("start"))
async def start_handler(message: Message, state: FSMContext):
    """Обработчик команды /start"""
    
    user = await db.get_user(message.from_user.id)
    
    if user and user.get('status') == 'verified':
        caste_name = CASTES[user['caste']]['name']
        personalized_greeting = f"🎉 С возвращением, {user.get('first_name', 'боец')}!\n\n"
        personalized_greeting += f"👤 **Ваш статус в клане Next:**\n"
        personalized_greeting += f"🎯 Каста: {caste_name}\n"
        personalized_greeting += f"✅ Статус: Верифицирован\n"
        personalized_greeting += f"📅 Член клана с: {user.get('registered_at', 'неизвестно')[:10]}\n\n"
        personalized_greeting += f"Добро пожаловать в элитное сообщество! 🔥"
        
        await message.answer(
            personalized_greeting,
            reply_markup=get_main_menu(user_status='verified', user_caste=user['caste'])
        )
        return
    
    welcome_text = """
🔥 **ДОБРО ПОЖАЛОВАТЬ В КЛАН NEXT** 🔥

Ты попал в элитное сообщество, где каждый боец имеет свою специализацию и роль. 

🎯 **Что тебя ждет:**
• 13 уникальных каст с разными навыками
• Система тестирования и верификации  
• Возможность развиваться в выбранном направлении
• Участие в операциях клана

⚡ **Правила вступления:**
• Возраст от 16 до 25 лет
• Прохождение теста по выбранной касте
• Соблюдение дисциплины и субординации

Готов начать свой путь в клане Next?
    """
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_menu()
    )

@dp.message(F.text == "🚀 Вступить в клан")
async def join_clan_handler(message: Message, state: FSMContext):
    """Начало процесса вступления в клан"""
    
    user = await db.get_user(message.from_user.id)
    
    if user and user.get('status') == 'verified':
        await message.answer("Вы уже являетесь членом клана!")
        return
    
    await message.answer(
        "🔍 **ПРОВЕРКА КАНДИДАТА**\n\n"
        "Для вступления в клан Next необходимо подтвердить возраст.\n"
        "Минимальный возраст: 16 лет\n"
        "Максимальный возраст: 25 лет\n\n"
        "Подтверждаете ли вы, что вам есть 16 лет?",
        reply_markup=get_age_confirmation_keyboard()
    )

@dp.callback_query(F.data == "age_confirmed")
async def age_confirmed_handler(callback: CallbackQuery, state: FSMContext):
    """Подтверждение возраста"""
    progress = get_progress_bar(2, 5)
    await callback.message.edit_text(
        f"✅ Возраст подтвержден!\n\n"
        f"📊 Прогресс регистрации:\n{progress}\n"
        f"**Шаг 2/5: Указание возраста**\n\n"
        f"Теперь укажите ваш точный возраст (число):"
    )
    await state.set_state(RegistrationStates.waiting_for_age)
    await callback.answer()

@dp.callback_query(F.data == "age_denied")
async def age_denied_handler(callback: CallbackQuery):
    """Отказ по возрасту"""
    await callback.message.edit_text(
        "❌ К сожалению, вы не подходите по возрасту для вступления в клан Next.\n"
        "Возвращайтесь, когда вам исполнится 16 лет!"
    )
    await callback.answer()

@dp.message(StateFilter(RegistrationStates.waiting_for_age))
async def age_input_handler(message: Message, state: FSMContext):
    """Обработка ввода возраста"""
    try:
        age = int(message.text)
        
        if age < MIN_AGE:
            await message.answer(f"❌ Минимальный возраст для вступления: {MIN_AGE} лет")
            return
        
        if age > MAX_AGE:
            await message.answer(f"❌ Максимальный возраст для вступления: {MAX_AGE} лет")
            return
        
        await state.update_data(age=age)
        progress = get_progress_bar(3, 5)
        await message.answer(
            f"✅ Возраст принят!\n\n"
            f"📊 Прогресс регистрации:\n{progress}\n"
            f"**Шаг 3/5: Год вступления в КМ**\n\n"
            f"Теперь укажите год вступления в КМ (например: 2023):"
        )
        await state.set_state(RegistrationStates.waiting_for_km_year)
        
    except ValueError:
        await message.answer("❌ Пожалуйста, введите возраст числом")

@dp.message(StateFilter(RegistrationStates.waiting_for_km_year))
async def km_year_input_handler(message: Message, state: FSMContext):
    """Обработка года вступления в КМ"""
    try:
        km_year = int(message.text)
        current_year = datetime.now().year
        
        if km_year < 2020 or km_year > current_year:
            await message.answer(f"❌ Год должен быть между 2020 и {current_year}")
            return
        
        await state.update_data(km_year=km_year)
        
        progress = get_progress_bar(4, 5)
        castes_text = f"📊 Прогресс регистрации:\n{progress}\n"
        castes_text += f"**Шаг 4/5: Выбор касты**\n\n"
        castes_text += "🏛️ **ВЫБЕРИТЕ СВОЮ КАСТУ**\n\n"
        castes_text += "Каждая каста имеет свою специализацию и требования:\n\n"
        
        for caste_id, caste_data in CASTES.items():
            castes_text += f"{caste_data['name']}\n"
            castes_text += f"└ {caste_data['description']}\n\n"
        
        await message.answer(
            castes_text,
            reply_markup=get_castes_keyboard()
        )
        await state.set_state(RegistrationStates.choosing_caste)
        
    except ValueError:
        await message.answer("❌ Пожалуйста, введите год числом")

@dp.callback_query(F.data.startswith("caste_"))
async def caste_info_handler(callback: CallbackQuery, state: FSMContext):
    """Показ информации о касте"""
    caste_id = callback.data.split("_")[1]
    caste_data = CASTES[caste_id]
    
    # Проверяем возрастные ограничения
    user_data = await state.get_data()
    user_age = user_data.get('age', 0)
    
    age_check = ""
    if user_age < caste_data.get('min_age', MIN_AGE):
        age_check = f"❌ Минимальный возраст для этой касты: {caste_data.get('min_age', MIN_AGE)} лет"
    elif user_age > caste_data.get('max_age', MAX_AGE):
        age_check = f"❌ Максимальный возраст для этой касты: {caste_data.get('max_age', MAX_AGE)} лет"
    else:
        age_check = "✅ Возраст подходит"
    
    verification_type = "🤖 Автоматическая" if caste_data['auto_verify'] else "👤 Ручная проверка"
    
    info_text = f"""
🎯 **{caste_data['name']}**

📋 **Описание:**
{caste_data['description']}

📊 **Параметры:**
• Возраст: {caste_data.get('min_age', MIN_AGE)}-{caste_data.get('max_age', MAX_AGE)} лет
• Вопросов в тесте: {caste_data['test_questions']}
• Верификация: {verification_type}

{age_check}
    """
    
    keyboard = get_caste_info_keyboard(caste_id) if "✅" in age_check else InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад к выбору", callback_data="back_to_castes")]
    ])
    
    await callback.message.edit_text(info_text, reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data == "back_to_castes")
async def back_to_castes_handler(callback: CallbackQuery):
    """Возврат к выбору каст"""
    castes_text = "🏛️ **ВЫБЕРИТЕ СВОЮ КАСТУ**\n\n"
    
    for caste_id, caste_data in CASTES.items():
        castes_text += f"{caste_data['name']}\n"
        castes_text += f"└ {caste_data['description']}\n\n"
    
    await callback.message.edit_text(
        castes_text,
        reply_markup=get_castes_keyboard()
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("select_"))
async def select_caste_handler(callback: CallbackQuery, state: FSMContext):
    """Выбор касты и начало тестирования"""
    caste_id = callback.data.split("_")[1]
    caste_data = CASTES[caste_id]
    
    await state.update_data(selected_caste=caste_id)
    
    # Получаем случайные вопросы для теста
    all_questions = get_test_questions(caste_id)
    num_questions = QUESTIONS_PER_TEST
    test_questions = random.sample(all_questions, min(num_questions, len(all_questions)))
    
    await state.update_data(
        test_questions=test_questions,
        current_question=0,
        user_answers=[],
        test_start_time=datetime.now().isoformat()
    )
    
    progress = get_progress_bar(5, 5)
    
    # Получаем мотивационную цитату для касты
    quotes = MOTIVATIONAL_QUOTES.get(caste_id, MOTIVATIONAL_QUOTES['default'])
    motivational_quote = random.choice(quotes)
    
    await callback.message.edit_text(
        f"📊 Прогресс регистрации:\n{progress}\n"
        f"**Шаг 5/5: Прохождение теста**\n\n"
        f"🎯 **ТЕСТИРОВАНИЕ - {caste_data['name']}**\n\n"
        f"✨ {motivational_quote}\n\n"
        f"Вам предстоит ответить на {num_questions} открытых вопросов.\n"
        f"Отвечайте развернуто, своими словами.\n"
        f"Ваши ответы будут проверены администраторами.\n\n"
        f"💡 **Подсказка:** Используйте свои знания и опыт, можно обращаться к интернету.\n\n"
        f"Готовы начать тест?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Начать тест", callback_data="start_test")]
        ])
    )
    await state.set_state(RegistrationStates.taking_test)
    await callback.answer()

@dp.callback_query(F.data == "start_test")
async def start_test_handler(callback: CallbackQuery, state: FSMContext):
    """Начало прохождения теста"""
    # Сохраняем время начала теста
    await state.update_data(test_start_time=datetime.now().isoformat())
    await show_question(callback.message, state, callback_query=callback)
    await callback.answer()

async def show_question(message: Message, state: FSMContext, callback_query=None):
    """Показ вопроса теста"""
    data = await state.get_data()
    questions = data.get('test_questions', [])
    current = data.get('current_question', 0)
    
    # Если вопросы не загружены, загружаем их
    if not questions:
        caste_id = data.get('selected_caste')
        if caste_id:
            all_questions = get_test_questions(caste_id)
            if all_questions:
                questions = random.sample(all_questions, min(QUESTIONS_PER_TEST, len(all_questions)))
            await state.update_data(test_questions=questions)
        else:
            await message.edit_text("❌ Ошибка: не удалось загрузить вопросы для теста")
            return
    
    if not questions or current >= len(questions):
        # Тест завершен - отправляем новое сообщение вместо редактирования
        if callback_query:
            await finish_test_with_new_message(callback_query.message, state)
        else:
            await finish_test_with_new_message(message, state)
        return
    
    question = questions[current]
    progress = f"Вопрос {current + 1} из {len(questions)}"
    
    # Добавляем процент прохождения теста
    percentage = round((current / len(questions)) * 100)
    progress_bar = "🟩" * (current) + "⬜" * (len(questions) - current)
    
    question_text = f"📝 **{progress}** | {percentage}% завершено\n"
    question_text += f"📊 {progress_bar}\n\n"
    question_text += f"**{question}**\n\n"
    
    question_text += "💬 Напишите ваш ответ в следующем сообщении:"
    
    await message.edit_text(question_text)

@dp.message(StateFilter(RegistrationStates.taking_test))
async def answer_handler(message: Message, state: FSMContext):
    """Обработка текстового ответа на вопрос"""
    data = await state.get_data()
    questions = data.get('test_questions', [])
    current = data.get('current_question', 0)
    user_answers = data.get('user_answers', [])
    
    # Проверяем что current не выходит за границы массива
    if current >= len(questions):
        logger.error(f"answer_handler: current question index {current} out of range for {len(questions)} questions")
        return
    
    # Сохраняем ответ пользователя
    user_answers.append({
        'question': questions[current],
        'answer': message.text
    })
    
    # Обновляем данные
    await state.update_data(user_answers=user_answers)
    
    # Показываем кнопку "Далее" с прогрессом
    progress = f"Вопрос {current + 1} из {len(questions)}"
    percentage = round(((current + 1) / len(questions)) * 100)
    progress_bar = "🟩" * (current + 1) + "⬜" * (len(questions) - current - 1)
    
    await message.answer(
        f"✅ Ответ принят!\n\n"
        f"📝 {progress} | {percentage}% завершено\n"
        f"📊 {progress_bar}\n\n"
        f"Вопрос: {questions[current]}\n"
        f"Ваш ответ: {message.text}\n\n"
        f"Нажмите кнопку для продолжения:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➡️ Далее", callback_data="next_question")]
        ])
    )

@dp.callback_query(F.data == "next_question")
async def next_question_handler(callback: CallbackQuery, state: FSMContext):
    """Переход к следующему вопросу"""
    data = await state.get_data()
    current = data.get('current_question', 0)
    
    # Переходим к следующему вопросу
    await state.update_data(current_question=current + 1)
    
    await show_question(callback.message, state, callback_query=callback)
    await callback.answer()

async def finish_test_with_new_message(message: Message, state: FSMContext):
    """Завершение теста с отправкой нового сообщения"""
    data = await state.get_data()
    user_answers = data.get('user_answers', [])
    test_start_time = data.get('test_start_time')
    caste_id = data.get('selected_caste')
    # Достаем ранее введенные данные регистрации
    age = data.get('age')
    km_year = data.get('km_year')
    caste_id = data.get('selected_caste')
    
    from aiogram.types import Message, CallbackQuery

    user = message.from_user

    if not user:
        logger.error("finish_test_with_new_message: user is None")
        return

    logger.info(
        f"finish_test_with_new_message: calling save_test_result user_id={user.id}, username={user.username}, first_name={user.first_name}, caste={caste_id}, total={len(user_answers)}"
    )

    # Вычисляем длительность теста
    test_duration = None
    if test_start_time:
        test_duration = (datetime.now() - datetime.fromisoformat(test_start_time)).total_seconds() / 60

    test_result = {
        'user_id': user.id,
        'caste': caste_id,
        'answers': user_answers,
        'submitted_at': datetime.now().isoformat(),
        'duration_minutes': test_duration
    }

    # Сохраняем результат теста
    try:
        await db.save_test_result(user.id, caste_id, test_result)
        logger.info("finish_test_with_new_message: save_test_result completed")
    except Exception as e:
        logger.exception(f"finish_test_with_new_message: save_test_result failed: {e}")

    # Обновляем данные пользователя с результатами теста
    user_data = {
        'user_id': user.id,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'age': age,
        'km_year': km_year,
        'selected_caste': caste_id,
        'test_answers': user_answers,
        'test_completed_at': datetime.now().isoformat(),
        'test_duration_minutes': test_duration,
        'status': 'pending_verification'
    }

    try:
        logger.info(f"finish_test_with_new_message: calling update_user user_id={user.id}")
        await db.update_user(user.id, user_data)
        logger.info("finish_test_with_new_message: update_user completed")
    except Exception as e:
        logger.exception(f"finish_test_with_new_message: update_user failed: {e}")

    # Добавляем пользователя в очередь верификации
    try:
        logger.info(
            f"finish_test_with_new_message: calling add_pending_verification user_id={user.id}, caste={caste_id}"
        )
        await db.add_pending_verification(user.id, caste_id, user_data)
        logger.info("finish_test_with_new_message: add_pending_verification completed")
    except Exception as e:
        logger.exception(f"finish_test_with_new_message: add_pending_verification failed: {e}")
    
    # Уведомляем пользователя о завершении теста
    duration_text = f"\n⏱️ Время прохождения: {int(test_duration)} минут" if test_duration else ""
    
    # Формируем достижения
    achievements = []
    achievements.append("📝 Испытание пройдено\n   Успешно завершили тестирование по выбранной касте")
    if test_duration is not None and test_duration < 15:
        achievements.append("⚡ Быстрый ученик\n   Завершили тест менее чем за 15 минут")
    
    achievements_text = f"\n\n🏆 **ПОЛУЧЕНЫ ДОСТИЖЕНИЯ:**\n" + "\n".join(achievements)
    
    completion_text = f"""🎉 **ТЕСТ ЗАВЕРШЕН!**

✅ Вы успешно ответили на все вопросы!{duration_text}
📝 Ваши ответы отправлены на проверку администраторам.{achievements_text}

⏰ **Что дальше?**
• Ожидайте результатов проверки (1-3 дня)
• Администраторы оценят качество ваших ответов
• Вы получите уведомление о результатах

📞 **Контакты:** https://t.me/Madara_Oficial_bog (Основатель), @dadadads (Заместитель)

Удачи! 🍀"""
    
    try:
        await message.answer(completion_text)
    except Exception as e:
        logger.error(f"finish_test_with_new_message: failed to send completion message: {e}")
        # Отправляем короткое сообщение в случае ошибки
        try:
            short_text = "🎉 Тест завершен! Ваши ответы отправлены на проверку."
            await message.answer(short_text)
        except Exception as e2:
            logger.error(f"finish_test_with_new_message: failed to send short message: {e2}")
    
    # Очищаем состояние
    await state.clear()

async def finish_test(message_or_callback, state: FSMContext):
    """Завершение теста и сохранение результатов"""
    data = await state.get_data()
    user_answers = data.get('user_answers', [])
    test_start_time = data.get('test_start_time')
    caste_id = data.get('selected_caste')
    # Достаем ранее введенные данные регистрации
    age = data.get('age')
    km_year = data.get('km_year')
    caste_id = data.get('selected_caste')
    
    if not caste_id:
        logger.error("finish_test: no selected_caste found")
        return
    
    # Получаем правильный user объект
    from aiogram.types import Message, CallbackQuery
    
    if isinstance(message_or_callback, Message):
        user = message_or_callback.from_user
    elif isinstance(message_or_callback, CallbackQuery):
        user = message_or_callback.from_user
    else:
        logger.error("finish_test: cannot determine user from message_or_callback")
        return
    
    if not user:
        logger.error("finish_test: user is None")
        return
    
    
    # Вычисляем время прохождения теста
    test_duration = None
    if test_start_time:
        test_duration = (datetime.now() - datetime.fromisoformat(test_start_time)).total_seconds() / 60
    
    # Сохраняем результаты теста
    test_result = {
        'user_id': user.id,
        'caste': caste_id,
        'answers': user_answers,
        'submitted_at': datetime.now().isoformat(),
        'duration_minutes': test_duration
    }
    
    try:
        logger.info(
            f"finish_test: calling save_test_result user_id={user.id}, username={user.username}, first_name={user.first_name}, caste={caste_id}, total={len(user_answers)}"
        )
        await db.save_test_result(
            user.id,
            caste_id,
            0,  # score - будет установлен админом при проверке
            len(user_answers),  # total questions
            False  # passed - будет установлен админом при проверке
        )
        logger.info("finish_test: save_test_result completed")
    except Exception as e:
        logger.exception(f"finish_test: save_test_result failed: {e}")
    
    # Получаем данные пользователя для добавления в очередь верификации
    user_data = await db.get_user(user.id)
    if not user_data:
        # Создаем базовые данные пользователя если их нет
        user_data = {
            'user_id': user.id,
            'username': user.username or '',
            'first_name': user.first_name or 'Пользователь',
            'age': age,
            'km_year': km_year,
            'caste': caste_id,
            'status': 'pending',
            'registered_at': datetime.now().isoformat(),
            'test_answers': user_answers,
            'test_submitted_at': datetime.now().isoformat()
        }
        try:
            logger.info(f"finish_test: calling save_user user_id={user.id}")
            await db.save_user(user.id, user_data)
            logger.info("finish_test: save_user completed")
        except Exception as e:
            logger.exception(f"finish_test: save_user failed: {e}")
    else:
        # Обновляем существующие данные
        user_data.update({
            'username': user.username or user_data.get('username', ''),
            'first_name': user.first_name or user_data.get('first_name', 'Пользователь'),
            'age': age if age is not None else user_data.get('age'),
            'km_year': km_year if km_year is not None else user_data.get('km_year'),
            'caste': caste_id,
            'status': 'pending',
            'test_answers': user_answers,
            'test_submitted_at': datetime.now().isoformat()
        })
        try:
            logger.info(f"finish_test: calling update_user user_id={user.id}")
            await db.update_user(user.id, {
                'username': user.username or user_data.get('username', ''),
                'first_name': user.first_name or user_data.get('first_name', 'Пользователь'),
                'age': age if age is not None else user_data.get('age'),
                'km_year': km_year if km_year is not None else user_data.get('km_year'),
                'caste': caste_id,
                'status': 'pending',
                'test_answers': user_answers,
                'test_submitted_at': datetime.now().isoformat()
            })
            logger.info("finish_test: update_user completed")
        except Exception as e:
            logger.exception(f"finish_test: update_user failed: {e}")
    
    # Добавляем пользователя в очередь верификации
    try:
        logger.info(
            f"finish_test: calling add_pending_verification user_id={user.id}, caste={caste_id}"
        )
        await db.add_pending_verification(user.id, caste_id, user_data)
        logger.info("finish_test: add_pending_verification completed")
    except Exception as e:
        logger.exception(f"finish_test: add_pending_verification failed: {e}")
    
    # Уведомляем пользователя о завершении теста
    duration_text = f"\n⏱️ Время прохождения: {int(test_duration)} минут" if test_duration else ""
    
    # Формируем достижения
    achievements = []
    achievements.append("📝 Испытание пройдено\n   Успешно завершили тестирование по выбранной касте")
    if test_duration is not None and test_duration < 15:
        achievements.append("⚡ Быстрый ученик\n   Завершили тест менее чем за 15 минут")
    
    achievements_text = f"\n\n🏆 **ПОЛУЧЕНЫ ДОСТИЖЕНИЯ:**\n" + "\n".join(achievements)
    
    completion_text = f"""🎉 **ТЕСТ ЗАВЕРШЕН!**

✅ Вы успешно ответили на все вопросы!{duration_text}
📝 Ваши ответы отправлены на проверку администраторам.{achievements_text}

⏰ **Что дальше?**
• Ожидайте результатов проверки (1-3 дня)
• Администраторы оценят качество ваших ответов
• Вы получите уведомление о результатах

📞 **Контакты:** https://t.me/Madara_Oficial_bog (Основатель), @dadadads (Заместитель)

Удачи! 🍀"""
    
    try:
        if hasattr(message_or_callback, 'edit_text'):
            await message_or_callback.edit_text(completion_text)
        else:
            await message_or_callback.answer(completion_text)
    except Exception as e:
        logger.error(f"finish_test: failed to send completion message: {e}")
        # Отправляем короткое сообщение в случае ошибки
        try:
            short_text = "🎉 Тест завершен! Ваши ответы отправлены на проверку."
            if hasattr(message_or_callback, 'edit_text'):
                await message_or_callback.edit_text(short_text)
            else:
                await message_or_callback.answer(short_text)
        except Exception as e2:
            logger.error(f"finish_test: failed to send short message: {e2}")
    
    # Очищаем состояние
    await state.clear()

@dp.callback_query(F.data == "test_completed")
async def test_completed_handler(callback: CallbackQuery, state: FSMContext):
    """Обработка завершения теста"""
    await callback.message.edit_text(
        "✅ Спасибо! Ожидайте результатов проверки.\n"
        "Администраторы свяжутся с вами в ближайшее время."
    )
    await callback.answer()

# Админ функции через команды
@dp.message(Command("admin"))
async def admin_panel_handler(message: Message):
    """Обработчик админ панели (только для администраторов)"""
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Команда не найдена.")
        return
    
    try:
        # Получаем всех пользователей
        all_users = await db.get_all_users()
        total_users = len(all_users) if all_users else 0
        
        # Получаем пользователей на проверке
        pending_verifications = await db.get_pending_verifications()
        pending_users = len(pending_verifications) if pending_verifications else 0
        
        # Считаем верифицированных пользователей
        verified_users = 0
        if all_users:
            verified_users = len([u for u in all_users.values() if u.get('status') == 'verified'])
        
        logger.info(f"Admin stats: total={total_users}, pending={pending_users}, verified={verified_users}")
        
    except Exception as e:
        logger.error(f"Error getting admin statistics: {e}")
        # Пытаемся получить статистику по отдельности с детальным логированием
        total_users = 0
        pending_users = 0
        verified_users = 0
        
        try:
            all_users = await db.get_all_users()
            total_users = len(all_users) if all_users else 0
            logger.info(f"Successfully got total users: {total_users}")
        except Exception as e2:
            logger.error(f"Failed to get total users: {e2}")
            
        try:
            pending_verifications = await db.get_pending_verifications()
            pending_users = len(pending_verifications) if pending_verifications else 0
            logger.info(f"Successfully got pending users: {pending_users}")
        except Exception as e3:
            logger.error(f"Failed to get pending users: {e3}")
            
        try:
            all_users = await db.get_all_users()
            if all_users:
                verified_users = len([u for u in all_users.values() if u.get('status') == 'verified'])
            logger.info(f"Successfully got verified users: {verified_users}")
        except Exception as e4:
            logger.error(f"Failed to get verified users: {e4}")
    
    admin_info = f"""
🛠️ **АДМИНИСТРАТИВНАЯ ПАНЕЛЬ КЛАНА NEXT**

👋 Добро пожаловать, администратор!

📊 **Быстрая статистика:**
• Всего пользователей: {total_users}
• На проверке: {pending_users}
• Верифицированных: {verified_users}

🔧 Выберите действие:
    """
    
    await message.answer(admin_info, reply_markup=get_admin_keyboard())

# Обработчики админских callback'ов
@dp.callback_query(F.data == "admin_users")
async def admin_users_handler(callback: CallbackQuery):
    """Управление пользователями"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text(
        "👥 **УПРАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯМИ**\n\nВыберите категорию пользователей:",
        reply_markup=get_user_management_keyboard()
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_pending")
async def admin_pending_handler(callback: CallbackQuery):
    """Заявки на проверку"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    pending = await db.get_pending_verifications()
    
    if not pending:
        await callback.message.edit_text(
            "📝 **ЗАЯВКИ НА ПРОВЕРКУ**\n\n✅ Нет ожидающих заявок!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")]
            ])
        )
    else:
        text = "📝 **ЗАЯВКИ НА ПРОВЕРКУ**\n\n"
        keyboard_rows = []
        for user_id, data in pending.items():
            caste_name = CASTES.get(data.get('caste'), {}).get('name', 'Неизвестно')
            user_data = data.get('user_data', data)  # Поддержка разных структур данных
            first_name = user_data.get('first_name', data.get('first_name', 'Неизвестно'))
            username = user_data.get('username', data.get('username', 'нет'))
            age = user_data.get('age', data.get('age', 'нет'))
            
            text += f"👤 {first_name} (@{username})\n"
            text += f"🎯 Каста: {caste_name}\n"
            text += f"🆔 ID: {user_id}\n"
            text += f"🎂 Возраст: {age} лет\n\n"
            # Кнопка Подробнее для каждого пользователя
            keyboard_rows.append([
                InlineKeyboardButton(
                    text=f"📋 Подробнее — {first_name} (@{username})",
                    callback_data=f"pending_details:{user_id}"
                )
            ])
        # Кнопка Назад
        keyboard_rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")])
        keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
        
        await callback.message.edit_text(text, reply_markup=keyboard)
    
    await callback.answer()

@dp.callback_query(F.data.startswith("pending_details:"))
async def pending_details_handler(callback: CallbackQuery):
    """Подробности по заявке конкретного пользователя"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    try:
        user_id_str = callback.data.split(":", 1)[1]
        user_id = int(user_id_str)
    except Exception:
        await callback.answer("❌ Некорректные данные", show_alert=True)
        return
    
    pending = await db.get_pending_verifications()
    item = pending.get(str(user_id))
    if not item:
        await callback.answer("❌ Заявка не найдена или уже обработана", show_alert=True)
        # Вернемся к списку заявок
        await admin_pending_handler(callback)
        return
    
    caste_id = item.get('caste')
    caste_name = CASTES.get(caste_id, {}).get('name', caste_id or 'Неизвестно')
    user_data = item.get('user_data', item)
    first_name = user_data.get('first_name', 'Неизвестно')
    username = user_data.get('username', 'нет')
    age = user_data.get('age', 'нет')
    registered_at = user_data.get('registered_at', 'нет')
    test_answers = user_data.get('test_answers', [])
    
    text = (
        "🧾 **ПОДРОБНОСТИ ЗАЯВКИ**\n\n"
        f"👤 Имя: {first_name} (@{username})\n"
        f"🆔 ID: {user_id}\n"
        f"🎯 Каста: {caste_name}\n"
        f"🎂 Возраст: {age}\n"
        f"🕒 Зарегистрирован: {registered_at}\n\n"
    )
    if test_answers:
        text += "📝 **Ответы на тест:**\n"
        for i, qa in enumerate(test_answers, start=1):
            q = qa.get('question', 'Вопрос')
            a = qa.get('answer', '—')
            # Ограничим длину, чтобы не переполнить сообщение
            if len(a) > 800:
                a = a[:800] + "…"
            text += f"{i}. {q}\n   ➜ {a}\n\n"
    else:
        text += "📝 Ответы не найдены.\n\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Принять", callback_data=f"pending_accept:{user_id}")],
        [InlineKeyboardButton(text="❌ Отклонить", callback_data=f"pending_deny:{user_id}")],
        [InlineKeyboardButton(text="🔙 Назад к списку", callback_data="admin_pending")]
    ])
    
    # Guard: не редактировать если текст тот же
    if (callback.message.text or "") != text:
        try:
            await callback.message.edit_text(text, reply_markup=keyboard)
        except Exception:
            pass
    await callback.answer()

@dp.callback_query(F.data.startswith("pending_accept:"))
async def pending_accept_handler(callback: CallbackQuery):
    """Принять пользователя из очереди"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    try:
        user_id = int(callback.data.split(":", 1)[1])
    except Exception:
        await callback.answer("❌ Некорректные данные", show_alert=True)
        return
    
    # Обновляем статус пользователя и удаляем из очереди
    try:
        # Получим данные для персонализации уведомления
        pending = await db.get_pending_verifications()
        item = pending.get(str(user_id), {})
        user_data = item.get('user_data', {})
        username = user_data.get('username') or ""
        first_name = user_data.get('first_name') or "Боец"

        await db.update_user(user_id, {"status": "verified"})
        await db.remove_pending_verification(user_id)

        # Уведомим пользователя (если возможно) с кнопкой вступления
        try:
            mention = f"@{username}" if username else first_name
            text = (
                "✅ Вас приняли в клан Next!\n\n"
                f"👤 {mention}\n"
                f"🆔 ID: {user_id}\n\n"
                "Нажмите кнопку ниже, чтобы перейти в закрытый канал/чат."
            )
            join_keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🚪 Перейти по ссылке", url=INVITE_LINK)]
            ])
            await callback.message.bot.send_message(user_id, text, reply_markup=join_keyboard)
        except Exception as e:
            logger.error(f"Failed to send acceptance message to user {user_id}: {e}")
        await callback.answer("✅ Пользователь принят", show_alert=True)
    except Exception as e:
        await callback.answer(f"❌ Ошибка: {e}", show_alert=True)
        return
    # Вернуться к списку
    await admin_pending_handler(callback)

@dp.callback_query(F.data.startswith("pending_deny:"))
async def pending_deny_handler(callback: CallbackQuery):
    """Отклонить пользователя из очереди"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    try:
        user_id = int(callback.data.split(":", 1)[1])
    except Exception:
        await callback.answer("❌ Некорректные данные", show_alert=True)
        return
    
    try:
        await db.update_user(user_id, {"status": "declined"})
        await db.remove_pending_verification(user_id)
        try:
            await callback.message.bot.send_message(user_id, "❌ Ваша заявка отклонена. Вы можете повторить попытку позже.")
        except Exception as e:
            logger.error(f"Failed to send denial message to user {user_id}: {e}")
        await callback.answer("✅ Пользователь отклонен", show_alert=True)
    except Exception as e:
        await callback.answer(f"❌ Ошибка: {e}", show_alert=True)
        return
    await admin_pending_handler(callback)

@dp.callback_query(F.data == "admin_stats")
async def admin_stats_handler(callback: CallbackQuery):
    """Статистика"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    try:
        all_users = await db.get_all_users()
        total = len(all_users)
        verified = len([u for u in all_users if u.get('status') == 'verified'])
        pending = len([u for u in all_users if u.get('status') == 'pending'])
        declined = len([u for u in all_users if u.get('status') == 'declined'])
        
        # Статистика по кастам
        caste_stats = {}
        for user in all_users:
            if user.get('caste') and user.get('status') == 'verified':
                caste = user['caste']
                caste_stats[caste] = caste_stats.get(caste, 0) + 1
        
        stats_text = f"""
📊 **СТАТИСТИКА КЛАНА NEXT**

👥 **Общая статистика:**
• Всего пользователей: {total}
• ✅ Верифицированных: {verified}
• ⏳ На проверке: {pending}
• ❌ Отклоненных: {declined}

🎯 **Статистика по кастам:**
"""
        
        for caste_id, count in caste_stats.items():
            caste_name = CASTES.get(caste_id, {}).get('name', caste_id)
            stats_text += f"• {caste_name}: {count}\n"
        
        if not caste_stats:
            stats_text += "• Пока нет верифицированных пользователей\n"
        
    except Exception as e:
        stats_text = f"❌ Ошибка получения статистики: {str(e)}"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📈 Подробная аналитика", callback_data="admin_analytics")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")]
    ])
    
    await callback.message.edit_text(stats_text, reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data == "admin_analytics")
async def admin_analytics_handler(callback: CallbackQuery):
    """Аналитика"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text(
        "📈 **АНАЛИТИКА**\n\nВыберите тип аналитики:",
        reply_markup=get_analytics_keyboard()
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_broadcast")
async def admin_broadcast_handler(callback: CallbackQuery):
    """Рассылка"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text(
        "📢 **РАССЫЛКА СООБЩЕНИЙ**\n\nВыберите целевую аудиторию:",
        reply_markup=get_broadcast_keyboard()
    )
    await callback.answer()

# Обработчики рассылки
@dp.callback_query(F.data.startswith("broadcast_"))
async def broadcast_target_handler(callback: CallbackQuery, state: FSMContext):
    """Выбор цели рассылки"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    target = callback.data.split("_")[1]
    await state.update_data(broadcast_target=target)
    
    target_names = {
        'all': 'всем пользователям',
        'verified': 'верифицированным пользователям',
        'pending': 'пользователям на проверке',
        'caste': 'пользователям определенной касты'
    }
    
    if target == 'caste':
        # Показываем выбор касты
        keyboard = []
        for caste_id, caste_data in CASTES.items():
            keyboard.append([InlineKeyboardButton(
                text=caste_data['name'], 
                callback_data=f"broadcast_caste_{caste_id}"
            )])
        keyboard.append([InlineKeyboardButton(text="🔙 Назад", callback_data="admin_broadcast")])
        
        await callback.message.edit_text(
            "🎯 **ВЫБОР КАСТЫ**\n\nВыберите касту для рассылки:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard)
        )
    else:
        await callback.message.edit_text(
            f"📝 **СОЗДАНИЕ РАССЫЛКИ**\n\nЦель: {target_names[target]}\n\nНапишите сообщение для рассылки:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="❌ Отмена", callback_data="admin_broadcast")]
            ])
        )
        await state.set_state(AdminStates.broadcast_message)
    
    await callback.answer()

@dp.callback_query(F.data.startswith("broadcast_caste_"))
async def broadcast_caste_handler(callback: CallbackQuery, state: FSMContext):
    """Выбор касты для рассылки"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    caste_id = callback.data.split("_")[2]
    caste_name = CASTES[caste_id]['name']
    
    await state.update_data(broadcast_target='caste', broadcast_caste=caste_id)
    
    await callback.message.edit_text(
        f"📝 **СОЗДАНИЕ РАССЫЛКИ**\n\nЦель: {caste_name}\n\nНапишите сообщение для рассылки:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="admin_broadcast")]
        ])
    )
    await state.set_state(AdminStates.broadcast_message)
    await callback.answer()

@dp.message(AdminStates.broadcast_message)
async def broadcast_message_handler(message: Message, state: FSMContext):
    """Обработка сообщения для рассылки"""
    if message.from_user.id not in ADMIN_IDS:
        return
    
    data = await state.get_data()
    target = data['broadcast_target']
    broadcast_text = message.text
    
    # Получаем список пользователей для рассылки
    all_users = await db.get_all_users()
    target_users = []
    
    if target == 'all':
        target_users = list(all_users.values())
    elif target == 'verified':
        target_users = [u for u in all_users.values() if u.get('status') == 'verified']
    elif target == 'pending':
        target_users = [u for u in all_users.values() if u.get('status') == 'pending']
    elif target == 'caste':
        caste_id = data['broadcast_caste']
        target_users = [u for u in all_users.values() if u.get('caste') == caste_id and u.get('status') == 'verified']
    
    # Подтверждение рассылки
    confirmation_text = f"""
📢 **ПОДТВЕРЖДЕНИЕ РАССЫЛКИ**

👥 Получателей: {len(target_users)}
📝 Сообщение:
{broadcast_text}

Подтвердите отправку:
    """
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Отправить", callback_data="confirm_broadcast")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="admin_broadcast")]
    ])
    
    await message.answer(confirmation_text, reply_markup=keyboard)
    await state.update_data(broadcast_message=broadcast_text, target_users=target_users)

@dp.callback_query(F.data == "confirm_broadcast")
async def confirm_broadcast_handler(callback: CallbackQuery, state: FSMContext):
    """Подтверждение и отправка рассылки"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    data = await state.get_data()
    broadcast_text = data['broadcast_message']
    target_users = data['target_users']
    
    await callback.message.edit_text("📤 Отправка рассылки...")
    
    success_count = 0
    error_count = 0
    
    for user in target_users:
        try:
            await bot.send_message(
                user['user_id'],
                f"📢 **СООБЩЕНИЕ ОТ АДМИНИСТРАЦИИ КЛАНА NEXT**\n\n{broadcast_text}"
            )
            success_count += 1
        except Exception as e:
            error_count += 1
            logger.error(f"Ошибка отправки сообщения пользователю {user['user_id']}: {e}")
    
    result_text = f"""
✅ **РАССЫЛКА ЗАВЕРШЕНА**

📊 Статистика:
• Успешно отправлено: {success_count}
• Ошибок: {error_count}
• Всего получателей: {len(target_users)}
    """
    
    await callback.message.edit_text(
        result_text,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 К админ панели", callback_data="admin_panel")]
        ])
    )
    
    await state.clear()
    await callback.answer()

# Система поиска пользователей
@dp.callback_query(F.data == "admin_search")
async def admin_search_handler(callback: CallbackQuery, state: FSMContext):
    """Поиск пользователей"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text(
        "🔍 **ПОИСК ПОЛЬЗОВАТЕЛЕЙ**\n\nВведите данные для поиска:\n• ID пользователя\n• Имя пользователя\n• Username (без @)\n• Часть имени",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ Отмена", callback_data="admin_panel")]
        ])
    )
    await state.set_state(AdminStates.search_users)
    await callback.answer()

@dp.message(AdminStates.search_users)
async def search_users_handler(message: Message, state: FSMContext):
    """Обработка поиска пользователей"""
    if message.from_user.id not in ADMIN_IDS:
        return
    
    search_query = message.text.strip().lower()
    all_users = await db.get_all_users()
    
    found_users = []
    for user in all_users:
        # Поиск по ID
        if search_query.isdigit() and str(user['user_id']) == search_query:
            found_users.append(user)
        # Поиск по имени
        elif search_query in user.get('first_name', '').lower():
            found_users.append(user)
        # Поиск по username
        elif user.get('username') and search_query in user['username'].lower():
            found_users.append(user)
    
    if not found_users:
        await message.answer(
            "❌ Пользователи не найдены",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔍 Новый поиск", callback_data="admin_search")],
                [InlineKeyboardButton(text="🔙 К админ панели", callback_data="admin_panel")]
            ])
        )
    else:
        result_text = f"🔍 **РЕЗУЛЬТАТЫ ПОИСКА**\n\nНайдено: {len(found_users)} пользователей\n\n"
        
        for user in found_users[:10]:  # Показываем первые 10
            status_emoji = {'verified': '✅', 'pending': '⏳', 'declined': '❌'}.get(user.get('status'), '❓')
            caste_name = CASTES.get(user.get('caste'), {}).get('name', 'Не выбрана')
            
            result_text += f"👤 {user['first_name']} (@{user.get('username', 'нет')})\n"
            result_text += f"🆔 ID: {user['user_id']}\n"
            result_text += f"📊 Статус: {status_emoji} {user.get('status', 'неизвестно')}\n"
            result_text += f"🎯 Каста: {caste_name}\n\n"
        
        if len(found_users) > 10:
            result_text += f"... и еще {len(found_users) - 10} пользователей"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔍 Новый поиск", callback_data="admin_search")],
            [InlineKeyboardButton(text="🔙 К админ панели", callback_data="admin_panel")]
        ])
        
        await message.answer(result_text, reply_markup=keyboard)
    
    await state.clear()

# Система экспорта данных
@dp.callback_query(F.data == "admin_export")
async def admin_export_handler(callback: CallbackQuery):
    """Экспорт данных"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Экспорт пользователей", callback_data="export_users")],
        [InlineKeyboardButton(text="📝 Экспорт тестов", callback_data="export_tests")],
        [InlineKeyboardButton(text="📊 Полный экспорт", callback_data="export_full")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")]
    ])
    
    await callback.message.edit_text(
        "🗂️ **ЭКСПОРТ ДАННЫХ**\n\nВыберите тип данных для экспорта:",
        reply_markup=keyboard
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("export_"))
async def export_data_handler(callback: CallbackQuery):
    """Обработка экспорта данных"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    export_type = callback.data.split("_")[1]
    
    await callback.message.edit_text("📤 Подготовка данных для экспорта...")
    
    try:
        if export_type == "users":
            success = await db.export_to_csv()
            if success:
                from aiogram.types import FSInputFile
                file = FSInputFile('data/users_export.csv')
                await callback.message.answer_document(
                    document=file,
                    caption="📤 Экспорт пользователей клана Next"
                )
                await callback.message.edit_text(
                    "✅ Пользователи успешно экспортированы!",
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_export")]
                    ])
                )
            else:
                await callback.message.edit_text(
                    "❌ Ошибка экспорта пользователей",
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_export")]
                    ])
                )
        elif export_type == "tests":
            await callback.message.edit_text(
                "❌ Экспорт тестов временно недоступен",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_export")]
                ])
            )
        elif export_type == "full":
            success = await db.export_to_csv()
            if success:
                from aiogram.types import FSInputFile
                file = FSInputFile('data/users_export.csv')
                await callback.message.answer_document(
                    document=file,
                    caption="📤 Полный экспорт данных клана Next"
                )
                await callback.message.edit_text(
                    "✅ Данные успешно экспортированы!",
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_export")]
                    ])
                )
            else:
                await callback.message.edit_text(
                    "❌ Ошибка экспорта данных",
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_export")]
                    ])
                )
        
    except Exception as e:
        await callback.message.edit_text(
            f"❌ Ошибка экспорта: {str(e)}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_export")]
            ])
        )
    
    await callback.answer()
async def create_users_csv(users):
    """Создание CSV файла с пользователями"""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Заголовки
    writer.writerow([
        'ID', 'Имя', 'Username', 'Возраст', 'Год КМ', 'Каста', 'Статус', 'Дата регистрации'
    ])
    
    # Данные пользователей
    for user in users:
        caste_name = CASTES.get(user.get('caste'), {}).get('name', 'Не выбрана')
        writer.writerow([
            user['user_id'],
            user['first_name'],
            user.get('username', ''),
            user.get('age', ''),
            user.get('km_year', ''),
            caste_name,
            user.get('status', ''),
            user.get('registered_at', '')[:10] if user.get('registered_at') else ''
        ])
    
    return output.getvalue()

async def create_tests_csv(tests):
    """Создание CSV файла с результатами тестов"""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Заголовки
    writer.writerow([
        'User ID', 'Каста', 'Дата теста', 'Время прохождения (мин)', 'Количество вопросов'
    ])
    
    # Данные тестов
    for test in tests:
        caste_name = CASTES.get(test.get('caste'), {}).get('name', 'Неизвестно')
        writer.writerow([
            test['user_id'],
            caste_name,
            test.get('submitted_at', '')[:10] if test.get('submitted_at') else '',
            test.get('duration_minutes', ''),
            len(test.get('answers', []))
        ])
    
    return output.getvalue()

async def create_full_csv(users):
    """Создание полного CSV файла"""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Заголовки
    writer.writerow([
        'ID', 'Имя', 'Username', 'Возраст', 'Год КМ', 'Каста', 'Статус', 
        'Дата регистрации', 'Есть тест', 'Время теста (мин)'
    ])
    
    # Данные
    for user in users:
        caste_name = CASTES.get(user.get('caste'), {}).get('name', 'Не выбрана')
        
        # Получаем данные о тесте
        test_results = await db.get_test_results(user['user_id'])
        has_test = 'Да' if test_results else 'Нет'
        test_duration = test_results[0].get('duration_minutes', '') if test_results else ''
        
        writer.writerow([
            user['user_id'],
            user['first_name'],
            user.get('username', ''),
            user.get('age', ''),
            user.get('km_year', ''),
            caste_name,
            user.get('status', ''),
            user.get('registered_at', '')[:10] if user.get('registered_at') else '',
            has_test,
            test_duration
        ])
    
    return output.getvalue()

@dp.callback_query(F.data == "admin_panel")
async def back_to_admin_panel(callback: CallbackQuery):
    """Возврат к админ панели"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    try:
        total_users = len(await db.get_all_users())
        pending_users = len(await db.get_pending_verifications())
        verified_users = len([u for u in await db.get_all_users() if u.get('status') == 'verified'])
    except:
        total_users = pending_users = verified_users = 0
    
    admin_info = f"""
🛠️ **АДМИНИСТРАТИВНАЯ ПАНЕЛЬ КЛАНА NEXT**

👋 Добро пожаловать, администратор!

📊 **Быстрая статистика:**
• Всего пользователей: {total_users}
• На проверке: {pending_users}
• Верифицированных: {verified_users}

🔧 Выберите действие:
    """
    
    await callback.message.edit_text(admin_info, reply_markup=get_admin_keyboard())
    await callback.answer()

@dp.message(F.text == "📋 Ожидающие верификации")
async def pending_verifications_handler(message: Message):
    """Список ожидающих верификацию"""
    if message.from_user.id not in ADMIN_IDS:
        return
    
    pending = await db.get_pending_verifications()
    
    if not pending:
        await message.answer("📋 Нет пользователей, ожидающих верификацию")
        return
    
    
    # Отправляем каждого кандидата отдельным сообщением с кнопками
    for user_id, data in pending.items():
        user_data = data['user_data']
        caste_name = CASTES[data['caste']]['name']
        
        text = f"📋 **КАНДИДАТ НА ВЕРИФИКАЦИЮ**\n\n"
        text += f"👤 {user_data['first_name']} (@{user_data.get('username', 'нет')})\n"
        text += f"🎯 Каста: {caste_name}\n"
        text += f"📊 Тест: {user_data.get('test_score', 0)}%\n"
        text += f"📅 Подано: {data['pending_since'][:10]}"
        
        # Создаем кнопки для каждого кандидата
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Одобрить", callback_data=f"approve_{user_id}"),
                InlineKeyboardButton(text="❌ Отклонить", callback_data=f"decline_{user_id}")
            ],
            [
                InlineKeyboardButton(text="📝 Показать тест", callback_data=f"show_test_{user_id}")
            ]
        ])
        
        await message.answer(text, reply_markup=keyboard)

@dp.callback_query(F.data.startswith("approve_"))
async def approve_user_handler(callback: CallbackQuery):
    """Одобрение пользователя"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return
    
    user_id = int(callback.data.split("_")[1])
    
    # Получаем данные из pending
    pending = await db.get_pending_verifications()
    if str(user_id) not in pending:
        await callback.answer("❌ Заявка не найдена")
        return
    
    user_data = pending[str(user_id)]['user_data']
    user_data['status'] = 'verified'
    
    # Сохраняем пользователя как верифицированного
    await db.save_user(user_id, user_data)
    await db.remove_pending_verification(user_id)
    
    # Уведомляем пользователя
    caste_name = CASTES[user_data['caste']]['name']
    try:
        # Создаем кнопку для присоединения к клану
        join_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔥 Присоединиться к клану", url="https://t.me/+vPuXslxitxBmMmYy")]
        ])
        
        await bot.send_message(
            user_id,
            f"🎉 ПОЗДРАВЛЯЕМ!\n\n"
            f"Ваша заявка на касту {caste_name} одобрена!\n"
            f"Добро пожаловать в клан Next! 🔥",
            reply_markup=join_keyboard
        )
    except:
        pass
    
    await callback.message.edit_text(
        f"✅ Пользователь {user_data['first_name']} одобрен в касту {caste_name}"
    )
    await callback.answer("✅ Пользователь одобрен")

@dp.callback_query(F.data.startswith("decline_"))
async def decline_user_handler(callback: CallbackQuery):
    """Отклонение пользователя"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return
    
    user_id = int(callback.data.split("_")[1])
    
    # Удаляем из pending
    await db.remove_pending_verification(user_id)
    
    # Уведомляем пользователя
    try:
        await bot.send_message(
            user_id,
            "❌ ЗАЯВКА ОТКЛОНЕНА\n\n"
            "К сожалению, ваша заявка не прошла проверку.\n"
            "Вы можете попробовать выбрать другую касту или пересдать тест."
        )
    except:
        pass
    
    await callback.message.edit_text("❌ Заявка отклонена")
    await callback.answer("❌ Заявка отклонена")

@dp.callback_query(F.data.startswith("show_test_"))
async def show_test_handler(callback: CallbackQuery):
    """Показать тест пользователя"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет прав")
        return
    
    user_id = int(callback.data.split("_")[2])
    
    # Пытаемся получить ответы из очереди на верификацию (актуальные ответы сохраняются туда)
    pending = await db.get_pending_verifications()
    pending_entry = pending.get(str(user_id)) if pending else None
    
    user_answers = []
    caste = None
    first_name = "Пользователь"
    username = ""
    
    if pending_entry:
        user_data = pending_entry.get('user_data', {})
        user_answers = user_data.get('test_answers', []) or []
        caste = pending_entry.get('caste') or user_data.get('caste')
        first_name = user_data.get('first_name', first_name)
        username = user_data.get('username', username)
    else:
        # Фолбэк: читаем из карточки пользователя
        user = await db.get_user(user_id)
        if user:
            user_answers = user.get('test_answers', []) or []
            caste = user.get('caste')
            first_name = user.get('first_name', first_name)
            username = user.get('username', username)
    
    if not user_answers:
        await callback.answer("❌ Ответы на тест не найдены", show_alert=True)
        return
    
    caste_name = CASTES.get(caste, {}).get('name', 'Неизвестно')
    
    text = f"📝 **ТЕСТ ПОЛЬЗОВАТЕЛЯ**\n\n"
    text += f"👤 Имя: {first_name} (@{username})\n"
    text += f"🎯 Каста: {caste_name}\n\n"
    
    # Выводим каждый вопрос-ответ. Вопросы у нас строковые, а ответы сохранены как список словарей {'question': str, 'answer': str}
    for i, qa in enumerate(user_answers, 1):
        q = qa.get('question', '').strip()
        a = qa.get('answer', '').strip()
        text += f"**Вопрос {i}:** {q}\n"
        text += f"**Ответ:** {a}\n\n"
    
    try:
        await callback.message.answer(text)
    except Exception:
        # На случай если сообщение не изменяется
        pass
    await callback.answer("📝 Тест показан")

@dp.message(F.text == "📊 Статистика")
async def stats_handler(message: Message):
    """Статистика по кастам"""
    if message.from_user.id not in ADMIN_IDS:
        return
    
    stats = await db.get_stats()
    
    if not stats:
        await message.answer("📊 Статистика пуста")
        return
    
    text = "📊 **СТАТИСТИКА ПО КАСТАМ:**\n\n"
    
    total_users = 0
    for caste_id, caste_stats in stats.items():
        caste_name = CASTES[caste_id]['name']
        total = caste_stats['total']
        verified = caste_stats['verified']
        pending = caste_stats['pending']
        
        text += f"{caste_name}\n"
        text += f"├ Всего: {total}\n"
        text += f"├ Верифицировано: {verified}\n"
        text += f"└ Ожидают: {pending}\n\n"
        
        total_users += total
    
    text += f"👥 **Общее количество пользователей: {total_users}**"
    
    await message.answer(text)

@dp.message(F.text == "📤 Экспорт CSV")
async def export_csv_handler(message: Message):
    """Экспорт пользователей в CSV"""
    if message.from_user.id not in ADMIN_IDS:
        return
    
    success = await db.export_to_csv()
    
    if success:
        from aiogram.types import FSInputFile
        file = FSInputFile('data/users_export.csv')
        await message.answer_document(
            document=file,
            caption="📤 Экспорт пользователей клана Next"
        )
    else:
        await message.answer("❌ Ошибка при экспорте данных")

@dp.message(F.text == "🔙 Обычное меню")
async def back_to_main_handler(message: Message):
    """Возврат в обычное меню"""
    await message.answer(
        "🏠 Главное меню",
        reply_markup=get_main_menu()
    )

@dp.message(F.text == "ℹ️ Информация")
async def info_handler(message: Message):
    """Информация о клане"""
    info_text = """
🔥 **КЛАН NEXT** 🔥

🎯 **О нас:**
Элитное сообщество специалистов различных направлений. Каждый член клана развивается в своей области и участвует в коллективных операциях.

🏛️ **Структура каст:**
• 🔎 Осинтер - разведка и поиск информации
• 🌍 Геосинтер - геолокация и анализ местности  
• 🎬 Эдитор - создание контента и монтаж
• 🕵️ Доксер - поиск персональных данных
• 🚨 Сватер - работа с кейсами давления
• 💣 Сносер - массовые операции
• ⌨️ Текстовик - генерация текстов
• 💬 Диалог - ведение переписок
• 🗣️ Монолог - озвучка и речи
• ⚖️ Конструктив - споры и дебаты
• 🎨 Дизайнер - графика и креатив
• 🔥 Провокатор - управление конфликтами
• 👨‍💻 Кодер - разработка и автоматизация

📋 **Требования:**
• Возраст 16-25 лет
• Прохождение теста (70%+)
• Соблюдение дисциплины
    """
    
    await message.answer(info_text)

@dp.message(F.text == "📊 Мой статус")
async def my_status_handler(message: Message):
    """Статус пользователя"""
    user = await db.get_user(message.from_user.id)
    
    if not user:
        await message.answer("❌ Вы не зарегистрированы в системе")
        return
    
    status_emoji = {
        'verified': '✅',
        'pending': '⏳',
        'declined': '❌'
    }
    
    status_text = {
        'verified': 'Верифицирован',
        'pending': 'Ожидает проверки',
        'declined': 'Отклонен'
    }
    
    caste_name = CASTES[user['caste']]['name']
    status = user.get('status', 'pending')
    
    text = f"""
👤 **ВАШ ПРОФИЛЬ**

🆔 ID: {user['user_id']}
👤 Имя: {user['first_name']}
🎯 Каста: {caste_name}
📊 Результат теста: {user.get('test_score', 0)}%
📅 Дата регистрации: {user.get('registered_at', 'неизвестно')[:10]}

{status_emoji.get(status, '❓')} **Статус: {status_text.get(status, 'Неизвестно')}**
    """
    
    await message.answer(text)

# Новые команды и обработчики

@dp.message(Command("who_admin"))
async def who_admin_handler(message: Message):
    """Показать информацию об администраторах"""
    admin_text = "👥 **АДМИНИСТРАЦИЯ КЛАНА NEXT**\n\n"
    
    for admin_id, admin_info in ADMINS_INFO.items():
        admin_text += f"👤 **{admin_info['name']}**\n"
        admin_text += f"🎯 Роль: {admin_info['role']}\n"
        admin_text += f"📞 Контакт: {admin_info['contact']}\n"
        admin_text += f"📋 Описание: {admin_info['description']}\n\n"
    
    admin_text += "💬 Для связи с администрацией используйте указанные контакты или обратитесь через бота."
    
    await message.answer(admin_text)

@dp.message(Command("profile"))
async def profile_handler(message: Message):
    user = await db.get_user(message.from_user.id)
    
    if not user:
        await message.answer("❌ Вы не зарегистрированы в системе. Используйте /start для начала.")
        return
    
    status_emoji = {
        'verified': '✅',
        'pending': '⏳',
        'declined': '❌'
    }
    
    status_text = {
        'verified': 'Верифицирован',
        'pending': 'Ожидает проверки',
        'declined': 'Отклонен'
    }
    
    caste_name = CASTES.get(user['caste'], {}).get('name', 'Неизвестно') if user.get('caste') else 'Не выбрана'
    status = user.get('status', 'pending')
    
    profile_text = f"""
👤 **ВАШ ПРОФИЛЬ В КЛАНЕ NEXT**

🆔 ID: {user['user_id']}
👤 Имя: {user['first_name']}
📧 Username: @{user.get('username', 'не указан')}
🎂 Возраст: {user.get('age', 'не указан')} лет
📅 Год вступления в КМ: {user.get('km_year', 'не указан')}
🎯 Каста: {caste_name}
📊 Статус: {status_emoji.get(status, '❓')} {status_text.get(status, 'Неизвестно')}
📅 Дата регистрации: {user.get('registered_at', 'неизвестно')[:10]}
    """
    
    if status == 'verified':
        profile_text += f"\n🎉 Поздравляем! Вы успешно прошли верификацию и являетесь полноправным членом клана Next!"
    elif status == 'pending':
        profile_text += f"\n⏳ Ваша заявка находится на рассмотрении у администраторов."
    
    await message.answer(profile_text)

@dp.message(Command("achievements"))
async def achievements_handler(message: Message):
    """Показать достижения пользователя"""
    user = await db.get_user(message.from_user.id)
    
    if not user:
        await message.answer("❌ Вы не зарегистрированы в системе. Используйте /start для начала.")
        return
    
    # Определяем полученные достижения на основе статуса пользователя
    earned_achievements = []
    
    # Достижение за регистрацию
    if user.get('registered_at'):
        earned_achievements.append(ACHIEVEMENTS['first_registration'])
    
    # Достижение за верификацию
    if user.get('status') == 'verified':
        earned_achievements.append(ACHIEVEMENTS['verified_member'])
    
    # Достижение за завершение теста (если есть результаты теста)
    test_results = await db.get_test_results(user['user_id'])
    if test_results:
        earned_achievements.append(ACHIEVEMENTS['test_completed'])
        
        # Проверяем быстрое прохождение теста
        for result in test_results:
            if result.get('duration_minutes') and result['duration_minutes'] < 15:
                earned_achievements.append(ACHIEVEMENTS['quick_learner'])
                break
    
    achievements_text = "🏆 **ВАШИ ДОСТИЖЕНИЯ**\n\n"
    
    if earned_achievements:
        for achievement in earned_achievements:
            achievements_text += f"{achievement['emoji']} **{achievement['name']}**\n"
            achievements_text += f"   {achievement['description']}\n\n"
    else:
        achievements_text += "🔒 У вас пока нет достижений.\n"
        achievements_text += "Завершите регистрацию и пройдите тест, чтобы получить первые достижения!"
    
    # Показываем доступные достижения
    achievements_text += "\n📋 **ДОСТУПНЫЕ ДОСТИЖЕНИЯ:**\n\n"
    for key, achievement in ACHIEVEMENTS.items():
        status_icon = "✅" if achievement in earned_achievements else "🔒"
        achievements_text += f"{status_icon} {achievement['emoji']} {achievement['name']}\n"
    
    await message.answer(achievements_text)

@dp.message(Command("help"))
async def help_handler(message: Message):
    """Полная команда помощи"""
    help_text = """
❓ **ПОМОЩЬ ПО БОТУ КЛАНА NEXT**

🔥 **Основные команды:**
/start - Начать работу с ботом
/profile - Посмотреть свой профиль
/achievements - Ваши достижения
/who_admin - Информация об администрации
/help - Эта справка

📋 **Процесс регистрации:**
1. Подтверждение возраста (16-25 лет)
2. Указание года вступления в КМ
3. Выбор касты по интересам
4. Прохождение открытого теста
5. Ожидание верификации администраторами

🎯 **Касты клана:**
🔎 Осинтер - Поиск информации в интернете
🌍 Геосинтер - Геолокация и анализ местности
💻 Кодер - Программирование и разработка
🎨 Дизайнер - Графический дизайн и UI/UX
⚡ Пентестер - Тестирование безопасности
🔧 Девопс - Администрирование и автоматизация
📱 Мобильщик - Мобильная разработка
🌐 Фронтендер - Веб-интерфейсы
🗄️ Бэкендер - Серверная разработка
🤖 ML-инженер - Машинное обучение
🎮 Геймдев - Разработка игр
📊 Аналитик - Анализ данных
🎬 SMM - Социальные сети и маркетинг

🏆 **Система достижений:**
🎉 Первые шаги - За регистрацию
✅ Верифицированный боец - За прохождение верификации
📝 Испытание пройдено - За завершение теста
⚡ Быстрый ученик - За быстрое прохождение теста

💡 **Полезные советы:**
• Отвечайте на тестовые вопросы развернуто
• Используйте свои знания и опыт
• Можно обращаться к интернету во время теста
• Администраторы проверяют ответы вручную

📞 **Поддержка:**
Если у вас есть вопросы, используйте кнопку "❓ Помощь" в меню или обратитесь к администрации через /who_admin
    """
    
    await message.answer(help_text)

@dp.message(F.text == "❓ Помощь")
async def help_handler(message: Message):
    """Обработчик кнопки Помощь"""
    help_text = """
❓ **ПОМОЩЬ ПО БОТУ КЛАНА NEXT**

🔥 **Основные команды:**
/start - Начать работу с ботом
/profile - Посмотреть свой профиль
/who_admin - Информация об администрации

📚 **Часто задаваемые вопросы:**
Выберите категорию для получения подробной информации:
    """
    
    await message.answer(help_text, reply_markup=get_faq_keyboard())

@dp.message(F.text == "👥 Администрация")
async def admin_info_handler(message: Message):
    """Обработчик кнопки Администрация"""
    await who_admin_handler(message)

@dp.callback_query(F.data.startswith("faq_"))
async def faq_handler(callback: CallbackQuery):
    """Обработчик FAQ"""
    faq_type = callback.data.split("_")[1]
    
    if faq_type == "back":
        new_text = (
            "❓ **ПОМОЩЬ ПО БОТУ КЛАНА NEXT**\n\n"
            "Выберите категорию для получения информации:"
        )
        # Guard: не редактируем, если текст не изменился
        if (callback.message.text or "") != new_text:
            try:
                await callback.message.edit_text(
                    new_text,
                    reply_markup=get_faq_keyboard()
                )
            except Exception:
                # Если сообщение не изменилось или другая ошибка, просто отвечаем на callback
                pass
        await callback.answer()
        return
    
    if faq_type in FAQ_DATA:
        faq_section = FAQ_DATA[faq_type]
        faq_text = f"{faq_section['title']}\n\n"
        
        for item in faq_section['items']:
            faq_text += f"❓ **{item['q']}**\n"
            faq_text += f"💬 {item['a']}\n\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад к категориям", callback_data="faq_back")]
        ])
        
        # Guard: не редактируем, если текст не изменился
        if (callback.message.text or "") != faq_text:
            try:
                await callback.message.edit_text(faq_text, reply_markup=keyboard)
            except Exception:
                # Если сообщение не изменилось, просто отвечаем на callback
                pass
    
    await callback.answer()

@dp.message(F.text == "👤 Мой профиль")
async def my_profile_handler(message: Message):
    """Обработчик кнопки Мой профиль"""
    await profile_handler(message)

# Обработчики кнопок управления пользователями
@dp.callback_query(F.data == "users_verified")
async def users_verified_handler(callback: CallbackQuery):
    """Показать верифицированных пользователей"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    try:
        all_users = await db.get_all_users()
        verified_users = {k: v for k, v in all_users.items() if v.get('status') == 'verified'}
        
        if not verified_users:
            text = "✅ **ВЕРИФИЦИРОВАННЫЕ ПОЛЬЗОВАТЕЛИ**\n\n❌ Нет верифицированных пользователей"
        else:
            text = f"✅ **ВЕРИФИЦИРОВАННЫЕ ПОЛЬЗОВАТЕЛИ** ({len(verified_users)})\n\n"
            for user_id, user_data in verified_users.items():
                first_name = user_data.get('first_name', 'Неизвестно')
                username = user_data.get('username', 'нет')
                caste_name = CASTES.get(user_data.get('caste'), {}).get('name', 'Неизвестно')
                registered_at = user_data.get('registered_at', 'неизвестно')[:10]
                
                text += f"👤 {first_name} (@{username})\n"
                text += f"🎯 Каста: {caste_name}\n"
                text += f"📅 Дата: {registered_at}\n"
                text += f"🆔 ID: {user_id}\n\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
        ])
        
        await callback.message.edit_text(text, reply_markup=keyboard)
    except Exception as e:
        logger.error(f"Error in users_verified_handler: {e}")
        await callback.message.edit_text(
            "❌ Ошибка получения данных о верифицированных пользователях",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
            ])
        )
    
    await callback.answer()

@dp.callback_query(F.data == "users_pending")
async def users_pending_handler(callback: CallbackQuery):
    """Показать пользователей на проверке"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    # Перенаправляем на существующий обработчик заявок
    await admin_pending_handler(callback)

@dp.callback_query(F.data == "users_declined")
async def users_declined_handler(callback: CallbackQuery):
    """Показать отклоненных пользователей"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    try:
        all_users = await db.get_all_users()
        declined_users = {k: v for k, v in all_users.items() if v.get('status') == 'declined'}
        
        if not declined_users:
            text = "❌ **ОТКЛОНЕННЫЕ ПОЛЬЗОВАТЕЛИ**\n\n✅ Нет отклоненных пользователей"
        else:
            text = f"❌ **ОТКЛОНЕННЫЕ ПОЛЬЗОВАТЕЛИ** ({len(declined_users)})\n\n"
            for user_id, user_data in declined_users.items():
                first_name = user_data.get('first_name', 'Неизвестно')
                username = user_data.get('username', 'нет')
                caste_name = CASTES.get(user_data.get('caste'), {}).get('name', 'Неизвестно')
                declined_at = user_data.get('declined_at', 'неизвестно')[:10]
                
                text += f"👤 {first_name} (@{username})\n"
                text += f"🎯 Каста: {caste_name}\n"
                text += f"📅 Отклонен: {declined_at}\n"
                text += f"🆔 ID: {user_id}\n\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
        ])
        
        await callback.message.edit_text(text, reply_markup=keyboard)
    except Exception as e:
        logger.error(f"Error in users_declined_handler: {e}")
        await callback.message.edit_text(
            "❌ Ошибка получения данных об отклоненных пользователях",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
            ])
        )
    
    await callback.answer()

@dp.callback_query(F.data == "users_all")
async def users_all_handler(callback: CallbackQuery):
    """Показать всех пользователей"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    try:
        all_users = await db.get_all_users()
        
        if not all_users:
            text = "👤 **ВСЕ ПОЛЬЗОВАТЕЛИ**\n\n❌ Нет пользователей в базе данных"
        else:
            text = f"👤 **ВСЕ ПОЛЬЗОВАТЕЛИ** ({len(all_users)})\n\n"
            
            # Группируем по статусам
            verified = sum(1 for u in all_users.values() if u.get('status') == 'verified')
            pending = sum(1 for u in all_users.values() if u.get('status') == 'pending')
            declined = sum(1 for u in all_users.values() if u.get('status') == 'declined')
            
            text += f"📊 **Статистика:**\n"
            text += f"✅ Верифицированных: {verified}\n"
            text += f"⏳ На проверке: {pending}\n"
            text += f"❌ Отклоненных: {declined}\n\n"
            
            text += "👥 **Последние пользователи:**\n"
            # Показываем последних 5 пользователей
            sorted_users = sorted(all_users.items(), 
                                key=lambda x: x[1].get('registered_at', ''), 
                                reverse=True)[:5]
            
            for user_id, user_data in sorted_users:
                first_name = user_data.get('first_name', 'Неизвестно')
                username = user_data.get('username', 'нет')
                status = user_data.get('status', 'неизвестно')
                status_emoji = {'verified': '✅', 'pending': '⏳', 'declined': '❌'}.get(status, '❓')
                
                text += f"{status_emoji} {first_name} (@{username}) - ID: {user_id}\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
        ])
        
        await callback.message.edit_text(text, reply_markup=keyboard)
    except Exception as e:
        logger.error(f"Error in users_all_handler: {e}")
        await callback.message.edit_text(
            "❌ Ошибка получения данных о пользователях",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
            ])
        )
    
    await callback.answer()

@dp.callback_query(F.data == "users_by_caste")
async def users_by_caste_handler(callback: CallbackQuery):
    """Показать пользователей по кастам"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    try:
        all_users = await db.get_all_users()
        
        if not all_users:
            text = "🎯 **ПОЛЬЗОВАТЕЛИ ПО КАСТАМ**\n\n❌ Нет пользователей в базе данных"
        else:
            text = f"🎯 **ПОЛЬЗОВАТЕЛИ ПО КАСТАМ** ({len(all_users)} всего)\n\n"
            
            # Группируем по кастам
            caste_stats = {}
            for user_data in all_users.values():
                caste = user_data.get('caste', 'unknown')
                if caste not in caste_stats:
                    caste_stats[caste] = {'verified': 0, 'pending': 0, 'declined': 0}
                
                status = user_data.get('status', 'unknown')
                if status in caste_stats[caste]:
                    caste_stats[caste][status] += 1
            
            for caste_id, stats in caste_stats.items():
                caste_name = CASTES.get(caste_id, {}).get('name', caste_id)
                total = sum(stats.values())
                
                text += f"🎯 **{caste_name}** ({total})\n"
                text += f"  ✅ Верифицированных: {stats['verified']}\n"
                text += f"  ⏳ На проверке: {stats['pending']}\n"
                text += f"  ❌ Отклоненных: {stats['declined']}\n\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
        ])
        
        await callback.message.edit_text(text, reply_markup=keyboard)
    except Exception as e:
        logger.error(f"Error in users_by_caste_handler: {e}")
        await callback.message.edit_text(
            "❌ Ошибка получения статистики по кастам",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
            ])
        )
    
    await callback.answer()

@dp.callback_query(F.data == "users_by_date")
async def users_by_date_handler(callback: CallbackQuery):
    """Показать пользователей по дате регистрации"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    try:
        all_users = await db.get_all_users()
        
        if not all_users:
            text = "📅 **ПОЛЬЗОВАТЕЛИ ПО ДАТЕ**\n\n❌ Нет пользователей в базе данных"
        else:
            text = f"📅 **ПОЛЬЗОВАТЕЛИ ПО ДАТЕ** ({len(all_users)} всего)\n\n"
            
            # Группируем по дням
            from collections import defaultdict
            date_stats = defaultdict(list)
            
            for user_id, user_data in all_users.items():
                reg_date = user_data.get('registered_at', '')[:10]  # YYYY-MM-DD
                if reg_date:
                    date_stats[reg_date].append({
                        'id': user_id,
                        'name': user_data.get('first_name', 'Неизвестно'),
                        'username': user_data.get('username', 'нет'),
                        'status': user_data.get('status', 'неизвестно')
                    })
            
            # Сортируем по дате (новые сначала)
            sorted_dates = sorted(date_stats.keys(), reverse=True)
            
            for date in sorted_dates[:7]:  # Показываем последние 7 дней
                users_on_date = date_stats[date]
                text += f"📅 **{date}** ({len(users_on_date)})\n"
                
                for user in users_on_date[:3]:  # Показываем первых 3 пользователей
                    status_emoji = {'verified': '✅', 'pending': '⏳', 'declined': '❌'}.get(user['status'], '❓')
                    text += f"  {status_emoji} {user['name']} (@{user['username']})\n"
                
                if len(users_on_date) > 3:
                    text += f"  ... и ещё {len(users_on_date) - 3}\n"
                text += "\n"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
        ])
        
        await callback.message.edit_text(text, reply_markup=keyboard)
    except Exception as e:
        logger.error(f"Error in users_by_date_handler: {e}")
        await callback.message.edit_text(
            "❌ Ошибка получения статистики по датам",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="admin_users")]
            ])
        )
    
    await callback.answer()

# Обработчик возврата к админ панели
@dp.callback_query(F.data == "admin_panel")
async def admin_panel_callback_handler(callback: CallbackQuery):
    """Возврат к главной админ панели"""
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа", show_alert=True)
        return
    
    try:
        # Получаем всех пользователей
        all_users = await db.get_all_users()
        total_users = len(all_users) if all_users else 0
        
        # Получаем пользователей на проверке
        pending_verifications = await db.get_pending_verifications()
        pending_users = len(pending_verifications) if pending_verifications else 0
        
        # Считаем верифицированных пользователей
        verified_users = 0
        if all_users:
            verified_users = len([u for u in all_users.values() if u.get('status') == 'verified'])
        
        logger.info(f"Admin stats callback: total={total_users}, pending={pending_users}, verified={verified_users}")
        
    except Exception as e:
        logger.error(f"Error getting admin statistics in callback: {e}")
        total_users = pending_users = verified_users = 0
    
    admin_info = f"""🛠️ **АДМИНИСТРАТИВНАЯ ПАНЕЛЬ КЛАНА NEXT**

👋 Добро пожаловать, администратор!

📊 **Быстрая статистика:**
• Всего пользователей: {total_users}
• На проверке: {pending_users}
• Верифицированных: {verified_users}

🔧 Выберите действие:"""
    
    await callback.message.edit_text(admin_info, reply_markup=get_admin_keyboard())
    await callback.answer()

async def main():
    """Запуск бота"""
    logger.info("Запуск бота клана Next...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка запуска бота: {e}")
        raise
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        import sys
        sys.exit(1)
