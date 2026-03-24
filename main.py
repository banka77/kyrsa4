"""
Главный файл приложения - Система учёта автомобилей в автосалоне
Запуск: python main.py
"""
import sys
from PyQt6.QtWidgets import QApplication, QMessageBox
from database import Database
from login_window import LoginWindow
from admin_window import AdminWindow
from customer_window import CustomerWindow


class AutoSalonApp:
    """Главный класс приложения"""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName('Автосалон - Система учёта автомобилей')
        self.db = None
        self.current_window = None
        self.user_data = None
        
        # Подключение к БД
        if not self.connect_to_database():
            QMessageBox.critical(None, 'Ошибка', 
                               'Не удалось подключиться к базе данных!\n\n'
                               'Убедитесь что:\n'
                               '1. PostgreSQL запущен\n'
                               '2. Создана база данных "autosalon"\n'
                               '3. Параметры подключения правильные\n\n'
                               'Стандартные параметры:\n'
                               'host: localhost\n'
                               'port: 5432\n'
                               'user: postgres\n'
                               'password: postgres')
            sys.exit(1)
        
        # Показываем окно входа
        self.show_login()
    
    def connect_to_database(self):
        """Подключение к базе данных"""
        try:
            self.db = Database(
                dbname='autosalon',
                user='postgres',
                password='postgres',
                host='localhost',
                port=5432
            )
            return True
        except Exception as e:
            print(f"Ошибка подключения к БД: {e}")
            return False
    
    def show_login(self):
        """Показать окно входа"""
        self.current_window = LoginWindow(self.db)
        self.current_window.login_successful.connect(self.handle_successful_login)
        self.current_window.show()
    
    def handle_successful_login(self, user_data):
        """Обработка успешного входа"""
        self.user_data = user_data
        
        # Определяем какое окно открыть в зависимости от роли
        if user_data['role'] == 'admin':
            self.show_admin_window()
        else:
            self.show_customer_window()
    
    def show_admin_window(self):
        """Показать окно администратора"""
        self.current_window = AdminWindow(self.db, self.user_data)
        self.current_window.show()
    
    def show_customer_window(self):
        """Показать окно покупателя"""
        self.current_window = CustomerWindow(self.db, self.user_data)
        self.current_window.show()
    
    def run(self):
        """Запуск приложения"""
        return self.app.exec()


def main():
    """Точка входа в приложение"""
    print("="*60)
    print("🚗 СИСТЕМА УЧЁТА АВТОМОБИЛЕЙ В АВТОСАЛОНЕ")
    print("="*60)
    print("\n📋 Инструкция по запуску:")
    print("1. Убедитесь что PostgreSQL запущен")
    print("2. Создайте БД командой: createdb autosalon")
    print("3. Загрузите данные: psql autosalon < autosalon_db.sql")
    print("4. Запустите приложение: python main.py")
    print("\n🔑 Тестовые учётные данные:")
    print("   Администратор: admin / password")
    print("   Покупатель: user1 / password")
    print("="*60)
    print("\n🚀 Запуск приложения...\n")
    
    app = AutoSalonApp()
    sys.exit(app.run())


if __name__ == '__main__':
    main()
