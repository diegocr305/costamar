import { DOCUMENT } from '@angular/common';
import { DestroyRef, inject } from '@angular/core';

/**
 * Oculta la cabecera y el pie del sitio mientras la página está activa (cartas de QR y /mesa).
 * Usa una clase en <body> (ver styles.css): funciona igual en SSR y no afecta la hidratación.
 */
export function usePlainLayout(): void {
  const body = inject(DOCUMENT).body;
  body.classList.add('cm-plain');
  inject(DestroyRef).onDestroy(() => body.classList.remove('cm-plain'));
}
