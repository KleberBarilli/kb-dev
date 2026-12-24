/** A key press meant for the page: no shortcut modifier, nobody handled it, no text being typed. */
export function isPlainKey(event: KeyboardEvent): boolean {
  if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || event.isComposing) return false;
  return !(event.target instanceof Element && event.target.closest('input:not([type=radio]), textarea, select'));
}

/** 1 for the down arrow or S, -1 for the up arrow or W, 0 for anything else. */
export function verticalStep(event: KeyboardEvent): -1 | 0 | 1 {
  const key = event.key.toLowerCase();
  if (key === 'arrowdown' || key === 's') return 1;
  return key === 'arrowup' || key === 'w' ? -1 : 0;
}

/** 1 for the right arrow, -1 for the left arrow, 0 for anything else. */
export function horizontalStep(event: KeyboardEvent): -1 | 0 | 1 {
  if (event.key === 'ArrowRight') return 1;
  return event.key === 'ArrowLeft' ? -1 : 0;
}

/** Same page, whatever the trailing slash, query or hash. */
export function samePage(a: string, b: string): boolean {
  const path = (url: string) => new URL(url, location.href).pathname.replace(/\/+$/, '');
  return path(a) === path(b);
}

export function motionAllowed(): boolean {
  return document.documentElement.dataset.motion === 'full';
}
