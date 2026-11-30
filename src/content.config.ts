import { defineCollection, reference } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

/** Every user-facing text exists in both languages (R-07). */
const localized = z.object({ en: z.string().min(1), pt: z.string().min(1) });

/**
 * `sample: true` marks placeholder content written before the real content existed.
 * Every sample entry must be replaced or deleted before the first deploy.
 */
const sample = z.boolean().default(false);

/** One YAML file per company in src/content/companies/. The file name is the URL slug. */
const companies = defineCollection({
  loader: glob({ pattern: '*.yaml', base: './src/content/companies' }),
  schema: z.object({
    sample,
    name: z.string(),
    role: localized,
    start: z.number().int(),
    /** null while it is the current job. */
    end: z.number().int().nullable(),
    workMode: z.enum(['remote', 'hybrid', 'onsite']),
    summary: localized,
  }),
});

/** One YAML file per project in src/content/projects/. The file name is the URL slug (/projects/<slug>). */
const projects = defineCollection({
  loader: glob({ pattern: '*.yaml', base: './src/content/projects' }),
  schema: z.object({
    sample,
    name: z.string(),
    /** The company it was built at. Leave it out for a side project. */
    company: reference('companies').optional(),
    year: z.number().int(),
    stack: z.array(z.string()).min(1),
    /** Shows the "Open source" badge (side projects with a public repository). */
    openSource: z.boolean().default(false),
    repo: z.url().optional(),
    demo: z.url().optional(),
    summary: localized,
    problem: localized,
    solution: localized,
    result: localized,
  }),
});

export const collections = { companies, projects };
