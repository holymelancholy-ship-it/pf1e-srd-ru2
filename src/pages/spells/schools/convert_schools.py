import os
import json

# Данные школ (можно импортировать из JS, но для простоты дублируем здесь)
SCHOOLS = [
    # Стандартные школы
    {"id": "abjuration", "name": "Школа преграждения", "name_en": "Abjuration", "category": "Стандартные", "source": "Core Rulebook", "short_desc": "Специалист по преграждению защищается магией от магии и практикуется в защитных и охранных чарах.", "icon": "🛡️", "color": "#1e5aa8"},
    {"id": "conjuration", "name": "Школа воплощения", "name_en": "Conjuration", "category": "Стандартные", "source": "Core Rulebook", "short_desc": "Специалист по воплощению занимается призывом существ и магических явлений.", "icon": "🌀", "color": "#7a2ea8"},
    {"id": "divination", "name": "Школа прорицания", "name_en": "Divination", "category": "Стандартные", "source": "Core Rulebook", "short_desc": "Специалист по прорицанию умеет видеть на расстоянии, делать предсказания и применять магию для исследования мира.", "icon": "👁️", "color": "#b8860b"},
    {"id": "enchantment", "name": "Школа очарования", "name_en": "Enchantment", "category": "Стандартные", "source": "Core Rulebook", "short_desc": "Специалист по очарованию управляет и манипулирует разумом своих жертв.", "icon": "💫", "color": "#c2185b"},
    {"id": "evocation", "name": "Школа разрушения", "name_en": "Evocation", "category": "Стандартные", "source": "Core Rulebook", "short_desc": "Специалисты по разрушению работают с чистой магией и с пугающей легкостью могут использовать ее как для созидания, так и для уничтожения.", "icon": "⚡", "color": "#c62828"},
    {"id": "illusion", "name": "Школа иллюзии", "name_en": "Illusion", "category": "Стандартные", "source": "Core Rulebook", "short_desc": "Специалисты по иллюзиям применяют магию, чтобы творить видения, вводящие в заблуждение и поражающие врагов.", "icon": "🎭", "color": "#6a1b9a"},
    {"id": "necromancy", "name": "Школа некромантии", "name_en": "Necromancy", "category": "Стандартные", "source": "Core Rulebook", "short_desc": "Специалисты по некромантии управляют и используют против своих врагов омерзительную силу смерти.", "icon": "💀", "color": "#37474f"},
    {"id": "transmutation", "name": "Школа превращения", "name_en": "Transmutation", "category": "Стандартные", "source": "Core Rulebook", "short_desc": "Специалисты по превращениям меняют своей магией мир.", "icon": "🔄", "color": "#2e7d32"},
    {"id": "universal", "name": "Школа универсализма", "name_en": "Universal", "category": "Стандартные", "source": "Core Rulebook", "short_desc": "Волшебников, не специализирующихся в какой-то одной школе, называют универсалистами. У них самый богатый выбор заклинаний.", "icon": "🌟", "color": "#607d8b"},
    
    # Сфокусированные школы
    {"id": "deception", "name": "Школа обмана", "name_en": "Deception", "category": "Сфокусированные", "source": "Advanced Player's Guide", "short_desc": "Специалисты по обману фокусируются на иллюзиях и скрытности.", "icon": "🎭", "color": "#6a1b9a"},
    {"id": "enhancement", "name": "Школа усиления", "name_en": "Enhancement", "category": "Сфокусированные", "source": "Advanced Player's Guide", "short_desc": "Специалисты по усилению фокусируются на улучшении союзников и предметов.", "icon": "⬆️", "color": "#2e7d32"},
    {"id": "life", "name": "Школа жизни", "name_en": "Life", "category": "Сфокусированные", "source": "Advanced Player's Guide", "short_desc": "Специалисты по жизни фокусируются на исцелении и защите живых существ.", "icon": "💚", "color": "#388e3c"},
    {"id": "phantasm", "name": "Школа фантасмагии", "name_en": "Phantasm", "category": "Сфокусированные", "source": "Advanced Player's Guide", "short_desc": "Специалисты по фантасмагии создают иллюзии, воздействующие на разум.", "icon": "👻", "color": "#7b1fa2"},
    {"id": "shadow", "name": "Школа теней", "name_en": "Shadow", "category": "Сфокусированные", "source": "Advanced Player's Guide", "short_desc": "Специалисты по теням манипулируют тенями и полутенями.", "icon": "🌑", "color": "#424242"},
    {"id": "shapechange", "name": "Школа изменения формы", "name_en": "Shapechange", "category": "Сфокусированные", "source": "Advanced Player's Guide", "short_desc": "Специалисты по изменению формы фокусируются на полиморфизме.", "icon": "🦎", "color": "#00796b"},
    {"id": "undead", "name": "Школа нежити", "name_en": "Undead", "category": "Сфокусированные", "source": "Advanced Player's Guide", "short_desc": "Специалисты по нежити фокусируются на создании и контроле нежити.", "icon": "💀", "color": "#37474f"},
    
    # Тассилонские школы
    {"id": "envy", "name": "Школа зависти", "name_en": "Envy", "category": "Тассилонские", "source": "Pathfinder Campaign Setting: Rise of the Runelords", "short_desc": "Тассилонская школа зависти фокусируется на подавлении магии других.", "icon": "💚", "color": "#2e7d32"},
    {"id": "gluttony", "name": "Школа чревоугодия", "name_en": "Gluttony", "category": "Тассилонские", "source": "Pathfinder Campaign Setting: Rise of the Runelords", "short_desc": "Тассилонская школа чревоугодия фокусируется на поглощении и потреблении.", "icon": "🍽️", "color": "#795548"},
    {"id": "greed", "name": "Школа жадности", "name_en": "Greed", "category": "Тассилонские", "source": "Pathfinder Campaign Setting: Rise of the Runelords", "short_desc": "Тассилонская школа жадности фокусируется на накоплении и контроле.", "icon": "💰", "color": "#f9a825"},
    {"id": "lust", "name": "Школа похоти", "name_en": "Lust", "category": "Тассилонские", "source": "Pathfinder Campaign Setting: Rise of the Runelords", "short_desc": "Тассилонская школа похоти фокусируется на очаровании и манипуляции.", "icon": "💕", "color": "#c2185b"},
    {"id": "pride", "name": "Школа гордыни", "name_en": "Pride", "category": "Тассилонские", "source": "Pathfinder Campaign Setting: Rise of the Runelords", "short_desc": "Тассилонская школа гордыни фокусируется на усилении себя.", "icon": "👑", "color": "#6a1b9a"},
    {"id": "sloth", "name": "Школа лени", "name_en": "Sloth", "category": "Тассилонские", "source": "Pathfinder Campaign Setting: Rise of the Runelords", "short_desc": "Тассилонская школа лени фокусируется на замедлении и контроле времени.", "icon": "🐌", "color": "#78909c"},
    {"id": "wrath", "name": "Школа гнева", "name_en": "Wrath", "category": "Тассилонские", "source": "Pathfinder Campaign Setting: Rise of the Runelords", "short_desc": "Тассилонская школа гнева фокусируется на разрушении и атаке.", "icon": "😡", "color": "#c62828"},
    
    # Школы У-син
    {"id": "biomancy", "name": "Школа биомантии", "name_en": "Biomancy", "category": "У-син", "source": "Occult Adventures", "short_desc": "Биомантия манипулирует биологическими процессами и жизненной силой.", "icon": "🧬", "color": "#388e3c"},
    {"id": "mentalism", "name": "Школа ментализма", "name_en": "Mentalism", "category": "У-син", "source": "Occult Adventures", "short_desc": "Ментализм влияет на разум, мысли и восприятие.", "icon": "🧠", "color": "#5e35b1"},
    {"id": "somnamancy", "name": "Школа сомнамантии", "name_en": "Somnamancy", "category": "У-син", "source": "Occult Adventures", "short_desc": "Сомнамантия управляет снами и подсознанием.", "icon": "💭", "color": "#3949ab"},
    {"id": "fleshwarping", "name": "Школа телесной магии", "name_en": "Fleshwarping", "category": "У-син", "source": "Occult Adventures", "short_desc": "Телесная магия изменяет физические формы и тела.", "icon": "🦴", "color": "#ad1457"},
    
    # Элементальные школы
    {"id": "air", "name": "Школа воздуха", "name_en": "Air", "category": "Элементальные", "source": "Advanced Player's Guide", "short_desc": "Стихия воздуха — ветер, молнии, полёт, звук. Скорость и свобода.", "icon": "💨", "color": "#81d4fa"},
    {"id": "earth", "name": "Школа земли", "name_en": "Earth", "category": "Элементальные", "source": "Advanced Player's Guide", "short_desc": "Стихия земли — камень, почва, кристаллы, магма. Прочность и стабильность.", "icon": "🪨", "color": "#795548"},
    {"id": "fire", "name": "Школа огня", "name_en": "Fire", "category": "Элементальные", "source": "Advanced Player's Guide", "short_desc": "Стихия огня — пламя, жар, взрывы, пепел. Разрушение и очищение.", "icon": "🔥", "color": "#e64a19"},
    {"id": "water", "name": "Школа воды", "name_en": "Water", "category": "Элементальные", "source": "Advanced Player's Guide", "short_desc": "Стихия воды — жидкости, лёд, туман, морские течения. Исцеление и разрушение.", "icon": "💧", "color": "#0277bd"},
]

