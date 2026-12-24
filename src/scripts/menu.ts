import { horizontalStep, isPlainKey, samePage, verticalStep } from './keys';

/**
 * Game controls for the vertical lists marked [data-menu] (R-02): the home menu, Contact and Settings.
 * Each [data-item] is a link, or a Settings line with its options. data-on marks the selected one, which
 * follows the pointer and the focus. Everything also works with Tab, Enter and Space alone.
 */
const menu = document.querySelector<HTMLElement>('[data-menu]');

if (menu) {
  const items = [...menu.querySelectorAll<HTMLElement>('[data-item]')];
  const icons = [...document.querySelectorAll<HTMLElement>('[data-icons] a')];
  const isHome = menu.closest('[data-home]') !== null;

  const options = (item: HTMLElement) => [...item.querySelectorAll<HTMLElement>('input, a')];
  const isChosen = (el: HTMLElement) =>
    el instanceof HTMLInputElement ? el.checked : el.hasAttribute('aria-current');
  /** What takes the focus: the link itself, or the chosen option of a Settings line. */
  const target = (item: HTMLElement) =>
    item instanceof HTMLAnchorElement ? item : (options(item).find(isChosen) ?? item);

  const selected = () => Math.max(0, items.findIndex((item) => item.hasAttribute('data-on')));
  const select = (item: HTMLElement | undefined, focus = false) => {
    if (!item) return;
    for (const other of items) other.toggleAttribute('data-on', other === item);
    if (focus) target(item).focus();
  };

  // Coming back to the menu, the section you came from is selected.
  if (isHome) {
    const from = window.navigation?.activation?.from?.url ?? document.referrer;
    if (from) select(items.find((item) => item instanceof HTMLAnchorElement && samePage(from, item.href)));
  }

  for (const type of ['pointermove', 'focusin']) {
    menu.addEventListener(type, (event) => {
      const item = (event.target as Element).closest<HTMLElement>('[data-item]');
      if (item && !item.hasAttribute('data-on')) select(item);
    });
  }

  document.addEventListener('keydown', (event) => {
    if (!isPlainKey(event)) return;
    const focused = document.activeElement as HTMLElement;
    const inMenu = menu.contains(focused);
    const onPage = focused === document.body || focused.id === 'content';
    const item = items[selected()];
    if (!item) return;

    const down = verticalStep(event);
    if (down) {
      // The first press on an inner screen shows where the selection is; the next ones move it.
      const move = isHome || inMenu;
      select(move ? items[(selected() + down + items.length) % items.length] : item, true);
      event.preventDefault();
      return;
    }

    const side = horizontalStep(event);
    if (side && isHome) {
      const next = icons.indexOf(focused) + side;
      if (next >= 0) icons[Math.min(next, icons.length - 1)]?.focus();
      else if (icons.includes(focused)) target(item).focus();
      event.preventDefault();
      return;
    }

    const choices = item instanceof HTMLAnchorElement ? [] : options(item);
    const choose = (step: number) => {
      const next = choices[(choices.findIndex(isChosen) + step + choices.length) % choices.length];
      next?.focus();
      next?.click();
      event.preventDefault();
    };
    if (choices.length && (inMenu || onPage)) {
      if (side) choose(side);
      else if (event.key === 'Enter' && !(focused instanceof HTMLAnchorElement && !isChosen(focused))) choose(1);
    } else if (event.key === 'Enter' && onPage) {
      item.click();
      event.preventDefault();
    }
  });
}
