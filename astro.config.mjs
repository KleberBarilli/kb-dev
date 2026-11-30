// @ts-check
import { defineConfig, fontProviders } from 'astro/config';

/**
 * Saira, chosen by the user. Three widths of the same family, each loaded with
 * only the weights the design uses. Astro downloads the files at build time and
 * serves them from our own domain.
 * @param {string} name
 * @param {string} cssVariable
 * @param {[string, ...string[]]} weights
 */
const saira = (name, cssVariable, weights) => ({
  provider: fontProviders.google(),
  name,
  cssVariable,
  weights,
  styles: /** @type {['normal']} */ (['normal']),
  subsets: /** @type {['latin']} */ (['latin']),
  fallbacks: ['sans-serif'],
});

// https://astro.build/config
export default defineConfig({
  // TODO(domain): set `site` once the domain is chosen. The canonical and
  // hreflang tags in BaseLayout only render when `site` is defined.

  i18n: {
    // English lives at the root, Portuguese under /pt/. Slugs are always English.
    locales: ['en', 'pt'],
    defaultLocale: 'en',
    routing: {
      prefixDefaultLocale: false,
    },
  },

  image: {
    // Project screenshots may be https links (src/content/projects/*.yaml); they are downloaded
    // and optimized at build time like local files.
    remotePatterns: [{ protocol: 'https' }],
  },

  fonts: [
    saira('Saira Condensed', '--font-saira-condensed', ['700']),
    saira('Saira Semi Condensed', '--font-saira-semi-condensed', ['500', '600']),
    saira('Saira', '--font-saira', ['400', '500']),
  ],
});
