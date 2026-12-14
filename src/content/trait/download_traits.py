import json
import os
import re
import urllib.request

BASE_URL = "https://pathfinder.family"
API_URL = BASE_URL + "/api/traits"
OUTPUT_DIR = "."  # Сохраняем папки прямо в текущую директорию

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()

def main():
    print(f"Загружаю данные с {API_URL}...")
    req = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        items = json.loads(response.read().decode("utf-8"))

    print(f"Получено записей: {len(items)}")

    saved_count = 0
    created_folders = set()

    for idx, item in enumerate(items):
        item_type = item.get("type")
        if isinstance(item_type, dict) and item_type.get("alias"):
            folder_name = sanitize_filename(item_type["alias"])
        else:
            folder_name = "other"

        target_dir = os.path.join(OUTPUT_DIR, folder_name)
        os.makedirs(target_dir, exist_ok=True)
        created_folders.add(folder_name)

        file_alias = sanitize_filename(item.get("alias") or f"trait_{idx}")
        file_path = os.path.join(target_dir, f"{file_alias}.json")

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=2)

        saved_count += 1

    print(f"Готово! Сохранено файлов: {saved_count}")
    print(f"Созданные папки типов: {', '.join(sorted(created_folders))}")

if __name__ == "__main__":
    main()
