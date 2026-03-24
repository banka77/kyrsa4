"""
Окно входа и регистрации пользователя
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QTabWidget,
                             QFormLayout, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPalette, QColor


class LoginWindow(QWidget):
    """Окно входа и регистрации"""
    
    login_successful = pyqtSignal(dict)  # Сигнал успешного входа с данными пользователя
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        """Инициализация UI"""
        self.setWindowTitle('Автосалон - Вход в систему')
        self.setFixedSize(550, 650)
        self.center_window()

        # Применяем стиль
        self.apply_styles()

        # Основной layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(20)

        # Заголовок
        title = QLabel('🚗 Система учёта автомобилей')
        title.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet('color: #2c3e50; margin-bottom: 10px;')
        main_layout.addWidget(title)

        subtitle = QLabel('АвтоСалон Премиум')
        subtitle.setFont(QFont('Arial', 12))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet('color: #7f8c8d; margin-bottom: 20px;')
        main_layout.addWidget(subtitle)

        # Вкладки для входа и регистрации
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                background: white;
                padding: 10px;
            }
            QTabBar::tab {
                background: #ecf0f1;
                padding: 10px 30px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background: white;
                border-bottom: 2px solid #3498db;
            }
        """)

        # Вкладка входа
        login_tab = self.create_login_tab()
        self.tabs.addTab(login_tab, '🔑 Вход')

        # Вкладка регистрации
        register_tab = self.create_register_tab()
        self.tabs.addTab(register_tab, '📝 Регистрация')

        main_layout.addWidget(self.tabs)

        self.setLayout(main_layout)

    def create_login_tab(self):
        """Создание вкладки входа"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Форма входа
        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        # Логин
        self.login_username = QLineEdit()
        self.login_username.setPlaceholderText('Enter login')
        self.login_username.setStyleSheet(self.input_style())
        form_layout.addRow('Логин:', self.login_username)

        # Пароль
        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText('Enter password')
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_password.setStyleSheet(self.input_style())
        self.login_password.returnPressed.connect(self.handle_login)
        form_layout.addRow('Пароль:', self.login_password)

        layout.addLayout(form_layout)
        layout.addSpacing(10)

        # Кнопка входа
        login_btn = QPushButton('Войти')
        login_btn.setStyleSheet(self.button_style('#3498db', '#2980b9'))
        login_btn.setMinimumHeight(45)
        login_btn.setFont(QFont('Arial', 11, QFont.Weight.Bold))
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)

        # Подсказка для быстрого входа
        hint = QLabel('💡 Для быстрого входа:\nАдмин - admin / password\nПокупатель - user1 / password')
        hint.setStyleSheet('color: #7f8c8d; font-size: 10px; padding: 10px; background: #ecf0f1; border-radius: 5px;')
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(hint)

        layout.addStretch()
        widget.setLayout(layout)
        return widget

    def create_register_tab(self):
        """Создание вкладки регистрации"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Форма регистрации
        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        # Логин
        self.reg_username = QLineEdit()
        self.reg_username.setPlaceholderText('Login')
        self.reg_username.setStyleSheet(self.input_style())
        form_layout.addRow('Логин:', self.reg_username)

        # Пароль
        self.reg_password = QLineEdit()
        self.reg_password.setPlaceholderText('Password')
        self.reg_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_password.setStyleSheet(self.input_style())
        form_layout.addRow('Пароль:', self.reg_password)

        # Подтверждение пароля
        self.reg_password_confirm = QLineEdit()
        self.reg_password_confirm.setPlaceholderText('Repeat password')
        self.reg_password_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_password_confirm.setStyleSheet(self.input_style())
        form_layout.addRow('Подтверждение:', self.reg_password_confirm)

        # ФИО
        self.reg_fullname = QLineEdit()
        self.reg_fullname.setPlaceholderText('Ivan Ivanov')
        self.reg_fullname.setStyleSheet(self.input_style())
        form_layout.addRow('ФИО:', self.reg_fullname)

        # Email
        self.reg_email = QLineEdit()
        self.reg_email.setPlaceholderText('example@mail.ru')
        self.reg_email.setStyleSheet(self.input_style())
        form_layout.addRow('Email:', self.reg_email)

        # Телефон
        self.reg_phone = QLineEdit()
        self.reg_phone.setPlaceholderText('+7-900-123-45-67')
        self.reg_phone.setStyleSheet(self.input_style())
        form_layout.addRow('Телефон:', self.reg_phone)

        layout.addLayout(form_layout)
        layout.addSpacing(10)

        # Кнопка регистрации
        register_btn = QPushButton('Зарегистрироваться')
        register_btn.setStyleSheet(self.button_style('#27ae60', '#229954'))
        register_btn.setMinimumHeight(45)
        register_btn.setFont(QFont('Arial', 11, QFont.Weight.Bold))
        register_btn.clicked.connect(self.handle_register)
        layout.addWidget(register_btn)

        layout.addStretch()
        widget.setLayout(layout)
        return widget

    def handle_login(self):
        """Обработка входа"""
        username = self.login_username.text().strip()
        password = self.login_password.text()

        if not username or not password:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля!')
            return

        # Проверка в БД
        user = self.db.authenticate_user(username, password)

        if user:
            QMessageBox.information(self, 'Успех', f'Добро пожаловать, {user["full_name"]}!')
            self.login_successful.emit(dict(user))
            self.close()
        else:
            QMessageBox.critical(self, 'Ошибка', 'Неверный логин или пароль!')
            self.login_password.clear()

    def handle_register(self):
        """Обработка регистрации"""
        username = self.reg_username.text().strip()
        password = self.reg_password.text()
        password_confirm = self.reg_password_confirm.text()
        fullname = self.reg_fullname.text().strip()
        email = self.reg_email.text().strip()
        phone = self.reg_phone.text().strip()

        # Валидация
        if not all([username, password, fullname, email, phone]):
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля!')
            return

        if password != password_confirm:
            QMessageBox.warning(self, 'Ошибка', 'Пароли не совпадают!')
            return

        if len(password) < 6:
            QMessageBox.warning(self, 'Ошибка', 'Пароль должен быть не менее 6 символов!')
            return

        # Регистрация в БД
        user_id = self.db.register_user(username, password, fullname, email, phone, 'customer')

        if user_id:
            QMessageBox.information(self, 'Успех', 'Регистрация успешна! Теперь вы можете войти.')
            # Очистка полей
            self.reg_username.clear()
            self.reg_password.clear()
            self.reg_password_confirm.clear()
            self.reg_fullname.clear()
            self.reg_email.clear()
            self.reg_phone.clear()
            # Переключаемся на вкладку входа
            self.tabs.setCurrentIndex(0)
            self.login_username.setText(username)
        else:
            QMessageBox.critical(self, 'Ошибка', 'Пользователь с таким логином уже существует!')

    def center_window(self):
        """Центрирование окна"""
        screen = self.screen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

    def apply_styles(self):
        """Применение общих стилей"""
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f6fa;
                font-family: Arial;
            }
            QLabel {
                color: #2c3e50;
            }
        """)

    def input_style(self):
        """Стиль для полей ввода"""
        return """
            QLineEdit {
                padding: 12px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background: white;
                font-size: 14px;
                min-height: 35px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """

    def button_style(self, bg_color, hover_color):
        """Стиль для кнопок"""
        return f"""
            QPushButton {{
                background-color: {bg_color};
                color: white;
                border: none;
                border-radius: 5px;
                padding: 12px;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:pressed {{
                background-color: {hover_color};
            }}
        """