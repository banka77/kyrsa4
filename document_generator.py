"""
Модуль для генерации документов (договор купли-продажи, акт приема-передачи)
"""
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from datetime import datetime
import os


class DocumentGenerator:
    """Генератор документов для автосалона"""
    
    def __init__(self):
        self.output_dir = 'documents'
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def generate_sale_contract(self, sale_data):
        """
        Генерация договора купли-продажи
        
        Args:
            sale_data: словарь с данными о продаже
            {
                'sale_id': int,
                'customer_name': str,
                'customer_phone': str,
                'manufacturer_name': str,
                'model_name': str,
                'year': int,
                'color': str,
                'vin': str,
                'final_price': float,
                'sale_date': datetime
            }
        
        Returns:
            str: путь к созданному файлу
        """
        doc = Document()
        
        # Настройка стилей
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Times New Roman'
        font.size = Pt(12)
        
        # Заголовок
        title = doc.add_paragraph()
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        run = title.add_run('ДОГОВОР КУПЛИ-ПРОДАЖИ АВТОМОБИЛЯ')
        run.bold = True
        run.font.size = Pt(14)
        
        # Номер и дата
        doc.add_paragraph(f"№ {sale_data['sale_id']} от {sale_data['sale_date'].strftime('%d.%m.%Y')}")
        doc.add_paragraph()
        
        # Вводная часть
        intro = doc.add_paragraph()
        intro.add_run(f"г. Москва                    {sale_data['sale_date'].strftime('%d.%m.%Y')}")
        doc.add_paragraph()
        
        # Стороны договора
        doc.add_paragraph('ООО "АвтоСалон Премиум", именуемое в дальнейшем "Продавец", в лице директора Иванова Ивана Ивановича, действующего на основании Устава, с одной стороны,')
        doc.add_paragraph()
        
        doc.add_paragraph(f'и {sale_data["customer_name"]}, именуемый(ая) в дальнейшем "Покупатель", с другой стороны, заключили настоящий Договор о нижеследующем:')
        doc.add_paragraph()
        
        # 1. Предмет договора
        section1 = doc.add_paragraph()
        section1.add_run('1. ПРЕДМЕТ ДОГОВОРА').bold = True
        doc.add_paragraph()
        
        doc.add_paragraph(f'1.1. Продавец обязуется передать в собственность Покупателя, а Покупатель обязуется принять и оплатить транспортное средство (далее - "Автомобиль") со следующими характеристиками:')
        doc.add_paragraph()
        
        # Характеристики автомобиля
        car_info = doc.add_paragraph()
        car_info.add_run(f'Марка, модель: {sale_data["manufacturer_name"]} {sale_data["model_name"]}\n')
        car_info.add_run(f'Год выпуска: {sale_data["year"]}\n')
        car_info.add_run(f'Цвет: {sale_data["color"]}\n')
        car_info.add_run(f'VIN: {sale_data["vin"]}\n')
        doc.add_paragraph()
        
        doc.add_paragraph('1.2. Автомобиль принадлежит Продавцу на праве собственности, что подтверждается соответствующими документами.')
        doc.add_paragraph()
        
        # 2. Цена и порядок оплаты
        section2 = doc.add_paragraph()
        section2.add_run('2. ЦЕНА И ПОРЯДОК ОПЛАТЫ').bold = True
        doc.add_paragraph()
        
        price_text = f"{sale_data['final_price']:,.2f}".replace(',', ' ')
        doc.add_paragraph(f'2.1. Цена Автомобиля по настоящему Договору составляет {price_text} ({"" if sale_data["final_price"] < 1000000 else "миллионов"}) рублей.')
        doc.add_paragraph()
        
        doc.add_paragraph('2.2. Оплата производится Покупателем в момент подписания настоящего Договора.')
        doc.add_paragraph()
        
        # 3. Передача автомобиля
        section3 = doc.add_paragraph()
        section3.add_run('3. ПЕРЕДАЧА АВТОМОБИЛЯ').bold = True
        doc.add_paragraph()
        
        doc.add_paragraph('3.1. Передача Автомобиля от Продавца Покупателю осуществляется по Акту приема-передачи, являющемуся неотъемлемой частью настоящего Договора.')
        doc.add_paragraph()
        
        doc.add_paragraph('3.2. С момента подписания Акта приема-передачи Автомобиль считается переданным Покупателю, и право собственности на Автомобиль переходит к Покупателю.')
        doc.add_paragraph()
        
        # 4. Гарантии
        section4 = doc.add_paragraph()
        section4.add_run('4. ГАРАНТИИ ПРОДАВЦА').bold = True
        doc.add_paragraph()
        
        doc.add_paragraph('4.1. Продавец гарантирует, что Автомобиль не находится под арестом, не является предметом залога и свободен от любых прав третьих лиц.')
        doc.add_paragraph()
        
        # 5. Заключительные положения
        section5 = doc.add_paragraph()
        section5.add_run('5. ЗАКЛЮЧИТЕЛЬНЫЕ ПОЛОЖЕНИЯ').bold = True
        doc.add_paragraph()
        
        doc.add_paragraph('5.1. Настоящий Договор вступает в силу с момента его подписания обеими сторонами.')
        doc.add_paragraph()
        
        doc.add_paragraph('5.2. Договор составлен в двух экземплярах, имеющих одинаковую юридическую силу, по одному для каждой из сторон.')
        doc.add_paragraph()
        doc.add_paragraph()
        
        # Реквизиты и подписи
        signatures = doc.add_paragraph()
        signatures.add_run('ПРОДАВЕЦ:                                    ПОКУПАТЕЛЬ:\n\n')
        signatures.add_run('ООО "АвтоСалон Премиум"                     ')
        signatures.add_run(f'{sale_data["customer_name"]}\n\n')
        signatures.add_run(f'Контактный телефон: {sale_data["customer_phone"]}\n\n')
        signatures.add_run('___________________ Иванов И.И.             ___________________ \n')
        signatures.add_run('         (подпись)                                  (подпись)')
        
        # Сохранение документа
        filename = f'contract_{sale_data["sale_id"]}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.docx'
        filepath = os.path.join(self.output_dir, filename)
        doc.save(filepath)
        
        return filepath
    
    def generate_acceptance_act(self, sale_data):
        """
        Генерация акта приема-передачи
        
        Args:
            sale_data: словарь с данными о продаже (те же поля что и для договора)
        
        Returns:
            str: путь к созданному файлу
        """
        doc = Document()
        
        # Настройка стилей
        style = doc.styles['Normal']
        font = style.font
        font.name = 'Times New Roman'
        font.size = Pt(12)
        
        # Заголовок
        title = doc.add_paragraph()
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        run = title.add_run('АКТ ПРИЕМА-ПЕРЕДАЧИ АВТОМОБИЛЯ')
        run.bold = True
        run.font.size = Pt(14)
        
        # К договору
        doc.add_paragraph(f"к Договору купли-продажи № {sale_data['sale_id']} от {sale_data['sale_date'].strftime('%d.%m.%Y')}")
        doc.add_paragraph()
        
        # Дата и место
        doc.add_paragraph(f"г. Москва                    {sale_data['sale_date'].strftime('%d.%m.%Y')}")
        doc.add_paragraph()
        
        # Вводная часть
        doc.add_paragraph('ООО "АвтоСалон Премиум", именуемое в дальнейшем "Продавец", в лице директора Иванова Ивана Ивановича, с одной стороны,')
        doc.add_paragraph()
        
        doc.add_paragraph(f'и {sale_data["customer_name"]}, именуемый(ая) в дальнейшем "Покупатель", с другой стороны, составили настоящий Акт о нижеследующем:')
        doc.add_paragraph()
        
        # 1. Предмет акта
        doc.add_paragraph('1. Продавец передал, а Покупатель принял транспортное средство:')
        doc.add_paragraph()
        
        # Характеристики автомобиля
        car_info = doc.add_paragraph()
        car_info.add_run(f'Марка, модель: {sale_data["manufacturer_name"]} {sale_data["model_name"]}\n')
        car_info.add_run(f'Год выпуска: {sale_data["year"]}\n')
        car_info.add_run(f'Цвет кузова: {sale_data["color"]}\n')
        car_info.add_run(f'Идентификационный номер (VIN): {sale_data["vin"]}\n')
        doc.add_paragraph()
        
        # 2. Комплектность
        doc.add_paragraph('2. Автомобиль передан в следующей комплектности:')
        doc.add_paragraph()
        
        completeness = doc.add_paragraph()
        completeness.add_run('- Автомобиль в собранном виде\n')
        completeness.add_run('- Паспорт транспортного средства (ПТС)\n')
        completeness.add_run('- Свидетельство о регистрации транспортного средства\n')
        completeness.add_run('- Комплект ключей (2 шт.)\n')
        completeness.add_run('- Руководство по эксплуатации\n')
        completeness.add_run('- Сервисная книжка\n')
        doc.add_paragraph()
        
        # 3. Состояние автомобиля
        doc.add_paragraph('3. Техническое состояние Автомобиля соответствует условиям Договора купли-продажи. Претензий к внешнему виду и комплектности Автомобиля Покупатель не имеет.')
        doc.add_paragraph()
        
        # 4. Заключение
        doc.add_paragraph('4. Настоящий Акт составлен в двух экземплярах, имеющих одинаковую юридическую силу, по одному для каждой из сторон.')
        doc.add_paragraph()
        doc.add_paragraph()
        
        # Подписи
        signatures = doc.add_paragraph()
        signatures.add_run('ПРОДАВЕЦ:                                    ПОКУПАТЕЛЬ:\n\n')
        signatures.add_run('ООО "АвтоСалон Премиум"                     ')
        signatures.add_run(f'{sale_data["customer_name"]}\n\n\n')
        signatures.add_run('___________________ Иванов И.И.             ___________________ \n')
        signatures.add_run('         (подпись)                                  (подпись)')
        
        # Сохранение документа
        filename = f'acceptance_act_{sale_data["sale_id"]}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.docx'
        filepath = os.path.join(self.output_dir, filename)
        doc.save(filepath)
        
        return filepath
    
    def generate_both_documents(self, sale_data):
        """
        Генерация обоих документов (договор + акт)
        
        Returns:
            tuple: (путь к договору, путь к акту)
        """
        contract_path = self.generate_sale_contract(sale_data)
        act_path = self.generate_acceptance_act(sale_data)
        return contract_path, act_path