def escape_yaml(value):
    if not value:
        return '""'
    if ':' in value or '"' in value or '#' in value:
        return '"' + value.replace('"', '\\"') + '"'
    return f'"{value}"'

def main():
    output_dir = 'src/pages/spells/schools'
    os.makedirs(output_dir, exist_ok=True)
    
    # Удаляем старые файлы
    for fn in os.listdir(output_dir):
        if fn.endswith('.md'):
            os.remove(os.path.join(output_dir, fn))
    
    created = 0
    for school in SCHOOLS:
        filename = f"{school['id']}.md"
        filepath = os.path.join(output_dir, filename)
        
        content = f"""---
layout: ../../../layouts/SchoolLayout.astro
name: {escape_yaml(school['name'])}
name_en: {escape_yaml(school['name_en'])}
category: {escape_yaml(school['category'])}
source: {escape_yaml(school['source'])}
short_desc: {escape_yaml(school['short_desc'])}
icon: {escape_yaml(school['icon'])}
color: {escape_yaml(school['color'])}
---

{school['short_desc']}

**Источник:** {school['source']}

**Категория:** {school['category']}
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        created += 1
        print(f"✓ {school['name']} → {filename}")
    
    print(f"\n✅ Создано файлов: {created}")

if __name__ == '__main__':
    main()