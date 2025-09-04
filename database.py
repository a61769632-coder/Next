import json
import os
import csv
from datetime import datetime
from typing import Dict, List, Optional
import aiofiles
import logging
try:
    import pyodbc  # optional, Access disabled by default
except Exception:
    pyodbc = None
import asyncio

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, users_file: str = None, tests_file: str = None, pending_file: str = None, access_db_path: str = None):
        self.users_file = users_file
        self.tests_file = tests_file
        self.pending_file = pending_file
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
    
    def _init_access_connection(self):
        """Инициализация подключения к Access"""
        try:
            self.conn_string = f"DRIVER={{Microsoft Access Driver (*.mdb, *.accdb)}};DBQ={self.access_db_path};"
            # Проверяем подключение и создаем таблицы
            conn = pyodbc.connect(self.conn_string)
            self._create_tables(conn)
            # Мигрируем данные из JSON в Access если они есть
            self._migrate_json_to_access(conn)
            conn.close()
            print("✅ Access база данных подключена успешно")
        except Exception as e:
            print(f"❌ Ошибка подключения к Access: {e}")
            print("🔄 Переключение на JSON файлы...")
            self.use_access = False
            self._ensure_data_dir()
    
    def _create_tables(self, conn):
        """Создает необходимые таблицы в Access"""
        cursor = conn.cursor()
        
        # Создаем таблицу Users
        try:
            cursor.execute("SELECT COUNT(*) FROM Users")
        except:
            print("📋 Создание таблицы Users...")
            cursor.execute("""
                CREATE TABLE Users (
                    user_id LONG PRIMARY KEY,
                    username TEXT(255),
                    first_name TEXT(255),
                    age LONG,
                    km_year LONG,
                    caste TEXT(255),
                    status TEXT(50),
                    registered_at TEXT(255)
                )
            """)
        
        # Создаем таблицу PendingVerifications
        try:
            cursor.execute("SELECT COUNT(*) FROM PendingVerifications")
        except:
            print("📋 Создание таблицы PendingVerifications...")
            cursor.execute("""
                CREATE TABLE PendingVerifications (
                    user_id LONG PRIMARY KEY,
                    caste TEXT(255),
                    user_data MEMO,
                    pending_since TEXT(255)
                )
            """)
        
        # Создаем таблицу Tests
        try:
            cursor.execute("SELECT COUNT(*) FROM Tests")
        except:
            print("📋 Создание таблицы Tests...")
            cursor.execute("""
                CREATE TABLE Tests (
                    user_id LONG PRIMARY KEY,
                    test_results MEMO,
                    completed_at TEXT(255)
                )
            """)
        
        conn.commit()
        print("✅ Все таблицы созданы успешно")
    
    def _migrate_json_to_access(self, conn):
        """Мигрирует данные из JSON файлов в Access базу"""
        try:
            cursor = conn.cursor()
            
            # Миграция пользователей
            if os.path.exists('data/users.json'):
                with open('data/users.json', 'r', encoding='utf-8') as f:
                    users_data = json.load(f)
                
                for user_id, user_data in users_data.items():
                    # Проверяем есть ли уже пользователь
                    cursor.execute("SELECT user_id FROM Users WHERE user_id = ?", (int(user_id),))
                    if not cursor.fetchone():
                        cursor.execute("""
                            INSERT INTO Users (user_id, username, first_name, age, km_year, caste, status, registered_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            int(user_id),
                            str(user_data.get('username', '')),
                            str(user_data.get('first_name', '')),
                            int(user_data.get('age', 0)),
                            int(user_data.get('km_year', 0)),
                            str(user_data.get('caste', '')),
                            str(user_data.get('status', 'pending')),
                            str(user_data.get('registered_at', ''))
                        ))
                        print(f"📥 Мигрирован пользователь: {user_data.get('first_name')}")
            
            # Миграция заявок на верификацию
            if os.path.exists('data/pending_verification.json'):
                with open('data/pending_verification.json', 'r', encoding='utf-8') as f:
                    pending_data = json.load(f)
                
                for user_id, pending_info in pending_data.items():
                    # Проверяем есть ли уже заявка
                    cursor.execute("SELECT user_id FROM PendingVerifications WHERE user_id = ?", (int(user_id),))
                    if not cursor.fetchone():
                        cursor.execute("""
                            INSERT INTO PendingVerifications (user_id, caste, user_data, pending_since)
                            VALUES (?, ?, ?, ?)
                        """, (
                            int(user_id),
                            str(pending_info.get('caste', '')),
                            json.dumps(pending_info.get('user_data', {}), ensure_ascii=False),
                            str(pending_info.get('pending_since', ''))
                        ))
                        print(f"📥 Мигрирована заявка: {pending_info.get('user_data', {}).get('first_name')}")
            
            # Миграция результатов тестов
            if os.path.exists('data/tests.json'):
                with open('data/tests.json', 'r', encoding='utf-8') as f:
                    tests_data = json.load(f)
                
                for user_id, test_results in tests_data.items():
                    # Проверяем есть ли уже результат
                    cursor.execute("SELECT user_id FROM Tests WHERE user_id = ?", (int(user_id),))
                    if not cursor.fetchone():
                        cursor.execute("""
                            INSERT INTO Tests (user_id, test_results, completed_at)
                            VALUES (?, ?, ?)
                        """, (
                            int(user_id),
                            json.dumps(test_results, ensure_ascii=False),
                            str(datetime.now().isoformat())
                        ))
                        print(f"📥 Мигрированы результаты теста для пользователя {user_id}")
            
            conn.commit()
            print("✅ Миграция данных завершена")
            
        except Exception as e:
            print(f"⚠️ Ошибка миграции данных: {e}")
            # Не критично, продолжаем работать
    
    def _get_connection(self):
        """Получает подключение к базе данных Access"""
        return pyodbc.connect(self.conn_string)
    
    async def load_json(self, file_path: str) -> Dict:
        """Загружает данные из JSON файла"""
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                content = await f.read()
                data = json.loads(content) if content.strip() else {}
                logger.debug(f"Loaded JSON from {file_path}: {len(data) if isinstance(data, dict) else 'list'} items")
                return data
        except (FileNotFoundError, json.JSONDecodeError):
            logger.warning(f"JSON load fallback to empty for {file_path}")
            return {}
    
    async def save_json(self, file_path: str, data: Dict):
        """Сохраняет данные в JSON файл"""
        async with aiofiles.open(file_path, 'w', encoding='utf-8') as f:
            payload = json.dumps(data, ensure_ascii=False, indent=2)
            await f.write(payload)
        logger.info(f"Saved JSON to {file_path} ({len(payload)} bytes)")
    
    async def get_user(self, user_id: int) -> Optional[Dict]:
        """Получает данные пользователя"""
        users = await self.load_json(self.users_file)
        return users.get(str(user_id))
    
    async def _get_user_from_access(self, user_id: int) -> Optional[Dict]:
        """Получает пользователя из Access базы"""
        def _query():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM Users WHERE user_id = ?", (user_id,))
                row = cursor.fetchone()
                
                if row:
                    columns = [column[0] for column in cursor.description]
                    result = dict(zip(columns, row))
                    conn.close()
                    return result
                
                conn.close()
                return None
            except Exception as e:
                print(f"Ошибка Access получения пользователя: {e}")
                print("🔄 Переключение на JSON...")
                self.use_access = False
                return None

    async def save_user(self, user_id: int, user_data: Dict):
        """Сохраняет/создает пользователя в JSON"""
        users = await self.load_json(self.users_file)
        # Гарантируем наличие user_id внутри записи
        user_data = dict(user_data)
        user_data.setdefault('user_id', user_id)
        users[str(user_id)] = user_data
        logger.info(f"save_user called for user_id={user_id}, keys={list(user_data.keys())}")
        await self.save_json(self.users_file, users)
        logger.info(f"save_user completed for user_id={user_id}")
    
    async def _save_user_to_access(self, user_id: int, user_data: Dict):
        """Сохраняет пользователя в Access базу"""
        def _save():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                # Проверяем существует ли пользователь
                cursor.execute("SELECT user_id FROM Users WHERE user_id = ?", (user_id,))
                exists = cursor.fetchone()
                
                if exists:
                    # Обновляем
                    cursor.execute("""
                        UPDATE Users SET 
                        username = ?, first_name = ?, age = ?, km_year = ?, 
                        caste = ?, status = ?, registered_at = ?
                        WHERE user_id = ?
                    """, (
                        str(user_data.get('username', '')),
                        str(user_data.get('first_name', '')),
                        int(user_data.get('age', 0)),
                        int(user_data.get('km_year', 0)),
                        str(user_data.get('caste', '')),
                        str(user_data.get('status', 'pending')),
                        str(user_data.get('registered_at', datetime.now().isoformat())),
                        int(user_id)
                    ))
                else:
                    # Создаем нового
                    cursor.execute("""
                        INSERT INTO Users (user_id, username, first_name, age, km_year, caste, status, registered_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        int(user_id),
                        str(user_data.get('username', '')),
                        str(user_data.get('first_name', '')),
                        int(user_data.get('age', 0)),
                        int(user_data.get('km_year', 0)),
                        str(user_data.get('caste', '')),
                        str(user_data.get('status', 'pending')),
                        str(user_data.get('registered_at', datetime.now().isoformat()))
                    ))
                
                conn.commit()
                conn.close()
            except Exception as e:
                print(f"Ошибка Access сохранения пользователя: {e}")
                print("🔄 Переключение на JSON...")
                self.use_access = False
        
        await asyncio.get_event_loop().run_in_executor(None, _save)
    
    async def update_user(self, user_id: int, updates: Dict):
        """Обновляет данные пользователя"""
        if self.use_access:
            await self._update_user_in_access(user_id, updates)
        else:
            users = await self.load_json(self.users_file)
            if str(user_id) in users:
                users[str(user_id)].update(updates)
                await self.save_json(self.users_file, users)
    
    async def _update_user_in_access(self, user_id: int, updates: Dict):
        """Обновляет пользователя в Access базе"""
        def _update():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                # Строим SQL запрос для обновления
                set_clauses = []
                values = []
                
                for key, value in updates.items():
                    set_clauses.append(f"{key} = ?")
                    values.append(value)
                
                if set_clauses:
                    values.append(user_id)
                    sql = f"UPDATE Users SET {', '.join(set_clauses)} WHERE user_id = ?"
                    cursor.execute(sql, values)
                    conn.commit()
                
                conn.close()
            except Exception as e:
                print(f"Ошибка обновления пользователя в Access: {e}")
                print("🔄 Переключение на JSON...")
                # Fallback на JSON при ошибке
                self.use_access = False
                raise e
        
        try:
            await asyncio.get_event_loop().run_in_executor(None, _update)
        except:
            # Если Access не работает, используем JSON
            users = await self.load_json(self.users_file)
            if str(user_id) in users:
                users[str(user_id)].update(updates)
                await self.save_json(self.users_file, users)
    
    async def get_all_users(self) -> Dict:
        """Получает всех пользователей"""
        if self.use_access:
            return await self._get_all_users_from_access()
        else:
            return await self.load_json(self.users_file)
    
    async def _get_all_users_from_access(self) -> Dict:
        """Получает всех пользователей из Access"""
        def _query():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM Users")
                rows = cursor.fetchall()
                columns = [column[0] for column in cursor.description]
                conn.close()
                
                users = {}
                for row in rows:
                    user_data = dict(zip(columns, row))
                    users[str(user_data['user_id'])] = user_data
                return users
            except Exception as e:
                print(f"Ошибка получения всех пользователей: {e}")
                return {}
        
        return await asyncio.get_event_loop().run_in_executor(None, _query)
    
    async def add_pending_verification(self, user_id: int, caste: str, user_data: Dict):
        """Добавляет пользователя в очередь на верификацию"""
        if self.use_access:
            await self._add_pending_to_access(user_id, caste, user_data)
        else:
            pending = await self.load_json(self.pending_file)
            pending[str(user_id)] = {
                'user_id': user_id,
                'caste': caste,
                'user_data': user_data,
                'pending_since': datetime.now().isoformat()
            }
            logger.info(f"add_pending_verification called for user_id={user_id}, caste={caste}")
            await self.save_json(self.pending_file, pending)
            logger.info(f"add_pending_verification completed for user_id={user_id}")
    
    async def _add_pending_to_access(self, user_id: int, caste: str, user_data: Dict):
        """Добавляет пользователя в очередь верификации в Access"""
        def _save():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                # Проверяем существует ли таблица PendingVerifications
                try:
                    cursor.execute("SELECT COUNT(*) FROM PendingVerifications")
                except:
                    # Создаем таблицу если её нет
                    cursor.execute("""
                        CREATE TABLE PendingVerifications (
                            user_id LONG,
                            caste TEXT,
                            user_data MEMO,
                            pending_since TEXT
                        )
                    """)
                
                # Удаляем старую запись если есть
                cursor.execute("DELETE FROM PendingVerifications WHERE user_id = ?", (user_id,))
                
                # Добавляем новую
                cursor.execute("""
                    INSERT INTO PendingVerifications (user_id, caste, user_data, pending_since)
                    VALUES (?, ?, ?, ?)
                """, (
                    user_id,
                    caste,
                    json.dumps(user_data, ensure_ascii=False),
                    datetime.now().isoformat()
                ))
                
                conn.commit()
                conn.close()
            except Exception as e:
                print(f"Ошибка добавления в очередь: {e}")
        
        await asyncio.get_event_loop().run_in_executor(None, _save)
    
    async def get_pending_verifications(self) -> Dict:
        """Получает список пользователей ожидающих верификацию"""
        if self.use_access:
            return await self._get_pending_from_access()
        else:
            return await self.load_json(self.pending_file)
    
    async def _get_pending_from_access(self) -> Dict:
        """Получает ожидающих верификацию из Access"""
        def _query():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                try:
                    cursor.execute("SELECT * FROM PendingVerifications")
                    rows = cursor.fetchall()
                    columns = [column[0] for column in cursor.description]
                    
                    pending = {}
                    for row in rows:
                        data = dict(zip(columns, row))
                        try:
                            user_data = json.loads(data['user_data'])
                        except:
                            user_data = {}
                        
                        pending[str(data['user_id'])] = {
                            'user_id': data['user_id'],
                            'caste': data['caste'],
                            'user_data': user_data,
                            'pending_since': data['pending_since']
                        }
                    
                    conn.close()
                    return pending
                except:
                    # Таблица не существует
                    conn.close()
                    return {}
            except Exception as e:
                print(f"Ошибка получения pending: {e}")
                return {}
        
        return await asyncio.get_event_loop().run_in_executor(None, _query)
    
    async def remove_pending_verification(self, user_id: int):
        """Удаляет пользователя из очереди верификации"""
        if self.use_access:
            await self._remove_pending_from_access(user_id)
        else:
            pending = await self.load_json(self.pending_file)
            if str(user_id) in pending:
                pending.pop(str(user_id), None)
                logger.info(f"remove_pending_verification: removed user_id={user_id} from JSON pending")
                await self.save_json(self.pending_file, pending)
                logger.info(f"remove_pending_verification: JSON pending saved after removing user_id={user_id}")
            else:
                logger.info(f"remove_pending_verification: user_id={user_id} not found in JSON pending")

    async def _remove_pending_from_access(self, user_id: int):
        """Удаляет пользователя из очереди верификации в Access"""
        def _delete():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM PendingVerifications WHERE user_id = ?", (user_id,))
                conn.commit()
                conn.close()
            except Exception as e:
                print(f"Ошибка удаления из очереди: {e}")
        
        await asyncio.get_event_loop().run_in_executor(None, _delete)
    
    async def save_test_result(self, user_id: int, caste: str, score: int, total: int, passed: bool):
        """Сохраняет результат теста"""
        if self.use_access:
            await self._save_test_to_access(user_id, caste, score, total, passed)
        else:
            tests = await self.load_json(self.tests_file)
            test_id = f"{user_id}_{caste}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            tests[test_id] = {
                'user_id': user_id,
                'caste': caste,
                'score': score,
                'total': total,
                'percentage': round((score / total) * 100, 2),
                'passed': passed,
                'timestamp': datetime.now().isoformat()
            }
            logger.info(f"save_test_result called for user_id={user_id}, caste={caste}, total={total}")
            await self.save_json(self.tests_file, tests)
            logger.info(f"save_test_result completed for user_id={user_id}, test_id={test_id}")
    
    async def _save_test_to_access(self, user_id: int, caste: str, score: int, total: int, passed: bool):
        """Сохраняет результат теста в Access"""
        def _save():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                # Проверяем существует ли таблица Tests
                try:
                    cursor.execute("SELECT COUNT(*) FROM Tests")
                except:
                    # Создаем таблицу если её нет
                    cursor.execute("""
                        CREATE TABLE Tests (
                            test_id TEXT,
                            user_id LONG,
                            caste TEXT,
                            score LONG,
                            total LONG,
                            percentage DOUBLE,
                            passed YESNO,
                            timestamp TEXT
                        )
                    """)
                
                test_id = f"{user_id}_{caste}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                percentage = round((score / total) * 100, 2)
                
                cursor.execute("""
                    INSERT INTO Tests (test_id, user_id, caste, score, total, percentage, passed, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    test_id,
                    user_id,
                    caste,
                    score,
                    total,
                    percentage,
                    passed,
                    datetime.now().isoformat()
                ))
                
                conn.commit()
                conn.close()
            except Exception as e:
                print(f"Ошибка сохранения теста: {e}")
        
        await asyncio.get_event_loop().run_in_executor(None, _save)
    
    async def get_user_tests(self, user_id: int) -> List[Dict]:
        """Получает все тесты пользователя"""
        if self.use_access:
            return await self._get_user_tests_from_access(user_id)
        else:
            tests = await self.load_json(self.tests_file)
            return [test for test in tests.values() if test['user_id'] == user_id]
    
    async def _get_user_tests_from_access(self, user_id: int) -> List[Dict]:
        """Получает тесты пользователя из Access"""
        def _query():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                try:
                    cursor.execute("SELECT * FROM Tests WHERE user_id = ?", (user_id,))
                    rows = cursor.fetchall()
                    columns = [column[0] for column in cursor.description]
                    
                    tests = []
                    for row in rows:
                        test_data = dict(zip(columns, row))
                        tests.append(test_data)
                    
                    conn.close()
                    return tests
                except:
                    # Таблица не существует
                    conn.close()
                    return []
            except Exception as e:
                print(f"Ошибка получения тестов: {e}")
                return []
        
        return await asyncio.get_event_loop().run_in_executor(None, _query)
    
    async def export_to_csv(self, output_file: str = 'data/users_export.csv'):
        """Экспортирует пользователей в CSV"""
        def _export():
            try:
                users = {}
                if self.use_access:
                    # Экспорт из Access
                    conn = self._get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT * FROM Users")
                    rows = cursor.fetchall()
                    columns = [column[0] for column in cursor.description]
                    
                    for row in rows:
                        user_data = dict(zip(columns, row))
                        users[str(user_data['user_id'])] = user_data
                    
                    conn.close()
                else:
                    # Экспорт из JSON (синхронно)
                    if os.path.exists(self.users_file):
                        with open(self.users_file, 'r', encoding='utf-8') as f:
                            users = json.load(f)
                
                if not users:
                    return False
                
                # Создаем папку если нужно
                os.makedirs(os.path.dirname(output_file), exist_ok=True)
                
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
        
        return await asyncio.get_event_loop().run_in_executor(None, _export)
    
    async def get_stats(self) -> Dict:
        """Получает статистику по кастам"""
        if self.use_access:
            return await self._get_stats_from_access()
        else:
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
    
    async def _get_stats_from_access(self) -> Dict:
        """Получает статистику из Access"""
        def _query():
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT caste, status, COUNT(*) as count
                    FROM Users 
                    WHERE caste IS NOT NULL AND caste <> ''
                    GROUP BY caste, status
                """)
                
                rows = cursor.fetchall()
                conn.close()
                
                stats = {}
                for row in rows:
                    caste, status, count = row
                    if caste not in stats:
                        stats[caste] = {'total': 0, 'verified': 0, 'pending': 0}
                    
                    stats[caste]['total'] += count
                    if status == 'verified':
                        stats[caste]['verified'] = count
                    elif status == 'pending':
                        stats[caste]['pending'] = count
                
                return stats
            except Exception as e:
                print(f"Ошибка получения статистики: {e}")
                return {}
        
        return await asyncio.get_event_loop().run_in_executor(None, _query)
