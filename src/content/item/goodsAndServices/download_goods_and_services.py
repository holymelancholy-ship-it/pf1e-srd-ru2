import json
import os
import re
import urllib.request

BASE_URL = "https://pathfinder.family"
API_URL = BASE_URL + "/api/goodsAndServices"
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
    used_filenames = set()

    for idx, item in enumerate(items):
        base_alias = sanitize_filename(item.get("alias") or f"item_{idx}")
        filename = base_alias

        # Защита от перезаписи, если в списке встречаются записи с одинаковым alias (например, dog или tradeGood_saffron)
        if filename in used_filenames:
            suffix = sanitize_filename(item.get("engName") or item.get("name") or str(idx))
            filename = f"{base_alias}_{suffix}"
            if filename in used_filenames:
                filename = f"{base_alias}_{idx}"

        used_filenames.add(filename)
        file_path = os.path.join(OUTPUT_DIR, f"{filename}.json")

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=2)

        saved_count += 1

    print(f"Готово! Сохранено файлов: {saved_count}")

if __name__ == "__main__":
    main()
