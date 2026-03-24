"""
Окно администратора - полное управление системой
"""
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont


class AdminWindow(QMainWindow):
    """Главное окно администратора"""
    
    def __init__(self, db, user_data):
        super().__init__()
        self.db = db
        self.user_data = user_data
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f'Автосалон - Администратор: {self.user_data["full_name"]}')
        self.setGeometry(50, 50, 1600, 900)
        
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        
        # Шапка
        header = QFrame()
        header.setStyleSheet("background: white; border-radius: 10px; padding: 15px;")
        h_layout = QHBoxLayout(header)
        
        title = QLabel('⚙️ Панель администратора')
        title.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        h_layout.addWidget(title)
        h_layout.addStretch()
        
        logout_btn = QPushButton('🚪 Выход')
        logout_btn.setStyleSheet("background: #e74c3c; color: white; padding: 10px 20px; border-radius: 5px;")
        logout_btn.clicked.connect(self.close)
        h_layout.addWidget(logout_btn)
        
        layout.addWidget(header)
        
        # Вкладки
        tabs = QTabWidget()
        tabs.addTab(CarsTab(self.db), '🚗 Автомобили')
        tabs.addTab(ModelsTab(self.db), '📦 Модели')
        tabs.addTab(ManufacturersTab(self.db), '🏭 Производители')
        tabs.addTab(SuppliersTab(self.db), '🚚 Поставщики')
        tabs.addTab(SalesTab(self.db), '💰 Продажи')
        tabs.addTab(StatsTab(self.db), '📊 Статистика')
        
        layout.addWidget(tabs)
        
        self.setStyleSheet("""
            QMainWindow { background: #f5f6fa; }
            QPushButton { background: #3498db; color: white; border: none; border-radius: 5px; 
                         padding: 10px 20px; font-weight: bold; }
            QPushButton:hover { background: #2980b9; }
            QTableWidget { background: white; border: 1px solid #bdc3c7; border-radius: 5px; }
            QTableWidget::item:selected { background: #3498db; color: white; }
            QHeaderView::section { background: #34495e; color: white; padding: 10px; border: none; font-weight: bold; }
            QTabWidget::pane { border: 1px solid #bdc3c7; background: white; }
            QTabBar::tab { background: #ecf0f1; padding: 12px 25px; margin-right: 2px; border-top-left-radius: 5px; 
                          border-top-right-radius: 5px; font-weight: bold; }
            QTabBar::tab:selected { background: white; border-bottom: 3px solid #3498db; }
        """)


