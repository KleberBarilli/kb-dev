/**
 * Main menu items, in order. `path` is the English URL slug (R-06), shared by both languages (R-07).
 * Approved by the user: plain labels, no "Quit" item.
 */
export const sections = [
  { key: 'experience', path: 'experience' },
  { key: 'sideProjects', path: 'side-projects' },
  { key: 'about', path: 'about' },
  { key: 'contact', path: 'contact' },
  { key: 'settings', path: 'settings' },
] as const;

export type SectionKey = (typeof sections)[number]['key'];

export function sectionPath(key: SectionKey): string {
  const section = sections.find((s) => s.key === key);
  if (!section) throw new Error(`Unknown section: ${key}`);
  return section.path;
}
