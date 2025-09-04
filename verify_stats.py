#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Проверка статистики админ панели
"""
import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Database

async def verify_admin_stats():
    """Проверяем статистику админ панели"""
    
    # Инициализируем базу данных
    db = Database(
        users_file='data/users.json', 
        tests_file='data/tests.json', 
        pending_file='data/pending_verification.json'
    )
    
    print("Проверяем статистику админ панели...")
    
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
        
        print(f"Всего пользователей: {total_users}")
        print(f"На проверке: {pending_users}")
        print(f"Верифицированных: {verified_users}")
        
        # Ожидаемые значения
        expected_total = 3  # 3 пользователя в users.json
        expected_pending = 2  # 2 пользователя в pending_verification.json  
        expected_verified = 2  # 2 верифицированных пользователя
        
        success = (total_users == expected_total and 
                  pending_users == expected_pending and 
                  verified_users == expected_verified)
        
        if success:
            print("УСПЕХ: Статистика работает корректно!")
        else:
            print("ОШИБКА: Неверные значения статистики")
            
        return success
        
    except Exception as e:
        print(f"ОШИБКА: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(verify_admin_stats())
    sys.exit(0 if result else 1)
