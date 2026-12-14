import json
import os
import re
import time
import urllib.request
from playwright.sync_api import sync_playwright

CLASSES_API_URL = "https://pathfinder.family/api/classes"
SHORT_DIR = "short"
FULL_DIR = "."  # Полные JSON сохраняются в текущую папку (например, src/content/class)

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()

def fetch_json_direct(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    print(f"1. Загружаю список классов с {CLASSES_API_URL}...")
    classes = fetch_json_direct(CLASSES_API_URL)
    print(f"Найдено классов: {len(classes)}")

    os.makedirs(SHORT_DIR, exist_ok=True)
    os.makedirs(FULL_DIR, exist_ok=True)

    aliases = []
    for idx, cls in enumerate(classes):
        alias = sanitize_filename(cls.get("alias") or f"class_{idx}")
        aliases.append(alias)

        short_path = os.path.join(SHORT_DIR, f"{alias}.json")
        with open(short_path, "w", encoding="utf-8") as f:
            json.dump(cls, f, ensure_ascii=False, indent=2)

    print(f"Краткие файлы сохранены в '{SHORT_DIR}/'. Начинаю загрузку полных данных...\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for idx, alias in enumerate(aliases, 1):
            page_url = f"https://pathfinder.family/class/{alias}"
            captured_data = None

            def handle_response(response):
                nonlocal captured_data
                # Ищем фоновый JSON-запрос, относящийся к текущему классу
                if "/api/" in response.url and alias.lower() in response.url.lower():
                    try:
                        if "application/json" in response.headers.get("content-type", ""):
                            captured_data = response.json()
                    except Exception:
                        pass

            page.on("response", handle_response)
            try:
                page.goto(page_url, wait_until="networkidle", timeout=30000)
                # Небольшая пауза на случай отложенного рендера
                if captured_data is None:
                    page.wait_for_timeout(1500)
            except Exception as e:
                print(f"[{idx}/{len(aliases)}] Ошибка загрузки {page_url}: {e}")
            finally:
                page.remove_listener("response", handle_response)

            if captured_data is not None:
                full_path = os.path.join(FULL_DIR, f"{alias}.json")
                with open(full_path, "w", encoding="utf-8") as f:
                    json.dump(captured_data, f, ensure_ascii=False, indent=2)
                print(f"[{idx}/{len(aliases)}] Сохранен: {alias}.json")
            else:
                print(f"[{idx}/{len(aliases)}] Не удалось перехватить JSON для {alias}")

            time.sleep(0.5)  # Вежливая пауза между страницами

        browser.close()

    print("\nГотово!")

if __name__ == "__main__":
    main()
