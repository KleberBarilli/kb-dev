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
  'skip.content': 'Skip to content',

  'menu.label': 'Main menu',
  'menu.experience': 'Experience',
  'menu.sideProjects': 'Side projects',
  'menu.about': 'About',
  'menu.contact': 'Contact',
  'menu.settings': 'Settings',

  'back.menu': 'Menu',
  'back.short': 'Back',

  'keys.navigate': 'Navigate',
  'keys.select': 'Select',
  'keys.change': 'Change',
  'keys.back': 'Back',

  'intro.anyKey': 'Any key',
  'intro.skip': 'Skip',
  'intro.tapToSkip': 'Tap to skip',

  'time.since': 'Since {year}',
  'time.toToday': '{start} to today',
  'time.range': '{start} to {end}',
  'workMode.remote': 'remote',
  'workMode.hybrid': 'hybrid',
  'workMode.onsite': 'on site',

  'badge.openSource': 'Open source',

  'experience.description': 'Work experience of Kleber Barilli.',
  'sideProjects.description': 'Side projects by Kleber Barilli.',
  'about.description': 'About Kleber Barilli.',
  'contact.description': 'How to contact Kleber Barilli.',
  'settings.description': 'Language, text size, contrast and easy reading for Kleber Barilli’s portfolio.',

  'project.view': 'View project',
  'project.problem': 'The problem',
  'project.solution': 'What I did',
  'project.result': 'Result',
  'project.part': 'My part',
  'project.decisions': 'Technical decisions',
  'project.madeWith': 'Made with',
  'project.runsOn': 'Runs on {platforms}',
  'project.open': 'Open {place}',
  'project.code': 'View code',
  'project.more': 'More screens',
  'project.previous': 'Previous',
  'project.nextScreen': 'Next',
  'project.next': 'Next project',

  'platform.ios': 'iOS',
  'platform.android': 'Android',
  'platform.web': 'web',
  'platform.windows': 'Windows',
  'platform.telegram': 'Telegram',
  'platform.iphone': 'iPhone',
  'platform.watch': 'Apple Watch',
  'platform.mac': 'Mac',
  'platform.vision': 'Apple Vision',

  'about.companies': 'Where I have worked',
  'about.technologies': 'What I work with',
  'about.interests': 'Outside code',

  'contact.whatsapp': 'WhatsApp',
  'contact.calendly': 'Book a call',
  'contact.email': 'Email',
  'contact.linkedin': 'LinkedIn',
  'contact.github': 'GitHub',
  'contact.x': 'X',
  'contact.resume': 'Résumé',
  'contact.whatsappNote': 'Fastest reply',
  'contact.calendlyNote': 'On Calendly',
  'contact.whatsappText': 'Hi Kleber! I saw your portfolio and would like to talk.',

  'footer.talk': 'Get in touch',
  'footer.profiles': 'Profiles',
  'footer.pages': 'Pages',

  'settings.language': 'Language',
  'settings.languageNote': 'Applies to the whole site.',
  'settings.size': 'Text size',
  'settings.sizeNote': 'Makes text and buttons bigger.',
  'settings.normal': 'Normal',
  'settings.large': 'Large',
  'settings.larger': 'Larger',
  'settings.contrast': 'Contrast',
  'settings.contrastNote': 'Black background and lighter text.',
  'settings.high': 'High',
  'settings.read': 'Easy reading',
  'settings.readNote': 'More room between lines, no capitals and no motion.',
  'settings.off': 'Off',
  'settings.on': 'On',
} as const;

export type UiKey = keyof typeof en;

/** Every visible string, in both languages. The type forces Portuguese to cover every English key. */
export const ui: Record<Lang, Record<UiKey, string>> = {
  en,
  pt: {
    'site.title': 'Kleber Barilli',
    'site.description': 'Portfólio de Kleber Barilli.',
    'skip.content': 'Pular para o conteúdo',

    'menu.label': 'Menu principal',
    'menu.experience': 'Experiência',
    'menu.sideProjects': 'Projetos pessoais',
    'menu.about': 'Sobre',
    'menu.contact': 'Contato',
    'menu.settings': 'Configurações',

    'back.menu': 'Menu',
    'back.short': 'Voltar',

    'keys.navigate': 'Navegar',
    'keys.select': 'Selecionar',
    'keys.change': 'Trocar',
    'keys.back': 'Voltar',

    'intro.anyKey': 'Qualquer tecla',
    'intro.skip': 'Pular',
    'intro.tapToSkip': 'Toque para pular',

    'time.since': 'Desde {year}',
    'time.toToday': '{start} até hoje',
    'time.range': '{start} a {end}',
    'workMode.remote': 'remoto',
    'workMode.hybrid': 'híbrido',
    'workMode.onsite': 'presencial',

    'badge.openSource': 'Open source',

    'experience.description': 'Experiência profissional de Kleber Barilli.',
    'sideProjects.description': 'Projetos pessoais de Kleber Barilli.',
    'about.description': 'Sobre Kleber Barilli.',
    'contact.description': 'Como entrar em contato com Kleber Barilli.',
    'settings.description': 'Idioma, tamanho do texto, contraste e leitura fácil no portfólio de Kleber Barilli.',

    'project.view': 'Ver projeto',
    'project.problem': 'O problema',
    'project.solution': 'O que eu fiz',
    'project.result': 'Resultado',
    'project.part': 'Meu papel',
    'project.decisions': 'Decisões técnicas',
    'project.madeWith': 'Feito com',
    'project.runsOn': 'Roda em {platforms}',
    'project.open': 'Abrir {place}',
    'project.code': 'Ver código',
    'project.more': 'Mais telas',
    'project.previous': 'Anterior',
    'project.nextScreen': 'Próxima',
    'project.next': 'Próximo projeto',

    'platform.ios': 'iOS',
    'platform.android': 'Android',
    'platform.web': 'web',
    'platform.windows': 'Windows',
    'platform.telegram': 'Telegram',
    'platform.iphone': 'iPhone',
    'platform.watch': 'Apple Watch',
    'platform.mac': 'Mac',
    'platform.vision': 'Apple Vision',

    'about.companies': 'Onde já trabalhei',
    'about.technologies': 'Com o que eu trabalho',
    'about.interests': 'Fora do código',

    'contact.whatsapp': 'WhatsApp',
    'contact.calendly': 'Agendar conversa',
    'contact.email': 'E-mail',
    'contact.linkedin': 'LinkedIn',
    'contact.github': 'GitHub',
    'contact.x': 'X',
    'contact.resume': 'Currículo',
    'contact.whatsappNote': 'Resposta mais rápida',
    'contact.calendlyNote': 'Pelo Calendly',
    'contact.whatsappText': 'Oi, Kleber! Vi seu portfólio e queria conversar.',

    'footer.talk': 'Fale comigo',
    'footer.profiles': 'Redes',
    'footer.pages': 'Páginas',

    'settings.language': 'Idioma',
    'settings.languageNote': 'Vale para o site todo.',
    'settings.size': 'Tamanho do texto',
    'settings.sizeNote': 'Aumenta textos e botões.',
    'settings.normal': 'Normal',
    'settings.large': 'Grande',
    'settings.larger': 'Maior',
    'settings.contrast': 'Contraste',
    'settings.contrastNote': 'Fundo preto e textos mais claros.',
    'settings.high': 'Alto',
    'settings.read': 'Leitura fácil',
    'settings.readNote': 'Mais espaço entre as linhas, sem maiúsculas e sem movimento.',
    'settings.off': 'Desligada',
    'settings.on': 'Ligada',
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
