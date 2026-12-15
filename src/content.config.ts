import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// === ЗАКЛИНАНИЯ ===
const spells = defineCollection({
  loader: glob({ pattern: '**/*.json', base: './src/content/spell' }),
  schema: z.object({
    name: z.string(),
    alias: z.string(),
  }).passthrough(),
});

// === ШТРИХИ ===
// Все вложенные объекты — passthrough, чтобы не падать на неизвестных полях
const traits = defineCollection({
  loader: glob({ pattern: '**/*.json', base: './src/content/trait' }),
  schema: z.object({
    alias: z.string(),
    name: z.string(),
  }).passthrough(),
});

// === ЛОВУШКИ ===
const traps = defineCollection({
  loader: glob({ pattern: '**/*.json', base: './src/content/trap' }),
  schema: z.object({
    name: z.string().optional(),
  }).passthrough(),
});

// === НАВЫКИ ===
const skills = defineCollection({
  loader: glob({ pattern: '**/*.json', base: './src/content/skill' }),
  schema: z.object({
    name: z.string(),
    alias: z.string(),
    description: z.string().optional(),
    fullDescription: z.string().optional(),
    ability: z.object({
      name: z.string(),
      alias: z.string(),
      shortName: z.string(),
      isSkillArmorPenalty: z.boolean(),
    }),
  }).passthrough(),
});

// === ПЕРСОНАЖИ ВЕДУЩЕГО ===
const npc = defineCollection({
  loader: glob({ pattern: '**/*.json', base: './src/content/class/npc' }),
  schema: z.object({
    name: z.string(),
    alignment: z.string().optional(),
    hitDie: z.number().optional(),
    skillRanksPerLevel: z.number().optional(),
    tableFeatures: z.string().optional(),
    features: z.string().optional(),
    skills: z.array(z.object({
      name: z.string(),
      alias: z.string(),
      ability: z.object({
        name: z.string(),
        alias: z.string(),
        shortName: z.string(),
        isSkillArmorPenalty: z.boolean(),
      }),
    })).optional(),
  }).passthrough(),
});

export const collections = { spells, traits, traps, skills, npc };