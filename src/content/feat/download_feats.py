import json
import os
import re
import time
import urllib.request
from playwright.sync_api import sync_playwright

BASE_URL = "https://pathfinder.family"
FEATS_API_URL = BASE_URL + "/api/feats"
SHORT_DIR = "short"
FULL_DIR = "."  # Полные JSON сохраняются в текущую папку (например, src/content/feat)

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()

def fetch_json_direct(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    print(f"1. Загружаю список черт с {FEATS_API_URL}...")
    feats = fetch_json_direct(FEATS_API_URL)
    print(f"Найдено черт: {len(feats)}")

    os.makedirs(SHORT_DIR, exist_ok=True)
    os.makedirs(FULL_DIR, exist_ok=True)

    items_to_fetch = []
    for idx, feat in enumerate(feats):
        alias = sanitize_filename(feat.get("alias") or f"feat_{idx}")
        feat_id = str(feat.get("id") or "")
        items_to_fetch.append((alias, feat_id))

        short_path = os.path.join(SHORT_DIR, f"{alias}.json")
        with open(short_path, "w", encoding="utf-8") as f:
            json.dump(feat, f, ensure_ascii=False, indent=2)

    print(f"Краткие файлы сохранены в '{SHORT_DIR}/'. Начинаю загрузку полных данных...\n")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        for idx, (alias, feat_id) in enumerate(items_to_fetch, 1):
            full_path = os.path.join(FULL_DIR, f"{alias}.json")
            
            if os.path.exists(full_path):
                print(f"[{idx}/{len(items_to_fetch)}] Уже существует, пропускаю: {alias}.json")
                continue

            page_url = f"{BASE_URL}/feat/{alias}"
            captured_data = None

            def handle_response(response):
                nonlocal captured_data
                if "/api/" in response.url and "application/json" in response.headers.get("content-type", ""):
                    try:
                        data = response.json()
                        if isinstance(data, dict) and (
                            data.get("alias") == alias or (feat_id and str(data.get("id")) == feat_id)
                        ):
                            captured_data = data
                    except Exception:
                        pass

            page.on("response", handle_response)
            try:
                page.goto(page_url, wait_until="networkidle", timeout=30000)
                if captured_data is None:
                    page.wait_for_timeout(1500)
            except Exception as e:
                print(f"[{idx}/{len(items_to_fetch)}] Ошибка загрузки {page_url}: {e}")
            finally:
                page.remove_listener("response", handle_response)

            if captured_data is not None:
                with open(full_path, "w", encoding="utf-8") as f:
                    json.dump(captured_data, f, ensure_ascii=False, indent=2)
                print(f"[{idx}/{len(items_to_fetch)}] Сохранен: {alias}.json")
            else:
                print(f"[{idx}/{len(items_to_fetch)}] Не удалось перехватить JSON для {alias} ({page_url})")

            time.sleep(0.4)

        browser.close()

    print("\nГотово!")

if __name__ == "__main__":
    main()
