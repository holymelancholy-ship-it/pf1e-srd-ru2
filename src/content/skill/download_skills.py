import json
import os
import re
import time
import urllib.parse
import urllib.request
from playwright.sync_api import sync_playwright

BASE_URL = "https://pathfinder.family"
SKILLS_PAGE_URL = BASE_URL + "/skill"
SKILL_INFO_API_URL = BASE_URL + "/api/skillInfo?alias="
OUTPUT_DIR = "."  # Сохраняем файлы прямо в текущую папку (например, src/content/skill)

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()

def fetch_json_direct(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def get_skill_aliases() -> list[str]:
    aliases = set()

    # Сначала пробуем прямой API списка навыков, если он открыт
    for candidate_api in ["/api/skills", "/api/skill"]:
        try:
            data = fetch_json_direct(BASE_URL + candidate_api)
            if isinstance(data, list) and len(data) > 0:
                for item in data:
                    if isinstance(item, dict) and item.get("alias"):
                        aliases.add(item["alias"])
                if aliases:
                    return sorted(aliases)
        except Exception:
            pass

    # Если прямой список не подошёл — открываем страницу /skill через Playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        def handle_response(response):
            if "/api/" in response.url and "application/json" in response.headers.get("content-type", ""):
                try:
                    data = response.json()
                    if isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict) and item.get("alias"):
                                aliases.add(item["alias"])
                except Exception:
                    pass

        page.on("response", handle_response)
        page.goto(SKILLS_PAGE_URL, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(1500)

        # Дополнительно собираем все ссылки вида /skill/<alias> со страницы
        hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.getAttribute('href'))")
        for href in hrefs:
            if href and href.startswith("/skill/"):
                part = href.replace("/skill/", "").split("?")[0].strip("/")
                if part and part not in ["list", "description"]:
                    aliases.add(part)

        browser.close()

    return sorted(aliases)

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"1. Собираю список всех навыков с {SKILLS_PAGE_URL}...")
    aliases = get_skill_aliases()
    print(f"Найдено навыков: {len(aliases)} ({', '.join(aliases)})\n")

    if not aliases:
        print("Не удалось найти навыки.")
        return

    saved_count = 0
    for idx, raw_alias in enumerate(aliases, 1):
        safe_alias = sanitize_filename(raw_alias)
        file_path = os.path.join(OUTPUT_DIR, f"{safe_alias}.json")

        if os.path.exists(file_path):
            print(f"[{idx}/{len(aliases)}] Уже существует, пропускаю: {safe_alias}.json")
            continue

        info_url = SKILL_INFO_API_URL + urllib.parse.quote(str(raw_alias))
        try:
            skill_data = fetch_json_direct(info_url)
            # Если в ответе API нет поля alias, добавляем его для удобства в Astro
            if isinstance(skill_data, dict) and "alias" not in skill_data:
                skill_data = {"alias": raw_alias, **skill_data}

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(skill_data, f, ensure_ascii=False, indent=2)

            print(f"[{idx}/{len(aliases)}] Сохранен: {safe_alias}.json")
            saved_count += 1
        except Exception as e:
            print(f"[{idx}/{len(aliases)}] Ошибка при загрузке {info_url}: {e}")

        time.sleep(0.2)

    print(f"\nГотово! Сохранено файлов: {saved_count}")

if __name__ == "__main__":
    main()
