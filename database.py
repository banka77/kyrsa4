"""
Модуль для работы с базой данных PostgreSQL
"""
import psycopg2
import os
os.environ['PGCLIENTENCODING'] = 'UTF8'
os.environ['PYTHONIOENCODING'] = 'utf-8'
from psycopg2.extras import RealDictCursor
from datetime import datetime


class Database:
    def __init__(self, dbname='autosalon_db', user='postgres', password='1234', host='localhost', port=5432):
        """Инициализация подключения к БД"""
        self.connection_params = {
            'dbname': dbname,
            'user': user,
            'password': password,
            'host': host,
            'port': port,
            'client_encoding': 'utf8'
        }
        self.conn = None
        self.connect()

    def connect(self):
        """Подключение к БД"""
        try:
            self.conn = psycopg2.connect(
                **self.connection_params,
                cursor_factory=RealDictCursor,
                options="-c client_encoding=UTF8 -c lc_messages=C"
            )
            self.conn.autocommit = False
            return True
        except Exception as e:
            print(f"Ошибка подключения к БД: {e}")
            return False

    def disconnect(self):
        """Отключение от БД"""
        if self.conn:
            self.conn.close()

    def hash_password(self, password):
        """Простое 'хеширование' для курсовой (возвращает пароль как есть)"""
        return password

    # ========== РАБОТА С ПОЛЬЗОВАТЕЛЯМИ ==========

    def authenticate_user(self, username, password):
        """Аутентификация пользователя"""
        try:
            cursor = self.conn.cursor()
            hashed_pw = self.hash_password(password)
            cursor.execute(
                "SELECT id, username, role, full_name, email, phone FROM users WHERE username = %s AND password_hash = %s",
                (username, hashed_pw)
            )
            user = cursor.fetchone()
            cursor.close()
            return user
        except Exception as e:
            print(f"Ошибка аутентификации: {e}")
            return None

    def register_user(self, username, password, full_name, email, phone, role='customer'):
        """Регистрация нового пользователя"""
        try:
            cursor = self.conn.cursor()
            hashed_pw = self.hash_password(password)
            cursor.execute(
                """INSERT INTO users (username, password_hash, role, full_name, email, phone) 
                   VALUES (%s, %s, %s, %s, %s, %s) RETURNING id""",
                (username, hashed_pw, role, full_name, email, phone)
            )
            user_id = cursor.fetchone()['id']
            self.conn.commit()
            cursor.close()
            return user_id
        except psycopg2.IntegrityError:
            self.conn.rollback()
            return None
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка регистрации: {e}")
            return None

    def get_all_users(self):
        """Получить всех пользователей"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT id, username, role, full_name, email, phone, created_at FROM users ORDER BY id")
            users = cursor.fetchall()
            cursor.close()
            return users
        except Exception as e:
            print(f"Ошибка получения пользователей: {e}")
            return []

    # ========== РАБОТА С ПРОИЗВОДИТЕЛЯМИ ==========

    def get_all_manufacturers(self):
        """Получить всех производителей"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM manufacturers ORDER BY name")
            manufacturers = cursor.fetchall()
            cursor.close()
            return manufacturers
        except Exception as e:
            print(f"Ошибка получения производителей: {e}")
            return []

    def add_manufacturer(self, name, country, website):
        """Добавить производителя"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO manufacturers (name, country, website) VALUES (%s, %s, %s) RETURNING id",
                (name, country, website)
            )
            manufacturer_id = cursor.fetchone()['id']
            self.conn.commit()
            cursor.close()
            return manufacturer_id
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка добавления производителя: {e}")
            return None

    def update_manufacturer(self, manufacturer_id, name, country, website):
        """Обновить производителя"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE manufacturers SET name = %s, country = %s, website = %s WHERE id = %s",
                (name, country, website, manufacturer_id)
            )
            self.conn.commit()
            cursor.close()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка обновления производителя: {e}")
            return False

    def delete_manufacturer(self, manufacturer_id):
        """Удалить производителя"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM manufacturers WHERE id = %s", (manufacturer_id,))
            self.conn.commit()
            cursor.close()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка удаления производителя: {e}")
            return False

    # ========== РАБОТА С МОДЕЛЯМИ ==========

    def get_all_models(self):
        """Получить все модели с информацией о производителе"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT m.*, man.name as manufacturer_name 
                FROM models m
                JOIN manufacturers man ON m.manufacturer_id = man.id
                ORDER BY man.name, m.name
            """)
            models = cursor.fetchall()
            cursor.close()
            return models
        except Exception as e:
            print(f"Ошибка получения моделей: {e}")
            return []

    def add_model(self, name, manufacturer_id, body_type, engine_type, year):
        """Добавить модель"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """INSERT INTO models (name, manufacturer_id, body_type, engine_type, year) 
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (name, manufacturer_id, body_type, engine_type, year)
            )
            model_id = cursor.fetchone()['id']
            self.conn.commit()
            cursor.close()
            return model_id
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка добавления модели: {e}")
            return None

    def update_model(self, model_id, name, manufacturer_id, body_type, engine_type, year):
        """Обновить модель"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """UPDATE models SET name = %s, manufacturer_id = %s, body_type = %s, 
                   engine_type = %s, year = %s WHERE id = %s""",
                (name, manufacturer_id, body_type, engine_type, year, model_id)
            )
            self.conn.commit()
            cursor.close()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка обновления модели: {e}")
            return False

    def delete_model(self, model_id):
        """Удалить модель"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM models WHERE id = %s", (model_id,))
            self.conn.commit()
            cursor.close()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка удаления модели: {e}")
            return False

    # ========== РАБОТА С ПОСТАВЩИКАМИ ==========

    def get_all_suppliers(self):
        """Получить всех поставщиков"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM suppliers ORDER BY name")
            suppliers = cursor.fetchall()
            cursor.close()
            return suppliers
        except Exception as e:
            print(f"Ошибка получения поставщиков: {e}")
            return []

    def add_supplier(self, name, contact_person, phone, email, address):
        """Добавить поставщика"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """INSERT INTO suppliers (name, contact_person, phone, email, address) 
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (name, contact_person, phone, email, address)
            )
            supplier_id = cursor.fetchone()['id']
            self.conn.commit()
            cursor.close()
            return supplier_id
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка добавления поставщика: {e}")
            return None

    # ========== РАБОТА С АВТОМОБИЛЯМИ ==========

    def get_all_cars(self, status=None):
        """Получить все автомобили или автомобили с определенным статусом"""
        try:
            cursor = self.conn.cursor()
            if status:
                cursor.execute("""
                    SELECT c.*, m.name as model_name, man.name as manufacturer_name,
                           s.name as supplier_name
                    FROM cars c
                    JOIN models m ON c.model_id = m.id
                    JOIN manufacturers man ON m.manufacturer_id = man.id
                    LEFT JOIN suppliers s ON c.supplier_id = s.id
                    WHERE c.status = %s
                    ORDER BY c.created_at DESC
                """, (status,))
            else:
                cursor.execute("""
                    SELECT c.*, m.name as model_name, man.name as manufacturer_name,
                           s.name as supplier_name
                    FROM cars c
                    JOIN models m ON c.model_id = m.id
                    JOIN manufacturers man ON m.manufacturer_id = man.id
                    LEFT JOIN suppliers s ON c.supplier_id = s.id
                    ORDER BY c.created_at DESC
                """)
            cars = cursor.fetchall()
            cursor.close()
            return cars
        except Exception as e:
            print(f"Ошибка получения автомобилей: {e}")
            return []

    def add_car(self, model_id, vin, year, color, price, status, supplier_id, supply_date, mileage):
        """Добавить автомобиль"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """INSERT INTO cars (model_id, vin, year, color, price, status, supplier_id, supply_date, mileage) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
                (model_id, vin, year, color, price, status, supplier_id, supply_date, mileage)
            )
            car_id = cursor.fetchone()['id']
            self.conn.commit()
            cursor.close()
            return car_id
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка добавления автомобиля: {e}")
            return None

    def update_car(self, car_id, model_id, vin, year, color, price, status, mileage):
        """Обновить автомобиль"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """UPDATE cars SET model_id = %s, vin = %s, year = %s, color = %s, 
                   price = %s, status = %s, mileage = %s WHERE id = %s""",
                (model_id, vin, year, color, price, status, mileage, car_id)
            )
            self.conn.commit()
            cursor.close()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка обновления автомобиля: {e}")
            return False

    def delete_car(self, car_id):
        """Удалить автомобиль"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM cars WHERE id = %s", (car_id,))
            self.conn.commit()
            cursor.close()
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка удаления автомобиля: {e}")
            return False

    def get_car_by_id(self, car_id):
        """Получить автомобиль по ID"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT c.*, m.name as model_name, m.body_type, m.engine_type,
                       man.name as manufacturer_name
                FROM cars c
                JOIN models m ON c.model_id = m.id
                JOIN manufacturers man ON m.manufacturer_id = man.id
                WHERE c.id = %s
            """, (car_id,))
            car = cursor.fetchone()
            cursor.close()
            return car
        except Exception as e:
            print(f"Ошибка получения автомобиля: {e}")
            return None

    # ========== РАБОТА С ПРОДАЖАМИ ==========

    def create_sale(self, car_id, customer_id, final_price, payment_type, notes=''):
        """Создать продажу"""
        try:
            cursor = self.conn.cursor()
            # Создаем запись о продаже
            cursor.execute(
                """INSERT INTO sales (car_id, customer_id, final_price, payment_type, notes) 
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (car_id, customer_id, final_price, payment_type, notes)
            )
            sale_id = cursor.fetchone()['id']

            # Обновляем статус автомобиля
            cursor.execute("UPDATE cars SET status = 'sold' WHERE id = %s", (car_id,))

            self.conn.commit()
            cursor.close()
            return sale_id
        except Exception as e:
            self.conn.rollback()
            print(f"Ошибка создания продажи: {e}")
            return None

    def get_all_sales(self):
        """Получить все продажи"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT s.*, u.full_name as customer_name, u.phone as customer_phone,
                       c.vin, m.name as model_name, man.name as manufacturer_name,
                       c.year, c.color
                FROM sales s
                JOIN users u ON s.customer_id = u.id
                JOIN cars c ON s.car_id = c.id
                JOIN models m ON c.model_id = m.id
                JOIN manufacturers man ON m.manufacturer_id = man.id
                ORDER BY s.sale_date DESC
            """)
            sales = cursor.fetchall()
            cursor.close()
            return sales
        except Exception as e:
            print(f"Ошибка получения продаж: {e}")
            return []

    def get_sale_by_id(self, sale_id):
        """Получить продажу по ID"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT s.*, u.full_name as customer_name, u.phone as customer_phone,
                       u.email as customer_email, u.username as customer_username,
                       c.vin, c.year, c.color, c.price as car_price,
                       m.name as model_name, m.body_type, m.engine_type,
                       man.name as manufacturer_name
                FROM sales s
                JOIN users u ON s.customer_id = u.id
                JOIN cars c ON s.car_id = c.id
                JOIN models m ON c.model_id = m.id
                JOIN manufacturers man ON m.manufacturer_id = man.id
                WHERE s.id = %s
            """, (sale_id,))
            sale = cursor.fetchone()
            cursor.close()
            return sale
        except Exception as e:
            print(f"Ошибка получения продажи: {e}")
            return None

    # ========== ОТЧЕТЫ И СТАТИСТИКА ==========

    def get_statistics(self):
        """Получить статистику"""
        try:
            cursor = self.conn.cursor()
            stats = {}

            # Общее количество автомобилей
            cursor.execute("SELECT COUNT(*) as total FROM cars")
            stats['total_cars'] = cursor.fetchone()['total']

            # Доступные автомобили
            cursor.execute("SELECT COUNT(*) as available FROM cars WHERE status = 'available'")
            stats['available_cars'] = cursor.fetchone()['available']

            # Проданные автомобили
            cursor.execute("SELECT COUNT(*) as sold FROM cars WHERE status = 'sold'")
            stats['sold_cars'] = cursor.fetchone()['sold']

            # Общая сумма продаж
            cursor.execute("SELECT COALESCE(SUM(final_price), 0) as total FROM sales")
            stats['total_sales_amount'] = float(cursor.fetchone()['total'])

            # Количество продаж
            cursor.execute("SELECT COUNT(*) as total FROM sales")
            stats['total_sales_count'] = cursor.fetchone()['total']

            cursor.close()
            return stats
        except Exception as e:
            print(f"Ошибка получения статистики: {e}")
            return {}