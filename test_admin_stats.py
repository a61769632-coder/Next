#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тест для проверки статистики админ панели
"""
import asyncio
import json
from datetime import datetime
from database import Database

async def test_admin_stats():
    """Тестируем статистику админ панели"""
    
    # Инициализируем базу данных
    db = Database(
        users_file='data/users.json', 
        tests_file='data/tests.json', 
        pending_file='data/pending_verification.json'
    )
    
    print("🔍 Тестируем статистику админ панели...")
    
    # Добавляем тестовых пользователей
    test_users = {
        "123456789": {
            "user_id": 123456789,
            "username": "test_user1",
            "first_name": "Тестовый",
            "age": 20,
            "km_year": 2023,
            "caste": "osinter",
            "status": "verified",
            "registered_at": datetime.now().isoformat()
        },
        "987654321": {
            "user_id": 987654321,
            "username": "test_user2", 
            "first_name": "Пользователь",
            "age": 22,
            "km_year": 2022,
            "caste": "geosinter",
            "status": "pending",
            "registered_at": datetime.now().isoformat()
        },
        "555666777": {
            "user_id": 555666777,
            "username": "test_user3",
            "first_name": "Новичок",
            "age": 19,
            "km_year": 2024,
            "caste": "editor",
            "status": "verified",
            "registered_at": datetime.now().isoformat()
        }
    }
    
    # Сохраняем тестовых пользователей
    await db.save_json('data/users.json', test_users)
    print("✅ Добавлены тестовые пользователи")
    
    # Добавляем пользователей на проверку
    pending_data = {
        "111222333": {
            "user_id": 111222333,
            "caste": "dokser",
            "user_data": {
                "user_id": 111222333,
                "username": "pending_user",
                "first_name": "На проверке",
                "age": 21,
                "km_year": 2023,
                "status": "pending_verification"
            },
            "pending_since": datetime.now().isoformat()
        },
        "444555666": {
            "user_id": 444555666,
            "caste": "swatter",
            "user_data": {
                "user_id": 444555666,
                "username": "another_pending",
                "first_name": "Ещё один",
                "age": 23,
                "km_year": 2022,
                "status": "pending_verification"
            },
            "pending_since": datetime.now().isoformat()
        }
    }
    
    await db.save_json('data/pending_verification.json', pending_data)
    print("✅ Добавлены пользователи на проверку")
    
    # Теперь тестируем статистику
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
        
        print(f"\n📊 СТАТИСТИКА АДМИН ПАНЕЛИ:")
        print(f"• Всего пользователей: {total_users}")
        print(f"• На проверке: {pending_users}")
        print(f"• Верифицированных: {verified_users}")
        
        # Проверяем правильность данных
        expected_total = 3  # 3 пользователя в users.json
        expected_pending = 2  # 2 пользователя в pending_verification.json
        expected_verified = 2  # 2 верифицированных пользователя
        
        print(f"\n🔍 ПРОВЕРКА КОРРЕКТНОСТИ:")
        print(f"• Ожидаемо всего: {expected_total}, получено: {total_users} {'✅' if total_users == expected_total else '❌'}")
        print(f"• Ожидаемо на проверке: {expected_pending}, получено: {pending_users} {'✅' if pending_users == expected_pending else '❌'}")
        print(f"• Ожидаемо верифицированных: {expected_verified}, получено: {verified_users} {'✅' if verified_users == expected_verified else '❌'}")
        
        if total_users == expected_total and pending_users == expected_pending and verified_users == expected_verified:
            print("\n🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
            print("Статистика админ панели работает корректно!")
        else:
            print("\n❌ НАЙДЕНЫ ОШИБКИ В СТАТИСТИКЕ")
            
    except Exception as e:
        print(f"❌ Ошибка при получении статистики: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_admin_stats())
