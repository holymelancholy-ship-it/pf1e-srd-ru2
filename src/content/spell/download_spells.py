import json
import os
import re
import time
import urllib.parse
import urllib.request

BASE_URL = "https://pathfinder.family"
SPELLS_API_URL = BASE_URL + "/api/spells"
SPELL_INFO_API_URL = BASE_URL + "/api/spellInfo?alias="
SHORT_DIR = "short"
FULL_DIR = "."  # Сохраняем полные JSON-файлы в текущую папку (например, src/content/spell)

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()

def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    print(f"1. Загружаю список заклинаний с {SPELLS_API_URL}...")
    spells = fetch_json(SPELLS_API_URL)
    print(f"Найдено заклинаний: {len(spells)}")

    os.makedirs(SHORT_DIR, exist_ok=True)
    os.makedirs(FULL_DIR, exist_ok=True)

    aliases = []
    for idx, spell in enumerate(spells):
        raw_alias = spell.get("alias") or f"spell_{idx}"
        safe_alias = sanitize_filename(raw_alias)
        aliases.append((raw_alias, safe_alias))

        short_path = os.path.join(SHORT_DIR, f"{safe_alias}.json")
        with open(short_path, "w", encoding="utf-8") as f:
            json.dump(spell, f, ensure_ascii=False, indent=2)

    print(f"Краткие файлы сохранены в '{SHORT_DIR}/'. Начинаю загрузку полных данных...\n")

    saved_count = 0
    for idx, (raw_alias, safe_alias) in enumerate(aliases, 1):
        full_path = os.path.join(FULL_DIR, f"{safe_alias}.json")

        # Пропускаем уже скачанные файлы для быстрой докачки при обрыве
        if os.path.exists(full_path):
            continue

        info_url = SPELL_INFO_API_URL + urllib.parse.quote(str(raw_alias))
        try:
            spell_info = fetch_json(info_url)
            with open(full_path, "w", encoding="utf-8") as f:
                json.dump(spell_info, f, ensure_ascii=False, indent=2)
            saved_count += 1
            print(f"[{idx}/{len(aliases)}] Сохранено: {safe_alias}.json")
        except Exception as e:
            print(f"[{idx}/{len(aliases)}] Ошибка при загрузке {info_url}: {e}")

        time.sleep(0.15)  # Небольшая пауза, чтобы не перегружать сервер

    print(f"\nГотово! Новых полных файлов сохранено: {saved_count}")

if __name__ == "__main__":
    main()
