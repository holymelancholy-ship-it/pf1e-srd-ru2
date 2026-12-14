import json
import os
import re
import time
import urllib.parse
import urllib.request

BASE_URL = "https://pathfinder.family"
RACES_API_URL = BASE_URL + "/api/races"
RACE_INFO_API_URL = BASE_URL + "/api/raceInfo?alias="
SHORT_DIR = "short"
FULL_DIR = "."  # Сохраняем полные файлы в текущую директорию

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()

def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    print(f"1. Загружаю список рас с {RACES_API_URL}...")
    races = fetch_json(RACES_API_URL)
    print(f"Найдено рас: {len(races)}")

    os.makedirs(SHORT_DIR, exist_ok=True)
    os.makedirs(FULL_DIR, exist_ok=True)

    aliases = []
    for idx, race in enumerate(races):
        raw_alias = race.get("alias") or f"race_{idx}"
        safe_alias = sanitize_filename(raw_alias)
        aliases.append((raw_alias, safe_alias))

        short_path = os.path.join(SHORT_DIR, f"{safe_alias}.json")
        with open(short_path, "w", encoding="utf-8") as f:
            json.dump(race, f, ensure_ascii=False, indent=2)

    print(f"Краткие файлы сохранены в '{SHORT_DIR}/'. Начинаю загрузку полных данных...\n")

    for idx, (raw_alias, safe_alias) in enumerate(aliases, 1):
        full_path = os.path.join(FULL_DIR, f"{safe_alias}.json")
        if os.path.exists(full_path):
            print(f"[{idx}/{len(aliases)}] Уже существует, пропускаю: {safe_alias}.json")
            continue

        info_url = RACE_INFO_API_URL + urllib.parse.quote(str(raw_alias))
        try:
            race_info = fetch_json(info_url)
            with open(full_path, "w", encoding="utf-8") as f:
                json.dump(race_info, f, ensure_ascii=False, indent=2)
            print(f"[{idx}/{len(aliases)}] Сохранен: {safe_alias}.json")
        except Exception as e:
            print(f"[{idx}/{len(aliases)}] Ошибка при загрузке {info_url}: {e}")

        time.sleep(0.2)  # Вежливая пауза между запросами

    print("\nГотово!")

if __name__ == "__main__":
    main()
