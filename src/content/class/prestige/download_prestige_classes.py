import json
import os
import re
import time
from playwright.sync_api import sync_playwright

PRESTIGE_LIST_URL = "https://pathfinder.family/class/prestige"
SHORT_DIR = "short"
FULL_DIR = "."  # Полные JSON сохраняются в текущую папку

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()

def main():
    os.makedirs(SHORT_DIR, exist_ok=True)
    os.makedirs(FULL_DIR, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"1. Открываю {PRESTIGE_LIST_URL} и перехватываю список престиж-классов...")
        prestige_list = None
        detected_item_prefix = None

        def handle_list_response(response):
            nonlocal prestige_list
            if "/api/" in response.url and "application/json" in response.headers.get("content-type", ""):
                try:
                    data = response.json()
                    # Ищем JSON-массив объектов, в которых есть поле alias
                    if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict) and "alias" in data[0]:
                        prestige_list = data
                except Exception:
                    pass

        page.on("response", handle_list_response)
        page.goto(PRESTIGE_LIST_URL, wait_until="networkidle", timeout=30000)
        if prestige_list is None:
            page.wait_for_timeout(2000)
        page.remove_listener("response", handle_list_response)

        if not prestige_list:
            print("Не удалось автоматически перехватить список престиж-классов.")
            browser.close()
            return

        print(f"Найдено престиж-классов: {len(prestige_list)}")

        # Также собираем реальные href ссылок со страницы, чтобы точно знать URL карточки (например, /class/prestige/arcaneArcher или /prestigeClass/arcaneArcher)
        hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.getAttribute('href'))")

        aliases = []
        for idx, item in enumerate(prestige_list):
            alias = sanitize_filename(item.get("alias") or f"prestige_{idx}")
            aliases.append(alias)

            short_path = os.path.join(SHORT_DIR, f"{alias}.json")
            with open(short_path, "w", encoding="utf-8") as f:
                json.dump(item, f, ensure_ascii=False, indent=2)

        print(f"Краткие файлы сохранены в '{SHORT_DIR}/'. Начинаю загрузку полных данных...\n")

        for idx, alias in enumerate(aliases, 1):
            # Подбираем точный путь из ссылок на странице или используем стандартный шаблон
            matched_href = next((h for h in hrefs if h and h.endswith(f"/{alias}")), None)
            if matched_href:
                page_url = matched_href if matched_href.startswith("http") else f"https://pathfinder.family{matched_href}"
            else:
                page_url = f"https://pathfinder.family{alias}"

            captured_data = None

            def handle_item_response(response):
                nonlocal captured_data
                if "/api/" in response.url and alias.lower() in response.url.lower():
                    try:
                        if "application/json" in response.headers.get("content-type", ""):
                            captured_data = response.json()
                    except Exception:
                        pass

            page.on("response", handle_item_response)
            try:
                page.goto(page_url, wait_until="networkidle", timeout=30000)
                if captured_data is None:
                    page.wait_for_timeout(1500)
            except Exception as e:
                print(f"[{idx}/{len(aliases)}] Ошибка загрузки {page_url}: {e}")
            finally:
                page.remove_listener("response", handle_item_response)

            if captured_data is not None:
                full_path = os.path.join(FULL_DIR, f"{alias}.json")
                with open(full_path, "w", encoding="utf-8") as f:
                    json.dump(captured_data, f, ensure_ascii=False, indent=2)
                print(f"[{idx}/{len(aliases)}] Сохранен: {alias}.json")
            else:
                print(f"[{idx}/{len(aliases)}] Не удалось перехватить JSON для {alias} ({page_url})")

            time.sleep(0.5)

        browser.close()

    print("\nГотово!")

if __name__ == "__main__":
    main()
