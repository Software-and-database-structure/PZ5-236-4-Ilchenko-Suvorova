import requests
import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


BASE = "https://world.openfoodfacts.org"

HEADERS = {
    "User-Agent": "Darcons-Trade-CalorieFetcher/1.0 (+https://darcons-trade.example)"
}

def get_product_by_barcode(barcode: str, fields=None, lang="ru", country="ru") -> dict:
    """
    Получение конкретного продукта по штрихкоду (API v2).
    """
    if fields is None:
        fields = "code,product_name,nutriments,brands,quantity,serving_size,language,lang,lc"
    url = f"{BASE}/api/v2/product/{barcode}"
    params = {"fields": fields, "lc": lang, "cc": country}
    r = requests.get(url, headers=HEADERS, params=params, timeout=20)
    r.raise_for_status()
    return r.json()

def search_products(query: str, page_size=5, fields=None, lang="ru", country="ru") -> dict:
    """
    Поиск продуктов по тексту (Search API v2).
    Пример фильтра: можно добавлять tags и условия по нутриентам.
    """
    if fields is None:
        fields = "code,product_name,brands,nutriments,quantity,serving_size,ecoscore_grade"
    url = f"{BASE}/api/v2/search"
    params = {
        "search_terms": query,
        "fields": fields,
        "page_size": page_size,
        "lc": lang,
        "cc": country,
    }
    r = requests.get(url, headers=HEADERS, params=params, timeout=20)
    r.raise_for_status()
    return r.json()

def extract_kcal(nutriments: dict) -> dict:
    """
    Извлекает калорийность и БЖУ.
    Возвращает значения на 100 г и на порцию (если доступно).
    """
    get = nutriments.get
    data = {
        "kcal_100g": get("energy-kcal_100g") or get("energy-kcal_value"),
        "protein_100g": get("proteins_100g"),
        "fat_100g": get("fat_100g"),
        "carbs_100g": get("carbohydrates_100g"),
        "kcal_serving": get("energy-kcal_serving"),
        "protein_serving": get("proteins_serving"),
        "fat_serving": get("fat_serving"),
        "carbs_serving": get("carbohydrates_serving"),
    }
    return {k: v for k, v in data.items() if v is not None}

class MainWindow(QWidget):
    
    def __init__(self):
        super().__init__()
        self.initializeUI()
        
        
    def initializeUI(self):
        """Настройка приложения."""
        self.setWindowTitle("Картинка")        
        self.setUpMainWindow()
        self.adjustSize()
        self.show()
       
    def setUpMainWindow(self):
        main_layout = QVBoxLayout()
        
        hello_label = QLabel('Здрасьте')
        hello_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(hello_label)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите запрос...")
        main_layout.addWidget(self.search_input)
        
        search_button = QPushButton('Поиск')
        search_button.clicked.connect(self.search_func)
        main_layout.addWidget(search_button)
        
        self.scroll_area = QScrollArea()
        self.result_label = QLabel('')
        self.result_label.setWordWrap(True)
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.result_label.setStyleSheet("color: white; font-size: 12px; border: 1px solid gray; padding: 5px;")
        
        self.scroll_area.setWidget(self.result_label)
        self.scroll_area.setWidgetResizable(True)
        main_layout.addWidget(self.scroll_area)
        
        self.setLayout(main_layout)
        
    def search_func(self):
        # 5449000000996
        search_text = self.search_input.text()
        self.last_search = search_text
                
        try:
            if search_text and search_text.isdigit():
                prod = get_product_by_barcode(search_text)
                
                if prod.get("product"):
                    p = prod["product"]
                    result_text = f"""Найден: {p.get('product_name', 'Н/Д')}
                    Бренд: {p.get('brands', 'Н/Д')}
                    Упаковка: {p.get('quantity', 'Н/Д')}
                    Порция: {p.get('serving_size', 'Н/Д')}
                    Калории: {extract_kcal(p.get('nutriments', {}))}"""
                    
                    self.result_label.setText(result_text)
                else:
                    self.result_label.setText("Товар не найден по штрих-коду")
                    
            else:

                res = search_products(search_text, page_size=3)
                result_text = ""
                if res.get("products"):       
                    for i, p in enumerate(res.get("products", []), 1):
                        result_text += f"""Результат {i}:
                        Штрихкод: {p.get('code', 'Н/Д')}
                        Название: {p.get('product_name', 'Н/Д')}
                        Бренд: {p.get('brands', 'Н/Д')}
                        Калории: {extract_kcal(p.get('nutriments', {}))}
                        ------------------------
                        """
                else:
                    result_text = "По вашему запросу ничего не найдено"
                
                self.result_label.setText(result_text)
            
            self.result_label.setText(result_text)

                                
        except Exception as e:
            self.result_label.setText('Продукт не найден')
            
        
        self.result_label.show()
         
    
if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())