import json
import os
import re
import time
import urllib.parse
import urllib.request

BASE_URL = "https://pathfinder.family"
RACES_API_URL = BASE_URL + "/api/races"
RACE_INFO_API_URL = BASE_URL + "/api/raceInfo?alias="
OUTPUT_DIR = "."  # Сохраняем в текущую папку (например, src/content/trait/race/alterrace)

# Словарь популярных альтернативных расовых особенностей (RU -> EN)
COMMON_ALTER_TRAITS_MAP = {
    "око таланта": "Eye for Talent",
    "сердце полей": "Heart of the Fields",
    "сердце улиц": "Heart of the Streets",
    "сердце дикой природы": "Heart of the Wilderness",
    "небесный крестоносец": "Celestial Crusader",
    "крестоносная магия": "Crusader Magic",
    "бессмертный дух": "Immortal Spark",
    "возвышенная сопротивляемость": "Exalted Resistance",
    "ореол": "Halo",
    "рожденный небом": "Heavenborn",
    "бессмертная искра": "Deathless Spirit",
    "неподкупный": "Incorruptible",
    "утраченное обещание": "Lost Promise",
    "отпрыск человечества": "Scion of Humanity",
    "несущий истину": "Truespeaker",
}

def strip_html(text: str) -> str:
    return re.sub(r'<[^>]+>', '', str(text)).strip()

def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r'[\\/*?:"<>|]', "_", str(name)).strip()
    return cleaned[:80]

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

def extract_replaced_traits(trait: dict, raw_desc: str):
    """
    Извлекает заменяемые базовые черты:
    1) из массива trait['baseRaceTraits'] (основной способ в API pathfinder.family);
    2) из фразы 'Этот штрих заменяет ...' в тексте описания (если она там есть),
       и удаляет эту фразу из основного текста benefit.
    """
    replaced_list = []
    api_base_traits = trait.get("baseRaceTraits")
    if isinstance(api_base_traits, list):
        replaced_list = [strip_html(t) for t in api_base_traits if t]

    clean_desc = raw_desc
    # Ищем предложение вида "Этот штрих заменяет ..." или "Эта расовая особенность заменяет ..."
    pattern = re.compile(
        r'(?:<[^>]+>\s*)*(?:Этот\s+штрих|Эта\s+(?:расовая\s+)?особенность|Эта\s+черта\s+народа)\s+заменяет\s+([^.<]+)\.(?:\s*</[^>]+>)*',
        re.IGNORECASE
    )
    match = pattern.search(clean_desc)
    if match:
        if not replaced_list:
            extracted_raw = strip_html(match.group(1))
            # Разбиваем по запятым или союзу "и", если перечислено несколько черт
            parts = re.split(r',\s*|\s+и\s+', extracted_raw)
            replaced_list = [p.strip() for p in parts if p.strip()]
        # Вырезаем эту строчку из основного описания, так как она вынесена в отдельный параметр
        clean_desc = pattern.sub('', clean_desc).strip()

    return clean_desc, replaced_list

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"1. Загружаю список рас с {RACES_API_URL}...")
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

        alter_traits = race_info.get("alterRaceTraits") or []

        for t_idx, trait in enumerate(alter_traits):
            raw_t_name = (trait.get("name") or "").strip()
            t_name = strip_html(raw_t_name)
            raw_t_desc = (trait.get("description") or "").strip()

            clean_benefit, replaced_traits = extract_replaced_traits(trait, raw_t_desc)

            # Определяем engName и генерируем латинский alias
            eng_name = COMMON_ALTER_TRAITS_MAP.get(t_name.lower())
            if not eng_name:
                match = re.search(r'\(([A-Za-z][A-Za-z\s\'-]+)\)', t_name)
                if match:
                    eng_name = match.group(1).strip().capitalize()

            if eng_name:
                trait_alias = to_camel_case(eng_name)
            else:
                trait_alias = transliterate_ru_to_camel(t_name)

            if not trait_alias:
                trait_alias = f"{race_alias}AlterTrait{t_idx}"

            trait_alias = sanitize_filename(trait_alias)

            file_alias = trait_alias
            if file_alias in used_aliases:
                file_alias = sanitize_filename(f"{race_alias}_{trait_alias}")
            used_aliases.add(file_alias)

            # Формируем JSON по образцу koboldFaith.json + поле baseRaceTrait
            trait_obj = {
                "alias": file_alias,
                "name": t_name,
                "engName": eng_name or t_name,
                "benefit": clean_benefit,
                "baseRaceTrait": replaced_traits,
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

        print(f"[{idx}/{len(races)}] Обработана раса: {race_name} ({race_alias}) — альтернативных черт: {len(alter_traits)}")
        time.sleep(0.2)

    print(f"\nГотово! Создано файлов альтернативных расовых особенностей: {saved_count}")

if __name__ == "__main__":
    main()
