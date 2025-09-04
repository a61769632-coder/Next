import os
from dotenv import load_dotenv

load_dotenv()

# Bot configuration
BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_IDS = [int(id.strip()) for id in os.getenv('ADMIN_IDS', '').split(',') if id.strip()]
MIN_AGE = int(os.getenv('MIN_AGE', 16))
MAX_AGE = int(os.getenv('MAX_AGE', 25))
INVITE_LINK = os.getenv('INVITE_LINK', 'https://t.me/+vPuXslxitxBmMmYy')

# Admin configuration
ADMINS_INFO = {
    # Реальные администраторы клана Next
    123456789: {
        'name': 'Madara',
        'role': 'Основатель клана Next',
        'contact': 'https://t.me/Madara_Oficial_bog',
        'description': 'Основатель и главный администратор клана Next. Управляет всеми процессами клана, принимает стратегические решения'
    },
    987654321: {
        'name': 'Заместитель',
        'role': 'Заместитель основателя',
        'contact': '@dadadads',
        'description': 'Заместитель основателя клана. Отвечает за проверку заявок и тестирование новых участников'
    }
}

# Progress tracking for registration
REGISTRATION_STEPS = {
    'age_confirmation': {'step': 1, 'total': 5, 'name': 'Подтверждение возраста'},
    'age_input': {'step': 2, 'total': 5, 'name': 'Указание возраста'},
    'km_year': {'step': 3, 'total': 5, 'name': 'Год вступления в КМ'},
    'caste_selection': {'step': 4, 'total': 5, 'name': 'Выбор касты'},
    'testing': {'step': 5, 'total': 5, 'name': 'Прохождение теста'}
}

# FAQ data
FAQ_DATA = {
    'general': {
        'title': '🔥 Общие вопросы о клане Next',
        'items': [
            {'q': 'Что такое клан Next?', 'a': 'Элитное сообщество специалистов различных направлений с 13 уникальными кастами.'},
            {'q': 'Какие требования для вступления?', 'a': 'Возраст 16-25 лет, прохождение теста по выбранной касте, соблюдение дисциплины.'},
            {'q': 'Сколько времени занимает верификация?', 'a': 'Обычно 1-3 дня, в зависимости от загруженности администраторов.'}
        ]
    },
    'castes': {
        'title': '🏛️ Вопросы о кастах',
        'items': [
            {'q': 'Можно ли изменить касту после верификации?', 'a': 'Да, но потребуется повторное тестирование и одобрение администрации.'},
            {'q': 'Какая каста самая популярная?', 'a': 'Статистику по кастам можно посмотреть у администраторов.'},
            {'q': 'Есть ли ограничения по количеству участников в касте?', 'a': 'Нет, количество участников не ограничено.'}
        ]
    },
    'testing': {
        'title': '📝 Вопросы о тестировании',
        'items': [
            {'q': 'Сколько попыток дается на тест?', 'a': 'Одна попытка. При неудаче можно выбрать другую касту.'},
            {'q': 'Есть ли ограничение по времени?', 'a': 'Нет строгого ограничения, но рекомендуется завершить за 30 минут.'},
            {'q': 'Можно ли использовать интернет во время теста?', 'a': 'Да, тест проверяет практические навыки и знания.'}
        ]
    }
}

# Test passing score (points out of 100)
PASSING_SCORE = int(os.getenv('PASSING_SCORE', 100))
POINTS_PER_QUESTION = 10
QUESTIONS_PER_TEST = 10

# Reminder system
REMINDER_DELAY_HOURS = 24  # Напоминание через 24 часа

