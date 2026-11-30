import type { Lang } from '../i18n/ui';

type Localized = Record<Lang, string>;

export interface Profile {
  /** Placeholder content: replace every field before the first deploy. */
  sample: boolean;
  name: string;
  bio: Localized;
  /** Short facts on the About screen, in display order. */
  facts: { label: Localized; value: Localized }[];
  email: string;
  linkedin: string;
  github: string;
  /** Path of the résumé PDF under public/ (e.g. "/resume.pdf"). null hides every résumé link. */
  resume: string | null;
}

export const profile: Profile = {
  sample: true,
  name: 'Kleber Barilli',
  bio: {
    en: 'Two or three sentences about who you are, what you build and what you are looking for next. Written by you; this is a placeholder.',
    pt: 'Duas ou três frases sobre quem você é, o que você constrói e o que procura agora. Escritas por você; isto é um texto provisório.',
  },
  facts: [
    { label: { en: 'Based in', pt: 'Mora em' }, value: { en: 'City, Brazil', pt: 'Cidade, Brasil' } },
    { label: { en: 'Languages', pt: 'Idiomas' }, value: { en: 'Portuguese, English', pt: 'Português, inglês' } },
    { label: { en: 'Focus', pt: 'Foco' }, value: { en: 'Back-end, APIs, performance', pt: 'Back-end, APIs, performance' } },
    { label: { en: 'Open to', pt: 'Aberto a' }, value: { en: 'Remote or hybrid roles', pt: 'Vagas remotas ou híbridas' } },
  ],
  email: 'you@example.com',
  linkedin: 'https://www.linkedin.com/in/your-profile',
  github: 'https://github.com/your-user',
  resume: null,
};
