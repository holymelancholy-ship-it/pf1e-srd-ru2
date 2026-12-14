import json
import os
import re
import urllib.request

URL = "https://pathfinder.family/api/animalCompanions"
OUTPUT_DIR = "."  # Сохраняем прямо в текущую папку (animal_companion)

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()

def main():
    print(f"Загружаю данные с {URL}...")
    req = urllib.request.Request(
        URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        items = json.loads(response.read().decode("utf-8"))

    print(f"Получено записей: {len(items)}")

    created_folders = set()
    saved_count = 0

    for idx, item in enumerate(items):
        raw_type = item.get("type")
        file_alias = sanitize_filename(item.get("alias") or f"item_{idx}")

        if raw_type:
            folder_name = sanitize_filename(raw_type)
            target_dir = os.path.join(OUTPUT_DIR, folder_name)
            created_folders.add(folder_name)
        else:
            target_dir = OUTPUT_DIR

        os.makedirs(target_dir, exist_ok=True)

        file_path = os.path.join(target_dir, f"{file_alias}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=2)

        saved_count += 1

    print(f"Готово! Сохранено файлов: {saved_count}")
    print(f"Созданные папки по полю type: {', '.join(sorted(created_folders))}")

if __name__ == "__main__":
    main()
