export const languages = {
  en: 'English',
  pt: 'Português',
} as const;

export type Lang = keyof typeof languages;

export const defaultLang: Lang = 'en';

/** BCP 47 tag used in <html lang> and hreflang. */
export const htmlLang: Record<Lang, string> = {
  en: 'en',
  pt: 'pt-BR',
};

const en = {
  'site.title': 'Kleber Barilli',
  'site.description': 'Portfolio of Kleber Barilli.',

  'menu.label': 'Main menu',
  'menu.experience': 'Experience',
  'menu.sideProjects': 'Side projects',
  'menu.about': 'About',
  'menu.contact': 'Contact',
  'menu.settings': 'Settings',
  'menu.back': 'Back to menu',

  'keys.navigate': 'Navigate',
  'keys.select': 'Select',
  'keys.back': 'Back',

  'section.actions': 'Actions',
  'section.placeholder': 'This section is under construction.',

  'experience.description': 'Work experience of Kleber Barilli.',
  'sideProjects.description': 'Side projects by Kleber Barilli.',
  'about.description': 'About Kleber Barilli.',
  'contact.description': 'How to contact Kleber Barilli.',
  'settings.description': 'Language settings for Kleber Barilli’s portfolio.',
  'settings.language': 'Language',
} as const;

export type UiKey = keyof typeof en;

/** Every visible string, in both languages. The type forces Portuguese to cover every English key. */
export const ui: Record<Lang, Record<UiKey, string>> = {
  en,
  pt: {
    'site.title': 'Kleber Barilli',
    'site.description': 'Portfólio de Kleber Barilli.',

    'menu.label': 'Menu principal',
    'menu.experience': 'Experiência',
    'menu.sideProjects': 'Projetos pessoais',
    'menu.about': 'Sobre',
    'menu.contact': 'Contato',
    'menu.settings': 'Configurações',
    'menu.back': 'Voltar ao menu',

    'keys.navigate': 'Navegar',
    'keys.select': 'Selecionar',
    'keys.back': 'Voltar',

    'section.actions': 'Ações',
    'section.placeholder': 'Esta seção está em construção.',

    'experience.description': 'Experiência profissional de Kleber Barilli.',
    'sideProjects.description': 'Projetos pessoais de Kleber Barilli.',
    'about.description': 'Sobre Kleber Barilli.',
    'contact.description': 'Como entrar em contato com Kleber Barilli.',
    'settings.description': 'Configurações de idioma do portfólio de Kleber Barilli.',
    'settings.language': 'Idioma',
  },
};

export function toLang(value: string | undefined): Lang {
  return value !== undefined && value in languages ? (value as Lang) : defaultLang;
}

export function useTranslations(lang: Lang) {
  return (key: UiKey) => ui[lang][key];
}

/** "/pt/projects/x/" -> "projects/x/", "/projects/x/" -> "projects/x/". */
export function pathWithoutLocale(pathname: string): string {
  const parts = pathname.split('/').filter(Boolean);
  if (parts[0] !== undefined && parts[0] !== defaultLang && parts[0] in languages) parts.shift();
  const path = parts.join('/');
  return path && pathname.endsWith('/') ? `${path}/` : path;
}
