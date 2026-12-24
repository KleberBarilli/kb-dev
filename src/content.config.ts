import { existsSync } from 'node:fs';
import { defineCollection, reference } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
import { technologies } from './data/marks';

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

/** One YAML file per company in src/content/companies/. The file name is its anchor (/experience#<company>). */
const companies = defineCollection({
  loader: glob({ pattern: '*.yaml', base: './src/content/companies' }),
  schema: ({ image }) =>
    z.object({
      sample,
      name: z.string(),
      /**
       * For the moving row on About. `height` in rem, so every logo looks the same size there.
       * A company without a logo is written out.
       */
      logo: z.object({ src: image(), height: z.number() }).optional(),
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
  schema: ({ image }) => {
    /** A screenshot next to the YAML ("./images/<slug>-web.webp"), or one per language when the product has both. */
    const picture = z.union([image(), z.object({ en: image(), pt: image() })]);
    /** One to three screenshots shown together. Tall ones get a phone frame, wide ones a browser frame. */
    const stage = z.object({ images: z.array(picture).min(1).max(3), alt: localized });

    return z.object({
      sample,
      name: z.string(),
      /** The company it was built at. Leave it out for a side project. */
      company: reference('companies').optional(),
      /** The year it started (or the only year, when `end` is left out). */
      year: z.number().int(),
      /** Leave it out for a one-year project; null while it is still worked on; a year for a range. */
      end: z.number().int().nullable().optional(),
      /** Position in its list, chosen by the user. Without one it comes after, newest first. */
      order: z.number().int().optional(),
      /** Leave it out until it is known; the screens then skip it. */
      stack: z.array(z.string()).min(1).optional(),
      /** Shows the "Open source" badge (side projects with a public repository). */
      openSource: z.boolean().default(false),
      repo: z.url().optional(),
      demo: z.url().optional(),
      /** Where it runs today, in display order. Only shipped platforms. Leave it out when unknown. */
      platforms: z.array(z.enum(platformKeys)).min(1).optional(),
      /**
       * Screens of the product, all optimized at build time. `cover` is on the lists and tops the project page,
       * `story` sits beside the problem, the solution and the result, and `more` is the row at the end.
       */
      screens: z
        .object({
          cover: stage,
          story: z.tuple([stage, stage, stage]).optional(),
          more: z.array(z.object({ src: picture, alt: localized })).min(1).optional(),
        })
        .optional(),
      /** Shown in place of the cover while there is no screenshot. */
      logo: image().optional(),
      summary: localized,
      problem: localized,
      solution: localized,
      result: localized,
      /** Optional "My part": one or two sentences on what Kleber did and with whom. */
      part: localized.optional(),
      /** Optional "Technical decisions": two to four, each with its reason. */
      decisions: z.array(localized).min(1).optional(),
    });
  },
});

/** The single file src/content/profile.yaml: bio, technologies, contact links and résumé. */
const profile = defineCollection({
  loader: glob({ pattern: 'profile.yaml', base: './src/content' }),
  schema: ({ image }) =>
    z.object({
      sample,
      name: z.string(),
      /** One entry per paragraph. */
      bio: z.array(localized).min(1),
      /** Optional portrait for About (4:5), next to the YAML ("./images/photo.jpg"). */
      photo: z.object({ src: image(), alt: localized }).optional(),
      /** Optional "Outside code" section on About. */
      interests: z.array(z.object({ title: localized, text: localized, image: image() })).min(1).optional(),
      /** The moving row of technology logos on About, in the order chosen. */
      technologies: z.array(z.enum(technologies)).min(1).optional(),
      /** Country code, area code and number, digits only. null hides every WhatsApp link. */
      whatsapp: z.string().regex(/^\d{10,15}$/).nullable(),
      /** The booking page. null hides every "Book a call" link. */
      calendly: z.url().nullable(),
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
