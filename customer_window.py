"""
Окно покупателя - просмотр автомобилей и покупка
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QTableWidget, QTableWidgetItem,
                             QMessageBox, QDialog, QFormLayout, QComboBox, QTextEdit,
                             QLineEdit, QHeaderView, QFrame, QGroupBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from document_generator import DocumentGenerator
import os


class CustomerWindow(QMainWindow):
    """Окно покупателя"""
    
    def __init__(self, db, user_data):
        super().__init__()
        self.db = db
        self.user_data = user_data
        self.doc_generator = DocumentGenerator()
        self.init_ui()
        self.load_available_cars()
    
    def init_ui(self):
        """Инициализация UI"""
        self.setWindowTitle(f'Автосалон - Покупатель: {self.user_data["full_name"]}')
        self.setGeometry(100, 100, 1400, 800)
        self.center_window()
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Шапка
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Основной контент
        content = self.create_content()
        main_layout.addWidget(content, stretch=1)
        
        central_widget.setLayout(main_layout)
        
        # Применяем стили
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f6fa;
            }
            QLabel {
                color: #2c3e50;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                gridline-color: #ecf0f1;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)
    
    def create_header(self):
        """Создание шапки"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        
        layout = QHBoxLayout()
        
        # Заголовок
        title_layout = QVBoxLayout()
        title = QLabel('🚗 Доступные автомобили')
        title.setFont(QFont('Arial', 18, QFont.Weight.Bold))
        title.setStyleSheet('color: #2c3e50;')
        
        subtitle = QLabel(f'Пользователь: {self.user_data["full_name"]} | {self.user_data["email"]}')
        subtitle.setStyleSheet('color: #7f8c8d; font-size: 12px;')
        
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        layout.addLayout(title_layout)
        
        layout.addStretch()
        
        # Кнопка обновления
        refresh_btn = QPushButton('🔄 Обновить')
        refresh_btn.clicked.connect(self.load_available_cars)
        layout.addWidget(refresh_btn)
        
        # Кнопка выхода
        logout_btn = QPushButton('🚪 Выход')
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)
        
        frame.setLayout(layout)
        return frame
    
    def create_content(self):
        """Создание основного контента"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Инфо панель
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #e8f4f8;
                border-left: 4px solid #3498db;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        info_layout = QHBoxLayout()
        info_label = QLabel('ℹ️ Выберите автомобиль и нажмите "Купить" для оформления покупки')
        info_label.setStyleSheet('color: #2c3e50; font-size: 12px;')
        info_layout.addWidget(info_label)
        info_frame.setLayout(info_layout)
        layout.addWidget(info_frame)
        
        # Таблица автомобилей
        self.cars_table = QTableWidget()
        self.cars_table.setColumnCount(9)
        self.cars_table.setHorizontalHeaderLabels([
            'ID', 'Производитель', 'Модель', 'Год', 'Цвет', 
            'Цена (₽)', 'Тип кузова', 'Двигатель', 'VIN'
        ])
        
        # Настройка таблицы
        header = self.cars_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.cars_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.cars_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.cars_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.cars_table.verticalHeader().setVisible(False)
        self.cars_table.setAlternatingRowColors(True)
        
        layout.addWidget(self.cars_table)
        
        # Кнопки действий
        actions_layout = QHBoxLayout()
        actions_layout.addStretch()
        
        buy_btn = QPushButton('🛒 Купить автомобиль')
        buy_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                padding: 12px 30px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        buy_btn.clicked.connect(self.buy_car)
        actions_layout.addWidget(buy_btn)
        
        layout.addLayout(actions_layout)
        
        widget.setLayout(layout)
        return widget
    
    def load_available_cars(self):
        """Загрузка доступных автомобилей"""
        cars = self.db.get_all_cars(status='available')
        
        self.cars_table.setRowCount(len(cars))
        
        for row, car in enumerate(cars):
            self.cars_table.setItem(row, 0, QTableWidgetItem(str(car['id'])))
            self.cars_table.setItem(row, 1, QTableWidgetItem(car['manufacturer_name']))
            self.cars_table.setItem(row, 2, QTableWidgetItem(car['model_name']))
            self.cars_table.setItem(row, 3, QTableWidgetItem(str(car['year'])))
            self.cars_table.setItem(row, 4, QTableWidgetItem(car['color']))
            self.cars_table.setItem(row, 5, QTableWidgetItem(f"{car['price']:,.2f}"))
            
            # Получаем дополнительную инфо о модели
            models = self.db.get_all_models()
            model_info = next((m for m in models if m['id'] == car['model_id']), None)
            
            if model_info:
                self.cars_table.setItem(row, 6, QTableWidgetItem(model_info.get('body_type', '-')))
                self.cars_table.setItem(row, 7, QTableWidgetItem(model_info.get('engine_type', '-')))
            else:
                self.cars_table.setItem(row, 6, QTableWidgetItem('-'))
                self.cars_table.setItem(row, 7, QTableWidgetItem('-'))
            
            self.cars_table.setItem(row, 8, QTableWidgetItem(car['vin']))
    
    def buy_car(self):
        """Покупка автомобиля"""
        selected_rows = self.cars_table.selectedItems()
        
        if not selected_rows:
            QMessageBox.warning(self, 'Ошибка', 'Выберите автомобиль для покупки!')
            return
        
        row = self.cars_table.currentRow()
        car_id = int(self.cars_table.item(row, 0).text())
        manufacturer = self.cars_table.item(row, 1).text()
        model = self.cars_table.item(row, 2).text()
        price = float(self.cars_table.item(row, 5).text().replace(',', '').replace(' ', ''))
        
        # Диалог подтверждения покупки
        dialog = PurchaseDialog(self, car_id, manufacturer, model, price)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            payment_type = dialog.get_payment_type()
            notes = dialog.get_notes()
            
            # Создаем продажу
            sale_id = self.db.create_sale(
                car_id=car_id,
                customer_id=self.user_data['id'],
                final_price=price,
                payment_type=payment_type,
                notes=notes
            )
            
            if sale_id:
                # Получаем данные о продаже для документов
                sale_data = self.db.get_sale_by_id(sale_id)
                
                # Генерируем документы
                try:
                    contract_path, act_path = self.doc_generator.generate_both_documents(sale_data)
                    
                    msg = QMessageBox()
                    msg.setIcon(QMessageBox.Icon.Information)
                    msg.setWindowTitle('Успех')
                    msg.setText('Покупка успешно оформлена!')
                    msg.setInformativeText(
                        f'Договор купли-продажи: {os.path.basename(contract_path)}\n'
                        f'Акт приема-передачи: {os.path.basename(act_path)}\n\n'
                        f'Документы сохранены в папку: documents/'
                    )
                    msg.setDetailedText(f'Полные пути:\n{contract_path}\n{act_path}')
                    msg.exec()
                    
                except Exception as e:
                    QMessageBox.warning(self, 'Предупреждение', 
                                      f'Покупка оформлена, но произошла ошибка при генерации документов:\n{str(e)}')
                
                # Обновляем список
                self.load_available_cars()
            else:
                QMessageBox.critical(self, 'Ошибка', 'Не удалось оформить покупку!')
    
    def logout(self):
        """Выход из системы"""
        reply = QMessageBox.question(self, 'Выход', 'Вы уверены, что хотите выйти?',
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            self.close()
    
    def center_window(self):
        """Центрирование окна"""
        screen = self.screen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)


class PurchaseDialog(QDialog):
    """Диалог оформления покупки"""
    
    def __init__(self, parent, car_id, manufacturer, model, price):
        super().__init__(parent)
        self.car_id = car_id
        self.manufacturer = manufacturer
        self.model = model
        self.price = price
        self.init_ui()
    
    def init_ui(self):
        """Инициализация UI"""
        self.setWindowTitle('Оформление покупки')
        self.setFixedSize(500, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # Информация об автомобиле
        info_group = QGroupBox('Информация об автомобиле')
        info_layout = QFormLayout()
        
        info_layout.addRow('Производитель:', QLabel(self.manufacturer))
        info_layout.addRow('Модель:', QLabel(self.model))
        
        price_label = QLabel(f"{self.price:,.2f} ₽")
        price_label.setStyleSheet('font-weight: bold; color: #27ae60; font-size: 16px;')
        info_layout.addRow('Цена:', price_label)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Способ оплаты
        payment_group = QGroupBox('Способ оплаты')
        payment_layout = QFormLayout()
        
        self.payment_combo = QComboBox()
        self.payment_combo.addItems(['Наличные', 'Банковская карта', 'Кредит'])
        payment_layout.addRow('Выберите способ:', self.payment_combo)
        
        payment_group.setLayout(payment_layout)
        layout.addWidget(payment_group)
        
        # Примечания
        notes_group = QGroupBox('Примечания (необязательно)')
        notes_layout = QVBoxLayout()
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(80)
        self.notes_edit.setPlaceholderText('Дополнительная информация...')
        notes_layout.addWidget(self.notes_edit)
        
        notes_group.setLayout(notes_layout)
        layout.addWidget(notes_group)
        
        # Кнопки
        buttons_layout = QHBoxLayout()
        
        confirm_btn = QPushButton('✅ Подтвердить покупку')
        confirm_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        confirm_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton('❌ Отмена')
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addWidget(confirm_btn)
        buttons_layout.addWidget(cancel_btn)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
    
    def get_payment_type(self):
        """Получить выбранный способ оплаты"""
        payment_map = {
            'Наличные': 'cash',
            'Банковская карта': 'card',
            'Кредит': 'loan'
        }
        return payment_map.get(self.payment_combo.currentText(), 'cash')
    
    def get_notes(self):
        """Получить примечания"""
        return self.notes_edit.toPlainText().strip()