class CarsTab(QWidget):
    """Вкладка управления автомобилями"""
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        add_btn = QPushButton('➕ Добавить')
        add_btn.clicked.connect(self.add_car)
        edit_btn = QPushButton('✏️ Изменить')
        edit_btn.clicked.connect(self.edit_car)
        del_btn = QPushButton('🗑️ Удалить')
        del_btn.setStyleSheet("background: #e74c3c;")
        del_btn.clicked.connect(self.delete_car)
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(del_btn)
        btn_layout.addStretch()
        
        refresh_btn = QPushButton('🔄 Обновить')
        refresh_btn.clicked.connect(self.load_data)
        btn_layout.addWidget(refresh_btn)
        layout.addLayout(btn_layout)
        
        # Таблица
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels(['ID', 'Производитель', 'Модель', 'VIN', 'Год', 'Цвет', 'Цена', 'Статус', 'Пробег', 'Поставщик'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.load_data()
    
    def load_data(self):
        cars = self.db.get_all_cars()
        self.table.setRowCount(len(cars))
        for i, car in enumerate(cars):
            self.table.setItem(i, 0, QTableWidgetItem(str(car['id'])))
            self.table.setItem(i, 1, QTableWidgetItem(car['manufacturer_name']))
            self.table.setItem(i, 2, QTableWidgetItem(car['model_name']))
            self.table.setItem(i, 3, QTableWidgetItem(car['vin']))
            self.table.setItem(i, 4, QTableWidgetItem(str(car['year'])))
            self.table.setItem(i, 5, QTableWidgetItem(car['color']))
            self.table.setItem(i, 6, QTableWidgetItem(f"{car['price']:,.0f}"))
            self.table.setItem(i, 7, QTableWidgetItem(car['status']))
            self.table.setItem(i, 8, QTableWidgetItem(str(car.get('mileage', 0))))
            self.table.setItem(i, 9, QTableWidgetItem(car.get('supplier_name', '-')))
    
    def add_car(self):
        dlg = CarDialog(self.db, self)
        if dlg.exec():
            data = dlg.get_data()
            if self.db.add_car(**data):
                QMessageBox.information(self, 'Успех', 'Автомобиль добавлен!')
                self.load_data()
    
    def edit_car(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите автомобиль!')
            return
        car_id = int(self.table.item(row, 0).text())
        car = self.db.get_car_by_id(car_id)
        dlg = CarDialog(self.db, self, car)
        if dlg.exec():
            data = dlg.get_data()
            if self.db.update_car(car_id, **data):
                QMessageBox.information(self, 'Успех', 'Автомобиль обновлен!')
                self.load_data()
    
    def delete_car(self):
        row = self.table.currentRow()
        if row < 0:
            return
        car_id = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(self, 'Удаление', 'Удалить автомобиль?')
        if reply == QMessageBox.StandardButton.Yes:
            if self.db.delete_car(car_id):
                QMessageBox.information(self, 'Успех', 'Удалено!')
                self.load_data()


class ModelsTab(QWidget):
    """Вкладка моделей"""
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)
        
        btn_layout = QHBoxLayout()
        add_btn = QPushButton('➕ Добавить')
        add_btn.clicked.connect(self.add_model)
        edit_btn = QPushButton('✏️ Изменить')
        edit_btn.clicked.connect(self.edit_model)
        del_btn = QPushButton('🗑️ Удалить')
        del_btn.setStyleSheet("background: #e74c3c;")
        del_btn.clicked.connect(self.delete_model)
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(del_btn)
        btn_layout.addStretch()
        
        refresh_btn = QPushButton('🔄 Обновить')
        refresh_btn.clicked.connect(self.load_data)
        btn_layout.addWidget(refresh_btn)
        layout.addLayout(btn_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(['ID', 'Название', 'Производитель', 'Тип кузова', 'Двигатель', 'Год'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.load_data()
    
    def load_data(self):
        models = self.db.get_all_models()
        self.table.setRowCount(len(models))
        for i, m in enumerate(models):
            self.table.setItem(i, 0, QTableWidgetItem(str(m['id'])))
            self.table.setItem(i, 1, QTableWidgetItem(m['name']))
            self.table.setItem(i, 2, QTableWidgetItem(m['manufacturer_name']))
            self.table.setItem(i, 3, QTableWidgetItem(m.get('body_type', '-')))
            self.table.setItem(i, 4, QTableWidgetItem(m.get('engine_type', '-')))
            self.table.setItem(i, 5, QTableWidgetItem(str(m.get('year', '-'))))
    
    def add_model(self):
        dlg = ModelDialog(self.db, self)
        if dlg.exec():
            data = dlg.get_data()
            if self.db.add_model(**data):
                QMessageBox.information(self, 'Успех', 'Модель добавлена!')
                self.load_data()
    
    def edit_model(self):
        row = self.table.currentRow()
        if row < 0:
            return
        model_id = int(self.table.item(row, 0).text())
        models = self.db.get_all_models()
        model = next((m for m in models if m['id'] == model_id), None)
        if model:
            dlg = ModelDialog(self.db, self, model)
            if dlg.exec():
                data = dlg.get_data()
                if self.db.update_model(model_id, **data):
                    QMessageBox.information(self, 'Успех', 'Обновлено!')
                    self.load_data()
    
    def delete_model(self):
        row = self.table.currentRow()
        if row < 0:
            return
        model_id = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(self, 'Удаление', 'Удалить модель?')
        if reply == QMessageBox.StandardButton.Yes:
            if self.db.delete_model(model_id):
                QMessageBox.information(self, 'Успех', 'Удалено!')
                self.load_data()


class ManufacturersTab(QWidget):
    """Вкладка производителей"""
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)
        
        btn_layout = QHBoxLayout()
        add_btn = QPushButton('➕ Добавить')
        add_btn.clicked.connect(self.add_manufacturer)
        edit_btn = QPushButton('✏️ Изменить')
        edit_btn.clicked.connect(self.edit_manufacturer)
        del_btn = QPushButton('🗑️ Удалить')
        del_btn.setStyleSheet("background: #e74c3c;")
        del_btn.clicked.connect(self.delete_manufacturer)
        
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(del_btn)
        btn_layout.addStretch()
        
        refresh_btn = QPushButton('🔄 Обновить')
        refresh_btn.clicked.connect(self.load_data)
        btn_layout.addWidget(refresh_btn)
        layout.addLayout(btn_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(['ID', 'Название', 'Страна', 'Веб-сайт'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.load_data()
    
    def load_data(self):
        manufacturers = self.db.get_all_manufacturers()
        self.table.setRowCount(len(manufacturers))
        for i, m in enumerate(manufacturers):
            self.table.setItem(i, 0, QTableWidgetItem(str(m['id'])))
            self.table.setItem(i, 1, QTableWidgetItem(m['name']))
            self.table.setItem(i, 2, QTableWidgetItem(m.get('country', '-')))
            self.table.setItem(i, 3, QTableWidgetItem(m.get('website', '-')))
    
    def add_manufacturer(self):
        dlg = ManufacturerDialog(self.db, self)
        if dlg.exec():
            data = dlg.get_data()
            if self.db.add_manufacturer(**data):
                QMessageBox.information(self, 'Успех', 'Производитель добавлен!')
                self.load_data()
    
    def edit_manufacturer(self):
        row = self.table.currentRow()
        if row < 0:
            return
        man_id = int(self.table.item(row, 0).text())
        manufacturers = self.db.get_all_manufacturers()
        manufacturer = next((m for m in manufacturers if m['id'] == man_id), None)
        if manufacturer:
            dlg = ManufacturerDialog(self.db, self, manufacturer)
            if dlg.exec():
                data = dlg.get_data()
                if self.db.update_manufacturer(man_id, **data):
                    QMessageBox.information(self, 'Успех', 'Обновлено!')
                    self.load_data()
    
    def delete_manufacturer(self):
        row = self.table.currentRow()
        if row < 0:
            return
        man_id = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(self, 'Удаление', 'Удалить производителя?')
        if reply == QMessageBox.StandardButton.Yes:
            if self.db.delete_manufacturer(man_id):
                QMessageBox.information(self, 'Успех', 'Удалено!')
                self.load_data()


class SuppliersTab(QWidget):
    """Вкладка поставщиков"""
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)
        
        btn_layout = QHBoxLayout()
        add_btn = QPushButton('➕ Добавить')
        add_btn.clicked.connect(self.add_supplier)
        
        btn_layout.addWidget(add_btn)
        btn_layout.addStretch()
        
        refresh_btn = QPushButton('🔄 Обновить')
        refresh_btn.clicked.connect(self.load_data)
        btn_layout.addWidget(refresh_btn)
        layout.addLayout(btn_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(['ID', 'Название', 'Контакт', 'Телефон', 'Email', 'Адрес'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.load_data()
    
    def load_data(self):
        suppliers = self.db.get_all_suppliers()
        self.table.setRowCount(len(suppliers))
        for i, s in enumerate(suppliers):
            self.table.setItem(i, 0, QTableWidgetItem(str(s['id'])))
            self.table.setItem(i, 1, QTableWidgetItem(s['name']))
            self.table.setItem(i, 2, QTableWidgetItem(s.get('contact_person', '-')))
            self.table.setItem(i, 3, QTableWidgetItem(s.get('phone', '-')))
            self.table.setItem(i, 4, QTableWidgetItem(s.get('email', '-')))
            self.table.setItem(i, 5, QTableWidgetItem(s.get('address', '-')))
    
    def add_supplier(self):
        dlg = SupplierDialog(self.db, self)
        if dlg.exec():
            data = dlg.get_data()
            if self.db.add_supplier(**data):
                QMessageBox.information(self, 'Успех', 'Поставщик добавлен!')
                self.load_data()


class SalesTab(QWidget):
    """Вкладка продаж"""
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        refresh_btn = QPushButton('🔄 Обновить')
        refresh_btn.clicked.connect(self.load_data)
        btn_layout.addWidget(refresh_btn)
        layout.addLayout(btn_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(['ID', 'Дата', 'Клиент', 'Телефон', 'Производитель', 'Модель', 'Цена', 'Оплата'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.load_data()
    
    def load_data(self):
        sales = self.db.get_all_sales()
        self.table.setRowCount(len(sales))
        for i, s in enumerate(sales):
            self.table.setItem(i, 0, QTableWidgetItem(str(s['id'])))
            self.table.setItem(i, 1, QTableWidgetItem(str(s['sale_date'])[:16]))
            self.table.setItem(i, 2, QTableWidgetItem(s['customer_name']))
            self.table.setItem(i, 3, QTableWidgetItem(s.get('customer_phone', '-')))
            self.table.setItem(i, 4, QTableWidgetItem(s['manufacturer_name']))
            self.table.setItem(i, 5, QTableWidgetItem(s['model_name']))
            self.table.setItem(i, 6, QTableWidgetItem(f"{s['final_price']:,.0f} ₽"))
            self.table.setItem(i, 7, QTableWidgetItem(s.get('payment_type', '-')))


class StatsTab(QWidget):
    """Вкладка статистики"""
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        layout = QVBoxLayout(self)
        
        stats = self.db.get_statistics()
        
        grid = QGridLayout()
        
        def add_stat(row, col, title, value, color):
            frame = QFrame()
            frame.setStyleSheet(f"background: {color}; border-radius: 10px; padding: 20px;")
            f_layout = QVBoxLayout(frame)
            
            lbl_title = QLabel(title)
            lbl_title.setStyleSheet("color: white; font-size: 14px;")
            lbl_value = QLabel(str(value))
            lbl_value.setStyleSheet("color: white; font-size: 32px; font-weight: bold;")
            
            f_layout.addWidget(lbl_title)
            f_layout.addWidget(lbl_value)
            grid.addWidget(frame, row, col)
        
        add_stat(0, 0, '📊 Всего автомобилей', stats.get('total_cars', 0), '#3498db')
        add_stat(0, 1, '✅ В наличии', stats.get('available_cars', 0), '#27ae60')
        add_stat(0, 2, '❌ Продано', stats.get('sold_cars', 0), '#e74c3c')
        add_stat(1, 0, '💰 Сумма продаж', f"{stats.get('total_sales_amount', 0):,.0f} ₽", '#9b59b6')
        add_stat(1, 1, '🛒 Кол-во продаж', stats.get('total_sales_count', 0), '#f39c12')
        
        layout.addLayout(grid)
        layout.addStretch()


# ==================== ДИАЛОГИ ====================

class CarDialog(QDialog):
    def __init__(self, db, parent, car=None):
        super().__init__(parent)
        self.db = db
        self.car = car
        self.setWindowTitle('Добавить автомобиль' if not car else 'Изменить автомобиль')
        self.setFixedSize(500, 600)
        
        layout = QFormLayout(self)
        
        # Модель
        self.model_combo = QComboBox()
        models = db.get_all_models()
        for m in models:
            self.model_combo.addItem(f"{m['manufacturer_name']} {m['name']}", m['id'])
        if car:
            idx = self.model_combo.findData(car['model_id'])
            if idx >= 0:
                self.model_combo.setCurrentIndex(idx)
        layout.addRow('Модель:', self.model_combo)
        
        # VIN
        self.vin = QLineEdit(car['vin'] if car else '')
        layout.addRow('VIN:', self.vin)
        
        # Год
        self.year = QSpinBox()
        self.year.setRange(2000, 2030)
        self.year.setValue(car['year'] if car else 2024)
        layout.addRow('Год:', self.year)
        
        # Цвет
        self.color = QLineEdit(car['color'] if car else '')
        layout.addRow('Цвет:', self.color)
        
        # Цена
        self.price = QDoubleSpinBox()
        self.price.setRange(0, 99999999)
        self.price.setValue(float(car['price']) if car else 0)
        self.price.setSuffix(' ₽')
        layout.addRow('Цена:', self.price)
        
        # Статус
        self.status = QComboBox()
        self.status.addItems(['available', 'sold', 'reserved'])
        if car:
            self.status.setCurrentText(car['status'])
        layout.addRow('Статус:', self.status)
        
        # Пробег
        self.mileage = QSpinBox()
        self.mileage.setRange(0, 999999)
        self.mileage.setValue(car.get('mileage', 0) if car else 0)
        self.mileage.setSuffix(' км')
        layout.addRow('Пробег:', self.mileage)
        
        # Поставщик
        self.supplier_combo = QComboBox()
        self.supplier_combo.addItem('Не указан', None)
        suppliers = db.get_all_suppliers()
        for s in suppliers:
            self.supplier_combo.addItem(s['name'], s['id'])
        if car and car.get('supplier_id'):
            idx = self.supplier_combo.findData(car['supplier_id'])
            if idx >= 0:
                self.supplier_combo.setCurrentIndex(idx)
        layout.addRow('Поставщик:', self.supplier_combo)
        
        # Дата поставки
        self.supply_date = QDateEdit()
        self.supply_date.setCalendarPopup(True)
        self.supply_date.setDate(QDate.currentDate())
        layout.addRow('Дата поставки:', self.supply_date)
        
        # Кнопки
        btn_layout = QHBoxLayout()
        save_btn = QPushButton('Сохранить')
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton('Отмена')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
    
    def get_data(self):
        return {
            'model_id': self.model_combo.currentData(),
            'vin': self.vin.text(),
            'year': self.year.value(),
            'color': self.color.text(),
            'price': self.price.value(),
            'status': self.status.currentText(),
            'mileage': self.mileage.value(),
            'supplier_id': self.supplier_combo.currentData(),
            'supply_date': self.supply_date.date().toString('yyyy-MM-dd')
        }


class ModelDialog(QDialog):
    def __init__(self, db, parent, model=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle('Добавить модель' if not model else 'Изменить модель')
        self.setFixedSize(400, 300)
        
        layout = QFormLayout(self)
        
        self.name = QLineEdit(model['name'] if model else '')
        layout.addRow('Название:', self.name)
        
        self.manufacturer = QComboBox()
        manufacturers = db.get_all_manufacturers()
        for m in manufacturers:
            self.manufacturer.addItem(m['name'], m['id'])
        if model:
            idx = self.manufacturer.findData(model['manufacturer_id'])
            if idx >= 0:
                self.manufacturer.setCurrentIndex(idx)
        layout.addRow('Производитель:', self.manufacturer)
        
        self.body_type = QLineEdit(model.get('body_type', '') if model else '')
        layout.addRow('Тип кузова:', self.body_type)
        
        self.engine_type = QLineEdit(model.get('engine_type', '') if model else '')
        layout.addRow('Тип двигателя:', self.engine_type)
        
        self.year = QSpinBox()
        self.year.setRange(2000, 2030)
        self.year.setValue(model.get('year', 2024) if model else 2024)
        layout.addRow('Год:', self.year)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton('Сохранить')
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton('Отмена')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
    
    def get_data(self):
        return {
            'name': self.name.text(),
            'manufacturer_id': self.manufacturer.currentData(),
            'body_type': self.body_type.text(),
            'engine_type': self.engine_type.text(),
            'year': self.year.value()
        }


class ManufacturerDialog(QDialog):
    def __init__(self, db, parent, manufacturer=None):
        super().__init__(parent)
        self.setWindowTitle('Добавить производителя' if not manufacturer else 'Изменить производителя')
        self.setFixedSize(400, 200)
        
        layout = QFormLayout(self)
        
        self.name = QLineEdit(manufacturer['name'] if manufacturer else '')
        layout.addRow('Название:', self.name)
        
        self.country = QLineEdit(manufacturer.get('country', '') if manufacturer else '')
        layout.addRow('Страна:', self.country)
        
        self.website = QLineEdit(manufacturer.get('website', '') if manufacturer else '')
        layout.addRow('Веб-сайт:', self.website)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton('Сохранить')
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton('Отмена')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
    
    def get_data(self):
        return {
            'name': self.name.text(),
            'country': self.country.text(),
            'website': self.website.text()
        }


class SupplierDialog(QDialog):
    def __init__(self, db, parent):
        super().__init__(parent)
        self.setWindowTitle('Добавить поставщика')
        self.setFixedSize(400, 300)
        
        layout = QFormLayout(self)
        
        self.name = QLineEdit()
        layout.addRow('Название:', self.name)
        
        self.contact_person = QLineEdit()
        layout.addRow('Контактное лицо:', self.contact_person)
        
        self.phone = QLineEdit()
        layout.addRow('Телефон:', self.phone)
        
        self.email = QLineEdit()
        layout.addRow('Email:', self.email)
        
        self.address = QLineEdit()
        layout.addRow('Адрес:', self.address)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton('Сохранить')
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton('Отмена')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
    
    def get_data(self):
        return {
            'name': self.name.text(),
            'contact_person': self.contact_person.text(),
            'phone': self.phone.text(),
            'email': self.email.text(),
            'address': self.address.text()
        }
