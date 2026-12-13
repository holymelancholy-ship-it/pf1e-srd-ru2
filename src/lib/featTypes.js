// src/lib/featTypes.js

export const CANONICAL_TYPES = [
  'Общая', 'Боевая', 'Метамагическая', 'Созидательная',
  'Черта выдержки', 'Черта командной работы', 'Ковен',
  'Черта выступления', 'Черта стиля', 'Критическая',
  'Черта взгляда', 'Карбункул', 'Мифическая',
  'Техника охотника на вампиров', 'Проводящая',
];

const MARKERS = [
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
];

function normalizeAll(raw) {
  const key = raw.toLowerCase();
  const found = [];
  for (const [marker, canon] of MARKERS) {
    if (key.includes(marker) && !found.includes(canon)) {
      found.push(canon);
    }
  }
  return found;
}

// Принимает и строку, и массив
export function parseFeatTypes(typeInput) {
  // Если уже массив — возвращаем как есть
  if (Array.isArray(typeInput)) {
    return typeInput.length ? typeInput : ['Общая'];
  }
  
  // Если строка — парсим
  if (!typeInput || !typeInput.trim()) return ['Общая'];
  const parts = typeInput.split(',').map((s) => s.trim()).filter(Boolean);
  const result = [];
  for (const part of parts) {
    for (const canon of normalizeAll(part)) {
      if (!result.includes(canon)) result.push(canon);
    }
  }
  return result.length ? result : ['Общая'];
}