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
  'hint.open': 'Open',

  'intro.anyKey': 'Any key',
  'intro.skip': 'Skip',
  'intro.tapToSkip': 'Tap to skip',

  'section.actions': 'Actions',

  'action.backTo': 'Back to {name}',
  'action.backToExperience': 'Back to experience',
  'action.backToSideProjects': 'Back to side projects',
  'action.viewCode': 'View code',
  'action.liveDemo': 'Live demo',
  'action.nextProject': 'Next project',
  'action.downloadResume': 'Download résumé',

  'time.now': 'now',
  'workMode.remote': 'Remote',
  'workMode.hybrid': 'Hybrid',
  'workMode.onsite': 'On site',

  'badge.openSource': 'Open source',

  'experience.description': 'Work experience of Kleber Barilli.',
  'experience.projects': 'Projects',
  'sideProjects.description': 'Side projects by Kleber Barilli.',
  'about.description': 'About Kleber Barilli.',
  'contact.description': 'How to contact Kleber Barilli.',
  'settings.description': 'Language settings for Kleber Barilli’s portfolio.',
  'settings.language': 'Language',

  'project.problem': 'The problem',
  'project.solution': 'What I did',
  'project.result': 'Result',
  'project.stack': 'Stack',
  'project.runsOn': 'Runs on',
  'project.links': 'Links',
  'project.part': 'My part',
  'project.decisions': 'Technical decisions',

  'platform.ios': 'iOS',
  'platform.android': 'Android',
  'platform.web': 'Web',
  'platform.windows': 'Windows',
  'platform.telegram': 'Telegram',
  'platform.iphone': 'iPhone',
  'platform.watch': 'Apple Watch',
  'platform.mac': 'Mac',
  'platform.vision': 'Apple Vision',

  'about.skills': 'Technologies',
  'about.career': 'Experience',

  'contact.email': 'Email',
  'contact.linkedin': 'LinkedIn',
  'contact.github': 'GitHub',
  'contact.x': 'X (formerly Twitter)',
  'contact.xShort': 'X',
  'contact.resume': 'Résumé',
  'contact.emailNote': 'Best for job opportunities.',
  'contact.linkedinNote': 'Career history and recommendations.',
  'contact.githubNote': 'Open source work and side projects.',
  'contact.xNote': 'Posts and updates.',
  'contact.resumeNote': 'One page, ready to print or forward.',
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
    'hint.open': 'Abrir',

    'intro.anyKey': 'Qualquer tecla',
    'intro.skip': 'Pular',
    'intro.tapToSkip': 'Toque para pular',

    'section.actions': 'Ações',

    'action.backTo': 'Voltar para {name}',
    'action.backToExperience': 'Voltar para experiência',
    'action.backToSideProjects': 'Voltar para projetos pessoais',
    'action.viewCode': 'Ver código',
    'action.liveDemo': 'Ver demo',
    'action.nextProject': 'Próximo projeto',
    'action.downloadResume': 'Baixar currículo',

    'time.now': 'atual',
    'workMode.remote': 'Remoto',
    'workMode.hybrid': 'Híbrido',
    'workMode.onsite': 'Presencial',

    'badge.openSource': 'Open source',

    'experience.description': 'Experiência profissional de Kleber Barilli.',
    'experience.projects': 'Projetos',
    'sideProjects.description': 'Projetos pessoais de Kleber Barilli.',
    'about.description': 'Sobre Kleber Barilli.',
    'contact.description': 'Como entrar em contato com Kleber Barilli.',
    'settings.description': 'Configurações de idioma do portfólio de Kleber Barilli.',
    'settings.language': 'Idioma',

    'project.problem': 'O problema',
    'project.solution': 'O que eu fiz',
    'project.result': 'Resultado',
    'project.stack': 'Stack',
    'project.runsOn': 'Onde roda',
    'project.links': 'Links',
    'project.part': 'Meu papel',
    'project.decisions': 'Decisões técnicas',

    'platform.ios': 'iOS',
    'platform.android': 'Android',
    'platform.web': 'Web',
    'platform.windows': 'Windows',
    'platform.telegram': 'Telegram',
    'platform.iphone': 'iPhone',
    'platform.watch': 'Apple Watch',
    'platform.mac': 'Mac',
    'platform.vision': 'Apple Vision',

    'about.skills': 'Tecnologias',
    'about.career': 'Experiência',

    'contact.email': 'E-mail',
    'contact.linkedin': 'LinkedIn',
    'contact.github': 'GitHub',
    'contact.x': 'X (antigo Twitter)',
    'contact.xShort': 'X',
    'contact.resume': 'Currículo',
    'contact.emailNote': 'O melhor canal para oportunidades de trabalho.',
    'contact.linkedinNote': 'Histórico profissional e recomendações.',
    'contact.githubNote': 'Trabalhos open source e projetos pessoais.',
    'contact.xNote': 'Posts e novidades.',
    'contact.resumeNote': 'Uma página, pronta para imprimir ou encaminhar.',
  },
};

export function toLang(value: string | undefined): Lang {
  return value !== undefined && value in languages ? (value as Lang) : defaultLang;
}

export function useTranslations(lang: Lang) {
  return (key: UiKey, values: Record<string, string> = {}) =>
    ui[lang][key].replace(/\{(\w+)\}/g, (match, name: string) => values[name] ?? match);
}

/** "/pt/projects/x/" -> "projects/x/", "/projects/x/" -> "projects/x/". */
export function pathWithoutLocale(pathname: string): string {
  const parts = pathname.split('/').filter(Boolean);
  if (parts[0] !== undefined && parts[0] !== defaultLang && parts[0] in languages) parts.shift();
  const path = parts.join('/');
  return path && pathname.endsWith('/') ? `${path}/` : path;
}
