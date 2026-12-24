import { getCollection, getEntry, type CollectionEntry } from 'astro:content';
import { htmlLang, useTranslations, type Lang } from '../i18n/ui';

export type Company = CollectionEntry<'companies'>;
export type Project = CollectionEntry<'projects'>;
export type Profile = CollectionEntry<'profile'>['data'];
export type Stage = NonNullable<Project['data']['screens']>['cover'];
export type Picture = Stage['images'][number];

/** The contents of src/content/profile.yaml. */
export async function getProfile(): Promise<Profile> {
  const entry = await getEntry('profile', 'profile');
  if (!entry) throw new Error('src/content/profile.yaml is missing.');
  return entry.data;
}

/** The résumé PDF for a language, or undefined when there is none (every résumé link then stays hidden). */
export function resumeFor(profile: Profile, lang: Lang): string | undefined {
  if (profile.resume === null) return undefined;
  return typeof profile.resume === 'string' ? profile.resume : profile.resume[lang];
}

/** The year a project ended: its only year when `end` is left out, infinity while it is ongoing. */
const projectEnd = (p: Project) => (p.data.end === undefined ? p.data.year : (p.data.end ?? Number.POSITIVE_INFINITY));

const position = (p: Project) => p.data.order ?? Number.MAX_SAFE_INTEGER;

/** The chosen `order` first, then ongoing projects, then by end year and start year, newest first. */
const inOrder = (a: Project, b: Project) =>
  position(a) - position(b) || Number(projectEnd(b) > projectEnd(a)) - Number(projectEnd(b) < projectEnd(a)) || b.data.year - a.data.year;

const endYear = (company: Company) => company.data.end ?? Number.POSITIVE_INFINITY;

/** Companies like a résumé: the current job first, then by end year and start year, newest first. */
export async function getCompanies(): Promise<Company[]> {
  return (await getCollection('companies')).sort(
    (a, b) => (endYear(b) === endYear(a) ? 0 : endYear(b) - endYear(a)) || b.data.start - a.data.start,
  );
}

/** Projects built at one company, in display order. */
export async function getCompanyProjects(companyId: string): Promise<Project[]> {
  return (await getCollection('projects', (p) => p.data.company?.id === companyId)).sort(inOrder);
}

/** Projects not tied to a company, in display order. */
export async function getSideProjects(): Promise<Project[]> {
  return (await getCollection('projects', (p) => !p.data.company)).sort(inOrder);
}

/** The list a project belongs to, in display order: its company's projects, or the side projects. */
export async function getSiblings(project: Project): Promise<Project[]> {
  return project.data.company ? getCompanyProjects(project.data.company.id) : getSideProjects();
}

/** The screenshot for a language: the only one, or the one that matches. */
export function pictureFor(picture: Picture, lang: Lang) {
  return 'en' in picture ? picture[lang] : picture;
}

/** "2022 to today", "2023 to 2025", or "2020" when it started and ended the same year. */
export function companyPeriod({ data: { start, end } }: Company, lang: Lang): string {
  const t = useTranslations(lang);
  if (end === null) return t('time.toToday', { start: String(start) });
  return start === end ? String(start) : t('time.range', { start: String(start), end: String(end) });
}

/** "Since 2025", "2022 to 2024" or "2026". */
export function projectPeriod({ data: { year, end } }: Project, lang: Lang): string {
  const t = useTranslations(lang);
  if (end === null) return t('time.since', { year: String(year) });
  return end === undefined || end === year
    ? String(year)
    : t('time.range', { start: String(year), end: String(end) });
}

/** "iOS, Android and web". British English, because it has no comma before "and". */
export function sentenceList(items: string[], lang: Lang): string {
  return new Intl.ListFormat(lang === 'en' ? 'en-GB' : htmlLang[lang], { type: 'conjunction' }).format(items);
}

/** "iOS, Android and web" for a project, or undefined when its platforms are unknown. */
export function platformsOf(project: Project, lang: Lang): string | undefined {
  const t = useTranslations(lang);
  return project.data.platforms && sentenceList(project.data.platforms.map((p) => t(`platform.${p}`)), lang);
}

/** Where a link goes, as people call it: "revyouapp.com", or "App Store" for an App Store page. */
export function placeOf(url: string): string {
  const host = new URL(url).hostname.replace(/^www\./, '');
  return host === 'apps.apple.com' ? 'App Store' : host;
}

export async function projectPaths() {
  return (await getCollection('projects')).map((project) => ({ params: { slug: project.id }, props: { project } }));
}
