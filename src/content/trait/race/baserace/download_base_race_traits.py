import json
import os
import re
import time
import urllib.parse
import urllib.request

BASE_URL = "https://pathfinder.family"
RACES_API_URL = BASE_URL + "/api/races"
RACE_INFO_API_URL = BASE_URL + "/api/raceInfo?alias="
OUTPUT_DIR = "."  # Сохраняем в текущую папку (например, src/content/trait/race/baserace)

PSRD_RACES_URLS = [
    "https://githubusercontent.com",
    "https://githubusercontent.com",
    "https://githubusercontent.com",
    "https://githubusercontent.com",
    "https://githubusercontent.com",
    "https://githubusercontent.com",
    "https://githubusercontent.com",
]

COMMON_TRAITS_MAP = {
    "средний размер": "Medium",
    "маленький размер": "Small",
    "нормальная скорость": "Normal Speed",
    "медленная и устойчивая": "Slow and Steady",
    "базовая скорость": "Normal Speed",
    "языки": "Languages",
    "ночное зрение": "Darkvision",
    "сумеречное зрение": "Low-Light Vision",
    "дополнительная черта": "Bonus Feat",
    "умелый": "Skilled",
    "острые чувства": "Keen Senses",
    "эльфийская кровь": "Elf Blood",
    "орочья кровь": "Orc Blood",
    "эльфийские иммунитеты": "Elven Immunities",
    "эльфийская магия": "Elven Magic",
    "знание оружия": "Weapon Familiarity",
    "адаптивность": "Adaptability",
    "многогранность": "Multitalented",
    "устрашающий": "Intimidating",
    "свирепость орков": "Orc Ferocity",
    "бесстрашный": "Fearless",
    "удача полуросликов": "Halfling Luck",
    "уверенный шаг": "Sure-Footed",
    "небесная устойчивость": "Celestial Resistance",
    "псевдозаклинание": "Spell-Like Ability",
}

def strip_html(text: str) -> str:
    return re.sub(r'<[^>]+>', '', str(text)).strip()

def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()
    return cleaned[:80]  # Ограничиваем длину имени файла для защиты от лимита путей Windows

def to_camel_case(text: str) -> str:
    words = re.findall(r'[A-Za-z0-9]+', text)
    if not words:
        return ""
    return words[0].lower() + "".join(w.capitalize() for w in words[1:])

def transliterate_ru_to_camel(text: str) -> str:
    clean_text = strip_html(text)
    translit_map = {
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
        'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
        'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
        'ф': 'f', 'х': 'kh', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch',
        'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya'
    }
    res = "".join(translit_map.get(ch.lower(), ch) for ch in clean_text)
    return to_camel_case(res)

def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def load_psrd_traits_lookup() -> dict:
    lookup = {}
    for url in PSRD_RACES_URLS:
        try:
            data = fetch_json(url)
            race_key = data.get("name", "").lower().replace("-", "").replace(" ", "")
            sections = data.get("sections", [])
            for sec in sections:
                if sec.get("type") == "section" and "Racial Traits" in sec.get("name", ""):
                    trait_sections = [s for s in sec.get("sections", []) if s.get("type") == "racial_trait"]
                    lookup[race_key] = [t.get("name") for t in trait_sections if t.get("name")]
        except Exception:
            pass
    return lookup

def is_ability_modifier_trait(trait_name: str, index: int) -> bool:
    name_clean = strip_html(trait_name)
    if index == 0 and (
        name_clean.startswith("+")
        or name_clean.startswith("-")
        or name_clean.startswith("–")
        or name_clean.startswith("—")
        or "модификатор" in name_clean.lower()
        or "характеристик" in name_clean.lower()
        or any(stat in name_clean.lower() for stat in ["сила", "ловкость", "выносливость", "интеллект", "мудрость", "харизма"])
    ):
        return True
    return False

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("1. Загружаю справочник английских названий из PSRD-Data...")
    psrd_lookup = load_psrd_traits_lookup()

    print(f"2. Загружаю список рас с {RACES_API_URL}...")
    races = fetch_json(RACES_API_URL)
    print(f"Найдено рас: {len(races)}\n")

    saved_count = 0
    used_aliases = set()

    for idx, race in enumerate(races, 1):
        race_alias = race.get("alias")
        race_name = race.get("name", "")
        race_book = race.get("book") or {
            "alias": "unknown",
            "name": "Unknown",
            "order": 0,
            "abbreviation": ""
        }

        if not race_alias:
            continue

        info_url = RACE_INFO_API_URL + urllib.parse.quote(str(race_alias))
        try:
            race_info = fetch_json(info_url)
        except Exception as e:
            print(f"[{idx}/{len(races)}] Ошибка загрузки {info_url}: {e}")
            continue

        base_traits = race_info.get("baseRaceTraits") or []
        psrd_race_traits = psrd_lookup.get(race_alias.lower(), [])

        for t_idx, trait in enumerate(base_traits):
            raw_t_name = (trait.get("name") or "").strip()
            t_name = strip_html(raw_t_name)
            t_desc = (trait.get("description") or "").strip()

            # Пропускаем первый блок с модификаторами характеристик (+2 / +4 / -2)
            if is_ability_modifier_trait(raw_t_name, t_idx):
                continue

            eng_name = COMMON_TRAITS_MAP.get(t_name.lower())
            if not eng_name and t_idx < len(psrd_race_traits):
                eng_name = psrd_race_traits[t_idx]
            if not eng_name:
                match = re.search(r'\(([A-Za-z][A-Za-z\s\'-]+)\)', t_name)
                if match:
                    eng_name = match.group(1).strip().capitalize()

            if eng_name:
                trait_alias = to_camel_case(eng_name)
            else:
                trait_alias = transliterate_ru_to_camel(t_name)

            if not trait_alias:
                trait_alias = f"{race_alias}Trait{t_idx}"

            trait_alias = sanitize_filename(trait_alias)

            file_alias = trait_alias
            if file_alias in used_aliases:
                file_alias = sanitize_filename(f"{race_alias}_{trait_alias}")
            used_aliases.add(file_alias)

            trait_obj = {
                "alias": file_alias,
                "name": t_name,
                "engName": eng_name or t_name,
                "benefit": t_desc,
                "prerequisites": f'<a href="/race/{race_alias}" class="link">{race_name.lower()}</a>',
                "type": {
                    "name": "Народный",
                    "alias": "race",
                    "description": (
                        '<p class="indent">Народные штрихи привязаны к определённым народам или этносам. '
                        'Чтобы выбрать народный штрих, ваш персонаж должен относиться к народу или этносу этого штриха. '
                        'Если впоследствии ваша принадлежность к народу или этносу изменится (что возможно благодаря магии '
                        'полиморфизма или заклинанию <a href="/spell/reincarnate" class="link">реинкарнации</a>), преимущества, '
                        'данные этим штрихом, сохранятся - только если ваш разум и память изменятся, вы сможете утратить пользу '
                        'от этого штриха народа. Конечно же, в таком случае вы также потеряете свои навыки, черты и многое другое.</p>'
                    ),
                    "parentType": None
                },
                "book": race_book
            }

            file_path = os.path.join(OUTPUT_DIR, f"{file_alias}.json")
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(trait_obj, f, ensure_ascii=False, indent=2)

            saved_count += 1

        print(f"[{idx}/{len(races)}] Обработана раса: {race_name} ({race_alias})")
        time.sleep(0.2)

    print(f"\nГотово! Создано файлов расовых особенностей: {saved_count}")

if __name__ == "__main__":
    main()
