import { defineCollection, z } from 'astro:content';

// === Заклинания ===
const spellSchoolType = z.object({
  name: z.string(),
  alias: z.string(),
});

const spellSchool = z.object({
  name: z.string(),
  alias: z.string(),
  type: spellSchoolType,
});

const spellClass = z.object({
  name: z.string(),
  alias: z.string(),
  level: z.number(),
});

const spells = defineCollection({
  type: 'data',
  schema: z.object({
    name: z.string(),
    alias: z.string(),
    shortDescriptionComponents: z.string().optional(),
    shortDescription: z.string(),
    schools: z.array(spellSchool),
    classes: z.array(spellClass),
  }),
});

// === Штрихи ===
const traitParentType = z.object({
  name: z.string(),
  alias: z.string(),
  description: z.string().optional(),
  parentType: z.null().optional(),
});

const traitType = z.object({
  name: z.string(),
  alias: z.string(),
  description: z.string().optional(),
  parentType: traitParentType.optional(),
});

const traitBook = z.object({
  alias: z.string(),
  name: z.string(),
  order: z.number().optional(),
  abbreviation: z.string(),
});

const traits = defineCollection({
  type: 'data',
  schema: z.object({
    alias: z.string(),
    name: z.string(),
    engName: z.string().optional(),
    benefit: z.string(),
    prerequisites: z.string().optional(),
    type: traitType,
    book: traitBook,
  }),
});

// === Ловушки ===
// (Предполагаемая структура - уточните, если отличается)
const traps = defineCollection({
  type: 'data',
  schema: z.object({
    name: z.string(),
    alias: z.string(),
    cr: z.number().optional(),
    type: z.string().optional(),
    description: z.string().optional(),
    search: z.string().optional(),
    disable: z.string().optional(),
    effect: z.string().optional(),
    reset: z.string().optional(),
  }).optional(),
});

export const collections = { spells, traits, traps };