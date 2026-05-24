# test_toxicity.py
import sys
import os

# Добавляем текущую директорию в пути, чтобы Python видел папку tools
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tools.toxicity import classify_toxicity

def run_tests():
    print("ЗАПУСК ЗАПУСК ЗАПУСК ЗАПУСК ЗАПУСК ЗАПУСК ЗАПУСК ЗАПУСК ЗАПУСК ЗАПУСК")
    
    # Тест 1: Токсичный текст
    toxic_text = "Ты полный идиот и ничтожество!"
    res_toxic = classify_toxicity(toxic_text, threshold=0.5)
    print(f"\nТекст: {toxic_text}")
    print(f"Результат: {res_toxic}")
    
    # Тест 2: Чистый текст
    clean_text = "Привет! Спасибо за отличную работу, всё супер."
    res_clean = classify_toxicity(clean_text, threshold=0.5)
    print(f"\nТекст: {clean_text}")
    print(f"Результат: {res_clean}")

    # Тест 3: Пустой текст (проверка edge-case)
    res_empty = classify_toxicity("", threshold=0.5)
    print(f"\nПустой текст:")
    print(f"Результат: {res_empty}")

if __name__ == "__main__":
    run_tests()