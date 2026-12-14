import json
import os
import re
import urllib.request

BASE_URL = "https://pathfinder.family"
API_URL = BASE_URL + "/api/magicItemAbilities?types=rangeWeapon%3BmeeleWeapon"
OUTPUT_DIR = "."  # Сохраняем файлы прямо в текущую папку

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
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    saved_count = 0
    for idx, item in enumerate(items):
        file_alias = sanitize_filename(item.get("alias") or f"ability_{idx}")
        file_path = os.path.join(OUTPUT_DIR, f"{file_alias}.json")

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=2)

        saved_count += 1

    print(f"Готово! Сохранено файлов: {saved_count}")

if __name__ == "__main__":
    main()
