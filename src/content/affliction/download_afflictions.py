import json
import os
import re
import urllib.request

URL = "https://pathfinder.family/api/afflictions"
OUTPUT_DIR = "afflictions_data"  # Корневая папка для сохранения

def sanitize_filename(name: str) -> str:
    # Очищаем имя файла/папки от недопустимых для ОС символов
    return re.sub(r'[\\/*?:"<>|]', "_", name).strip()

def main():
    print(f"Загружаю данные с {URL}...")
    req = urllib.request.Request(
        URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    
    with urllib.request.urlopen(req, timeout=30) as response:
        raw_data = response.read().decode("utf-8")
        items = json.loads(raw_data)

    print(f"Получено записей: {len(items)}")

    saved_count = 0
    for idx, item in enumerate(items):
        # Берем папку из mainType.alias (если отсутствует — кладем в "unknown")
        main_type = item.get("mainType") or {}
        folder_name = sanitize_filename(main_type.get("alias") or "unknown")

        # Берем имя файла из alias (если отсутствует — используем порядковый номер)
        file_alias = sanitize_filename(item.get("alias") or f"item_{idx}")

        # Создаем целевую папку
        target_dir = os.path.join(OUTPUT_DIR, folder_name)
        os.makedirs(target_dir, exist_ok=True)

        # Сохраняем отформатированный JSON с кириллицей (ensure_ascii=False)
        file_path = os.path.join(target_dir, f"{file_alias}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=2)

        saved_count += 1

    print(f"Готово! Сохранено файлов: {saved_count} в папку '{OUTPUT_DIR}/'.")

if __name__ == "__main__":
    main()
