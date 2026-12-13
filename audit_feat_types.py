import os
import re

# Ваш канонический список — должен совпадать с CANONICAL_TYPES в featTypes.js
CANONICAL_TYPES = {
    'Общая', 'Боевая', 'Метамагическая', 'Созидательная',
    'Черта выдержки', 'Черта командной работы', 'Ковен',
    'Черта выступления', 'Черта стиля', 'Критическая',
    'Черта взгляда', 'Карбункул', 'Мифическая',
    'Техника охотника на вампиров', 'Проводящая',
}

# Маркеры для нормализации (как в featTypes.js)
MARKERS = [
    ['метамаг', 'Метамагическая'],
    ['созидат', 'Созидательная'],
    ['выдерж',  'Черта выдержки'],
    ['ковен',   'Ковен'],
    ['командн', 'Черта командной работы'],
    ['выступ',  'Черта выступления'],
    ['стиля',   'Черта стиля'],
    ['критич',  'Критическая'],
    ['взгляд',  'Черта взгляда'],
    ['карбункул', 'Карбункул'],
    ['мифич',   'Мифическая'],
    ['вампир',  'Техника охотника на вампиров'],
    ['охотн',   'Техника охотника на вампиров'],
    ['провод',  'Проводящая'],
    ['общ',     'Общая'],
    ['боев',    'Боевая'],
]

def normalize_all(raw):
    """Возвращает список канонических типов для одного куска строки."""
    key = raw.lower()
    found = []
    for marker, canon in MARKERS:
        if marker in key and canon not in found:
            found.append(canon)
    return found

def parse_types(type_string):
    """Как parseFeatTypes в featTypes.js."""
    if not type_string or not type_string.strip():
        return ['Общая']
    parts = [p.strip() for p in type_string.split(',') if p.strip()]
    result = []
    for part in parts:
        for canon in normalize_all(part):
            if canon not in result:
                result.append(canon)
    if not result:
        cleaned = re.sub(r'черт[а-яё]*', '', type_string, flags=re.IGNORECASE)
        cleaned = cleaned.replace('(', '').replace(')', '').strip()
        if cleaned:
            return [cleaned]
        return ['Общая']
    return result

def extract_type_from_md(filepath):
    """Извлекает поле type из YAML frontmatter .md файла."""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    # Ищем между --- и ---
    match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
    if not match:
        return None
    frontmatter = match.group(1)
    # Ищем type: "..." или type: | (блок-строка)
    m = re.search(r'^type:\s*"([^"]*)"', frontmatter, re.MULTILINE)
    if m:
        return m.group(1)
    m = re.search(r'^type:\s*([^\n]+)', frontmatter, re.MULTILINE)
    if m:
        return m.group(1).strip().strip('"')
    return None

def main():
    feats_dir = 'src/pages/feats'
    problems = []      # файлы с "кривым" типом
    all_raw_types = {} # частотность сырых строк type
    all_parsed = set() # все канонические типы, которые реально встречаются

    for filename in sorted(os.listdir(feats_dir)):
        if not filename.endswith('.md'):
            continue
        filepath = os.path.join(feats_dir, filename)
        raw_type = extract_type_from_md(filepath)

        if raw_type is None:
            problems.append((filename, None, 'НЕТ ПОЛЯ type'))
            continue

        all_raw_types[raw_type] = all_raw_types.get(raw_type, 0) + 1
        parsed = parse_types(raw_type)
        all_parsed.update(parsed)

        # Проверяем: каждый ли канонический тип из parsed есть в CANONICAL_TYPES
        bad = [t for t in parsed if t not in CANONICAL_TYPES]
        if bad:
            problems.append((filename, raw_type, f'НЕ В СПИСКЕ: {bad}'))
        # Проверяем: сырая строка совпадает ли с результатом нормализации?
        # (если "Общая черта" → "Общая", значит сырая строка кривая)
        elif raw_type.strip() != ' '.join(parsed):
            problems.append((filename, raw_type, f'НЕ НОРМАЛИЗОВАНО (станет: {parsed})'))

    # === ОТЧЁТ ===
    print('=' * 70)
    print(f'📊 Всего файлов: {sum(all_raw_types.values())}')
    print(f'📋 Уникальных сырых типов: {len(all_raw_types)}')
    print(f'✅ Канонических типов в данных: {len(all_parsed)}')
    print('=' * 70)

    print('\n📌 ВСЕ СЫРЫЕ ЗНАЧЕНИЯ type (частотность):')
    print('-' * 70)
    for raw, count in sorted(all_raw_types.items(), key=lambda x: -x[1]):
        parsed = parse_types(raw)
        marker = '⚠️' if raw.strip() != ' '.join(parsed) else '✓'
        print(f'  {marker} [{count:3d}×] "{raw}"  →  {parsed}')

    print('\n🔴 ПРОБЛЕМНЫЕ ФАЙЛЫ:')
    print('-' * 70)
    if not problems:
        print('  Всё чисто! 🎉')
    else:
        for filename, raw, reason in problems:
            print(f'  ❌ {filename}')
            print(f'     type: "{raw}"')
            print(f'     {reason}')
            print()

    print('\n🟡 ТИПЫ В CANONICAL_TYPES, КОТОРЫХ НЕТ В ДАННЫХ:')
    print('-' * 70)
    unused = CANONICAL_TYPES - all_parsed
    if not unused:
        print('  (нет — все используются)')
    else:
        for t in sorted(unused):
            print(f'  • {t}')

if __name__ == '__main__':
    main()