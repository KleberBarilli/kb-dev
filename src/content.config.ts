import { existsSync } from 'node:fs';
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

/** Platforms a project can run on. Labels live in src/i18n/ui.ts (`platform.<key>`), glyphs in Platforms.astro. */
const platformKeys = ['ios', 'android', 'web', 'windows', 'telegram', 'iphone', 'watch', 'mac', 'vision'] as const;

/** A file in public/, referenced from the site root ("/resume.pdf"). The build fails if it is missing. */
const publicFile = z
  .string()
  .startsWith('/')
  .refine((path) => existsSync(`public${path}`), { message: 'File not found in public/. Add it or remove the field.' });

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
    /** Leave it out when unknown; the screens then skip it. */
    workMode: z.enum(['remote', 'hybrid', 'onsite']).optional(),
    summary: localized,
  }),
});

/** One YAML file per project in src/content/projects/. The file name is the URL slug (/projects/<slug>). */
const projects = defineCollection({
  loader: glob({ pattern: '*.yaml', base: './src/content/projects' }),
  schema: ({ image }) =>
    z.object({
      sample,
      name: z.string(),
      /** The company it was built at. Leave it out for a side project. */
      company: reference('companies').optional(),
      /** The year it started (or the only year, when `end` is left out). */
      year: z.number().int(),
      /** Leave it out for a one-year project; null while it is still worked on; a year for a range. */
      end: z.number().int().nullable().optional(),
      /** Leave it out until it is known; the screens then skip it. */
      stack: z.array(z.string()).min(1).optional(),
      /** Shows the "Open source" badge (side projects with a public repository). */
      openSource: z.boolean().default(false),
      repo: z.url().optional(),
      demo: z.url().optional(),
      /** Where it runs today, in display order. Only shipped platforms. Leave it out when unknown. */
      platforms: z.array(z.enum(platformKeys)).min(1).optional(),
      /**
       * Screenshot. `src` is a file next to the YAML ("./images/<slug>.png", preferred) or an https URL.
       * Both are downloaded and optimized at build time. `alt` describes the image in both languages.
       * `caption` (optional) says what it shows, under the picture on the project page.
       * `tone: light` veils a bright screenshot so it does not outshine the menu.
       */
      cover: z
        .object({
          src: z.union([z.url(), image()]),
          alt: localized,
          caption: localized.optional(),
          tone: z.enum(['light', 'dark']).optional(),
        })
        .optional(),
      summary: localized,
      problem: localized,
      solution: localized,
      result: localized,
      /** Optional "My part": one or two sentences on what Kleber did and with whom. */
      part: localized.optional(),
      /** Optional "Technical decisions": two to four, each with its reason. */
      decisions: z.array(localized).min(1).optional(),
    }),
});

/** The single file src/content/profile.yaml: bio, facts, contact links and résumé. */
const profile = defineCollection({
  loader: glob({ pattern: 'profile.yaml', base: './src/content' }),
  schema: ({ image }) =>
    z.object({
      sample,
      name: z.string(),
      /** Optional one-line title under the name on About. */
      headline: localized.optional(),
      bio: localized,
      /** Optional photo for the About screen, next to the YAML ("./images/photo.jpg"). */
      photo: z.object({ src: image(), alt: localized }).optional(),
      /** Short facts on the About screen, in display order. */
      facts: z.array(z.object({ label: localized, value: localized })),
      /** Optional main technologies for About, in the order chosen (names, not translated). */
      skills: z.array(z.string()).min(1).optional(),
      email: z.email(),
      linkedin: z.url(),
      github: z.url(),
      /** Optional X (Twitter) profile. */
      x: z.url().optional(),
      /**
       * Résumé PDF in public/: one path for both languages, or one per language.
       * null hides every résumé link.
       */
      resume: z.union([publicFile, z.object({ en: publicFile, pt: publicFile })]).nullable(),
    }),
});

export const collections = { companies, projects, profile };
