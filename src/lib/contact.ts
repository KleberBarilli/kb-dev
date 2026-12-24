import type { ContactMark } from '../data/marks';
import { useTranslations, type Lang } from '../i18n/ui';
import { getProfile, resumeFor } from './content';

export interface ContactLink {
  key: ContactMark | 'resume';
  label: string;
  href: string;
  /** What the contact menu shows beside the label: the address, or why to pick it. */
  note: string;
  /** Opens in a new tab. */
  external: boolean;
  /** Direct ways to talk come first; profiles are places to look at. */
  kind: 'talk' | 'profile';
}

/** The last part of a profile address: "https://github.com/KleberBarilli" -> "KleberBarilli". */
const handle = (url: string) => new URL(url).pathname.split('/').filter(Boolean).at(-1) ?? '';

/** Every contact channel that exists today, in display order. A missing one never shows a dead link. */
export async function contactLinks(lang: Lang): Promise<ContactLink[]> {
  const t = useTranslations(lang);
  const profile = await getProfile();
  const resume = resumeFor(profile, lang);
  const links: ContactLink[] = [];
  const add = (key: ContactLink['key'], kind: ContactLink['kind'], href: string, note: string) =>
    links.push({ key, kind, href, note, label: t(`contact.${key}`), external: !href.startsWith('mailto:') });

  if (profile.whatsapp) {
    const text = encodeURIComponent(t('contact.whatsappText'));
    add('whatsapp', 'talk', `https://wa.me/${profile.whatsapp}?text=${text}`, t('contact.whatsappNote'));
  }
  if (profile.calendly) add('calendly', 'talk', profile.calendly, t('contact.calendlyNote'));
  add('email', 'talk', `mailto:${profile.email}`, profile.email);
  add('linkedin', 'profile', profile.linkedin, `in/${handle(profile.linkedin)}`);
  add('github', 'profile', profile.github, handle(profile.github));
  if (profile.x) add('x', 'profile', profile.x, `@${handle(profile.x)}`);
  if (resume) add('resume', 'profile', resume, 'PDF');
  return links;
}
