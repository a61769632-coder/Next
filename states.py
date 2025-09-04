from aiogram.fsm.state import State, StatesGroup

class RegistrationStates(StatesGroup):
    waiting_for_age = State()
    waiting_for_km_year = State()
    choosing_caste = State()
    taking_test = State()
    waiting_verification = State()

class TestStates(StatesGroup):
    in_progress = State()
    completed = State()

class AdminStates(StatesGroup):
    waiting_verification = State()
    broadcast_message = State()
    search_users = State()
    export_data = State()
    waiting_decline_user = State()
