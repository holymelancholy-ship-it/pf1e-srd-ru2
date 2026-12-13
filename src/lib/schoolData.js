// src/lib/schoolData.js
// Автоматически собирает данные о школах из MD-файлов в src/pages/spells/schools/

// Читаем все MD-файлы школ
const schoolModules = import.meta.glob('../pages/spells/schools/*.md', { eager: true });

// Преобразуем в массив школ
const ALL_SCHOOLS = Object.entries(schoolModules)
  .map(([path, module]) => {
    const fm = module.frontmatter || {};
    const slug = path.split('/').pop()?.replace('.md', '');
    return {
      id: slug,
      name: fm.name,
      name_en: fm.name_en,
      category: fm.category,
      source: fm.source,
      icon: fm.icon,
      color: fm.color,
      short_desc: fm.short_desc,
      // Дополнительные поля для сфокусированных школ
      associated_school: fm.associated_school,
      associated_school_slug: fm.associated_school_slug,
      replaces_school: fm.replaces_school,
      replaces_school_slug: fm.replaces_school_slug,
      replaces_abilities: fm.replaces_abilities,
    };
  })
  .filter(s => s.name) // убираем пустые/битые файлы
  .sort((a, b) => {
    // Сортировка: сначала по категории, потом по имени
    const catOrder = {
      'Стандартные': 1,
      'Сфокусированные': 2,
      'Тассилонские': 3,
      'У-син': 4,
      'Элементальные': 5,
    };
    const catDiff = (catOrder[a.category] || 99) - (catOrder[b.category] || 99);
    if (catDiff !== 0) return catDiff;
    return a.name.localeCompare(b.name, 'ru');
  });

// Группы школ
export const SCHOOL_GROUPS = {
  'Стандартные': [
    'Преграждение', 'Воплощение', 'Прорицание', 'Очарование',
    'Разрушение', 'Иллюзия', 'Некромантия', 'Превращение', 'Универсализм',
  ],
  'У-син': ['Вода', 'Дерево', 'Земля', 'Металл', 'Огонь'],
  'Элементальные': ['Вода', 'Воздух', 'Земля', 'Огонь'],
};

// Школы по категориям (вычисляются динамически)
export function getSchoolsByCategory(category) {
  return ALL_SCHOOLS.filter(s => s.category === category);
}

// Получить школу по ID
export function getSchoolById(id) {
  return ALL_SCHOOLS.find(s => s.id === id);
}

// Получить группу школы
export function getSchoolGroup(school) {
  if (!school) return 'Стандартные';
  if (SCHOOL_GROUPS['У-син'].includes(school)) return 'У-син';
  if (SCHOOL_GROUPS['Элементальные'].includes(school)) return 'Элементальные';
  return 'Стандартные';
}

// Цвета школ
export const SCHOOL_COLORS = {
  'Преграждение': '#1e5aa8',
  'Воплощение': '#7a2ea8',
  'Прорицание': '#b8860b',
  'Очарование': '#c2185b',
  'Разрушение': '#c62828',
  'Иллюзия': '#6a1b9a',
  'Некромантия': '#37474f',
  'Превращение': '#2e7d32',
  'Универсализм': '#607d8b',
  'Вода': '#0277bd',
  'Дерево': '#388e3c',
  'Земля': '#795548',
  'Металл': '#78909c',
  'Огонь': '#e64a19',
  'Воздух': '#81d4fa',
};

// Классы заклинателей (для фильтров)
export const SPELL_CLASSES = [
  'Адепт', 'Алхимик', 'Антипаладин', 'Арканист', 'Бард', 'Ведьма', 'Волшебник',
  'Гипнотизёр', 'Друид', 'Жрец', 'Жрец Войны', 'Инквизитор', 'Колдун',
  'Кровавая ярость', 'Медиум', 'Нескованный призыватель', 'Оккультист',
  'Омдура', 'Оракул', 'Охотник', 'Охотник на вампиров', 'Паладин',
  'Призыватель', 'Скальд', 'Следователь', 'Следопыт', 'Спиритуалист',
  'Чародей', 'Шаман', 'Экстрасенс',
];

export const SPELL_LEVELS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9];

export { ALL_SCHOOLS };