import json
import os
import csv
from datetime import datetime
from typing import Dict, List, Optional
import aiofiles

class Database:
    def __init__(self, users_file: str = None, tests_file: str = None, pending_file: str = None, access_db_path: str = None):
        self.users_file = users_file or 'data/users.json'
        self.tests_file = tests_file or 'data/tests.json'
        self.pending_file = pending_file or 'data/pending_verification.json'
        self.use_access = False  # Полностью отключаем Access
        self._ensure_data_dir()
    
    def _ensure_data_dir(self):
        """Создает папку data если её нет"""
        os.makedirs('data', exist_ok=True)
        
        # Создаем пустые файлы если их нет
        for file_path in [self.users_file, self.tests_file, self.pending_file]:
            if file_path and not os.path.exists(file_path):
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump({}, f, ensure_ascii=False, indent=2)

    async def load_json(self, file_path: str) -> Dict:
        """Загружает данные из JSON файла"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                content = await f.read()
                return json.loads(content)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    async def save_json(self, file_path: str, data: Dict):
        """Сохраняет данные в JSON файл"""
        async with aiofiles.open(file_path, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(data, ensure_ascii=False, indent=2))
    
    async def get_user(self, user_id: int) -> Optional[Dict]:
        """Получает данные пользователя"""
        users = await self.load_json(self.users_file)
        return users.get(str(user_id))
    
    async def save_user(self, user_id: int, user_data: Dict):
        """Сохраняет данные пользователя"""
        users = await self.load_json(self.users_file)
        users[str(user_id)] = {
            'user_id': user_id,
            'username': user_data.get('username'),
            'first_name': user_data.get('first_name'),
            'age': user_data.get('age'),
            'km_year': user_data.get('km_year'),
            'caste': user_data.get('caste'),
            'status': user_data.get('status', 'pending'),
            'registered_at': user_data.get('registered_at', datetime.now().isoformat()),
            'test_answers': user_data.get('test_answers', []),
            'test_submitted_at': user_data.get('test_submitted_at')
        }
        await self.save_json(self.users_file, users)
    
    async def update_user(self, user_id: int, updates: Dict):
        """Обновляет данные пользователя"""
        users = await self.load_json(self.users_file)
        if str(user_id) in users:
            users[str(user_id)].update(updates)
            await self.save_json(self.users_file, users)
    
    async def get_all_users(self) -> Dict:
        """Получает всех пользователей"""
        return await self.load_json(self.users_file)
    
    async def add_pending_verification(self, user_id: int, caste: str, user_data: Dict):
        """Добавляет пользователя в очередь на верификацию"""
        pending = await self.load_json(self.pending_file)
        pending[str(user_id)] = {
            'user_id': user_id,
            'caste': caste,
            'user_data': user_data,
            'pending_since': datetime.now().isoformat()
        }
        await self.save_json(self.pending_file, pending)
    
    async def get_pending_verifications(self) -> Dict:
        """Получает список пользователей ожидающих верификацию"""
        return await self.load_json(self.pending_file)
    
    async def remove_pending_verification(self, user_id: int):
        """Удаляет пользователя из очереди верификации"""
        pending = await self.load_json(self.pending_file)
        if str(user_id) in pending:
            del pending[str(user_id)]
            await self.save_json(self.pending_file, pending)
    
    async def save_test_result(self, user_id: int, caste: str, score: int, total: int, passed: bool):
        """Сохраняет результат теста"""
        tests = await self.load_json(self.tests_file)
        test_id = f"{user_id}_{caste}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        tests[test_id] = {
            'user_id': user_id,
            'caste': caste,
            'score': score,
            'total': total,
            'percentage': round((score / total) * 100, 2) if total > 0 else 0,
            'passed': passed,
            'timestamp': datetime.now().isoformat()
        }
        await self.save_json(self.tests_file, tests)
    
    async def get_user_tests(self, user_id: int) -> List[Dict]:
        """Получает все тесты пользователя"""
        tests = await self.load_json(self.tests_file)
        return [test for test in tests.values() if test['user_id'] == user_id]
    
    async def export_to_csv(self, output_file: str = 'data/users_export.csv'):
        """Экспортирует пользователей в CSV"""
        def _export():
            try:
                # Создаем папку если нужно
                os.makedirs(os.path.dirname(output_file), exist_ok=True)
                
                # Загружаем данные синхронно для экспорта
                users = {}
                if os.path.exists(self.users_file):
                    with open(self.users_file, 'r', encoding='utf-8') as f:
                        users = json.load(f)
                
                if not users:
                    return False
                
                fieldnames = ['user_id', 'username', 'first_name', 'age', 'km_year', 'caste', 'status', 'registered_at']
                
                with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    
                    for user_data in users.values():
                        writer.writerow({
                            'user_id': user_data.get('user_id', ''),
                            'username': user_data.get('username', ''),
                            'first_name': user_data.get('first_name', ''),
                            'age': user_data.get('age', ''),
                            'km_year': user_data.get('km_year', ''),
                            'caste': user_data.get('caste', ''),
                            'status': user_data.get('status', ''),
                            'registered_at': user_data.get('registered_at', '')
                        })
                
                return True
            except Exception as e:
                print(f"Ошибка экспорта: {e}")
                return False
        
        # Выполняем экспорт синхронно
        return _export()
    
    async def get_stats(self) -> Dict:
        """Получает статистику по кастам"""
        users = await self.get_all_users()
        stats = {}
        
        for user_data in users.values():
            caste = user_data.get('caste')
            if caste:
                if caste not in stats:
                    stats[caste] = {'total': 0, 'verified': 0, 'pending': 0}
                
                stats[caste]['total'] += 1
                
                status = user_data.get('status', 'pending')
                if status == 'verified':
                    stats[caste]['verified'] += 1
                elif status == 'pending':
                    stats[caste]['pending'] += 1
        
        return stats