# Motivational quotes for tests
MOTIVATIONAL_QUOTES = {
    'osinter': [
        "🔍 Знание - это сила! Покажите свои навыки в OSINT!",
        "🌐 Интернет полон секретов. Вы готовы их раскрыть?",
        "🎯 Каждый поиск - это новое открытие!"
    ],
    'geosinter': [
        "🌍 Мир - ваша карта! Покажите навыки геолокации!",
        "📍 Каждое фото рассказывает историю места!",
        "🗺️ География - ключ к разгадке тайн!"
    ],
    'coder': [
        "💻 Код - это поэзия логики! Творите!",
        "🚀 Программирование открывает безграничные возможности!",
        "⚡ Каждая строка кода приближает к совершенству!"
    ],
    'designer': [
        "🎨 Дизайн - это визуальное мышление!",
        "✨ Красота в деталях! Покажите свой взгляд!",
        "🌈 Цвета и формы говорят больше слов!"
    ],
    'default': [
        "💪 Верьте в себя! У вас все получится!",
        "🔥 Покажите свои знания и навыки!",
        "⭐ Каждый эксперт когда-то был новичком!"
    ]
}

# Achievement system
ACHIEVEMENTS = {
    'first_registration': {
        'name': '🎉 Первые шаги',
        'description': 'Успешно зарегистрировались в клане Next',
        'emoji': '🎉'
    },
    'verified_member': {
        'name': '✅ Верифицированный боец',
        'description': 'Прошли верификацию и стали полноправным членом клана',
        'emoji': '✅'
    },
    'test_completed': {
        'name': '📝 Испытание пройдено',
        'description': 'Успешно завершили тестирование по выбранной касте',
        'emoji': '📝'
    },
    'quick_learner': {
        'name': '⚡ Быстрый ученик',
        'description': 'Завершили тест менее чем за 15 минут',
        'emoji': '⚡'
    }
}

# Data files
USERS_FILE = 'data/users.json'
TESTS_FILE = 'data/tests.json'
PENDING_FILE = 'data/pending_verification.json'

# Castes configuration
CASTES = {
    'osinter': {
        'name': '🔎 Осинтер',
        'description': 'Поиск информации в интернете, работа с OSINT сервисами',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': True,
        'test_questions': 10
    },
    'geosinter': {
        'name': '🌍 Геосинтер', 
        'description': 'Определение геолокации по фото и видео',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': True,
        'test_questions': 10
    },
    'editor': {
        'name': '🎬 Эдитор',
        'description': 'Создание и монтаж контента, видео, анимация',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': False,
        'test_questions': 10
    },
    'doxer': {
        'name': '🕵️ Доксер',
        'description': 'Поиск личных данных через соцсети и базы',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': True,
        'test_questions': 10
    },
    'swatter': {
        'name': '🚨 Сватер',
        'description': 'Работа с кейсами давления и анализ данных',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': False,
        'test_questions': 10
    },
    'demolisher': {
        'name': '💣 Сносер',
        'description': 'Массовые жалобы и блокировки аккаунтов',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': True,
        'test_questions': 10
    },
    'writer': {
        'name': '⌨️ Текстовик',
        'description': 'Генерация текста и быстрый набор',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': True,
        'test_questions': 10
    },
    'dialog': {
        'name': '💬 Диалог',
        'description': 'Ведение переписок и вывод на эмоции',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': True,
        'test_questions': 10
    },
    'monolog': {
        'name': '🗣️ Монолог',
        'description': 'Озвучка и эмоциональные речи',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': False,
        'test_questions': 10
    },
    'constructive': {
        'name': '⚖️ Конструктив',
        'description': 'Споры, аргументы и ведение дебатов',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': True,
        'test_questions': 10
    },
    'designer': {
        'name': '🎨 Дизайнер',
        'description': 'Графика, оформление, креатив в Photoshop/Figma',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': False,
        'test_questions': 10
    },
    'provocateur': {
        'name': '🔥 Провокатор',
        'description': 'Разжигание конфликтов и управление эмоциями',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': False,
        'test_questions': 10
    },
    'coder': {
        'name': '👨‍💻 Кодер',
        'description': 'Разработка и автоматизация на Python',
        'min_age': 16,
        'max_age': 25,
        'auto_verify': True,
        'test_questions': 10
    }
}
