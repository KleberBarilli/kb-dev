import { getCollection, getEntry, type CollectionEntry } from 'astro:content';
import type { Lang } from '../i18n/ui';

export type Company = CollectionEntry<'companies'>;
export type Project = CollectionEntry<'projects'>;
export type Profile = CollectionEntry<'profile'>['data'];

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

const byYearDesc = (a: Project, b: Project) => b.data.year - a.data.year;

/** Companies, newest first. */
export async function getCompanies(): Promise<Company[]> {
  return (await getCollection('companies')).sort((a, b) => b.data.start - a.data.start);
}

/** Projects built at one company, newest first. */
export async function getCompanyProjects(companyId: string): Promise<Project[]> {
  return (await getCollection('projects', (p) => p.data.company?.id === companyId)).sort(byYearDesc);
}

/** Projects not tied to a company, newest first. */
export async function getSideProjects(): Promise<Project[]> {
  return (await getCollection('projects', (p) => !p.data.company)).sort(byYearDesc);
}

/** The list a project belongs to, in display order: its company's projects, or the side projects. */
export async function getSiblings(project: Project): Promise<Project[]> {
  return project.data.company ? getCompanyProjects(project.data.company.id) : getSideProjects();
}

/** "2024 – now", "2021 – 2024". */
export function formatPeriod(start: number, end: number | null, now: string): string {
  return `${start} – ${end ?? now}`;
}

/** Host shown next to an external link: "https://github.com/x/y" -> "github.com". */
export function hostOf(url: string): string {
  return new URL(url).hostname.replace(/^www\./, '');
}

/** URL as people read it: "https://www.linkedin.com/in/x" -> "linkedin.com/in/x". */
export function displayUrl(url: string): string {
  return url.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '');
}

export async function companyPaths() {
  return (await getCompanies()).map((company) => ({ params: { company: company.id }, props: { company } }));
}

export async function projectPaths() {
  return (await getCollection('projects')).map((project) => ({ params: { slug: project.id }, props: { project } }));
}
