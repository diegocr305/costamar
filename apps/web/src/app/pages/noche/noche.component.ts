import { DOCUMENT, isPlatformBrowser } from '@angular/common';
import { Component, ElementRef, PLATFORM_ID, afterNextRender, inject, signal, viewChild } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Meta } from '@angular/platform-browser';
import { map } from 'rxjs';
import { BUSINESS } from '@costamar/shared';
import { SeoService } from '../../core/seo.service';
import { usePlainLayout } from '../../core/plain-layout';
import { COMIDA, TRAGOS, type CartaNoche, type Plato } from './noche.data';

/** Carta de la propuesta nocturna (comida o tragos) para los QR de las mesas. Lee `data.tipo` de la ruta. */
@Component({
  selector: 'cm-noche',
  standalone: true,
  imports: [RouterLink],
  templateUrl: './noche.component.html',
  styleUrl: './noche.component.css',
})
export class NocheComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly seo = inject(SeoService);
  private readonly meta = inject(Meta);
  private readonly document = inject(DOCUMENT);
  private readonly isBrowser = isPlatformBrowser(inject(PLATFORM_ID));
  private readonly chips = viewChild<ElementRef<HTMLElement>>('chips');
  protected readonly business = BUSINESS;
  protected readonly activo = signal('');

  protected readonly carta = toSignal(
    this.route.data.pipe(map((d): CartaNoche => (d['tipo'] === 'tragos' ? TRAGOS : COMIDA))),
    { initialValue: COMIDA },
  );

  constructor() {
    usePlainLayout();
    const c = this.carta();
    this.activo.set(c.secciones[0]?.id ?? '');
    const esTragos = c.tipo === 'tragos';
    this.seo.update({
      title: `${esTragos ? 'Tragos' : 'Comida'} de la noche | Costa Mar Barra Cevichera`,
      description: esTragos
        ? 'Carta de tragos de la noche de Costa Mar Barra Cevichera en Quillota.'
        : 'Carta de comida de la noche de Costa Mar Barra Cevichera en Quillota.',
      path: `/noche/${c.tipo}`,
    });
    this.meta.updateTag({ name: 'theme-color', content: '#0C171C' });
    afterNextRender(() => this.observar());
  }

  /** Número completo con puntos de miles, sin signo $ (ej. 14.990). */
  protected fmt(n: number): string {
    return n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  }

  protected conPrecio(p: Plato): boolean {
    return p.precio !== undefined || (p.variantes?.length ?? 0) > 0;
  }

  protected ir(ev: Event, id: string): void {
    ev.preventDefault();
    this.document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  /** Marca la sección visible y mantiene su pestaña a la vista. */
  private observar(): void {
    if (!this.isBrowser || typeof IntersectionObserver === 'undefined') return;
    const obs = new IntersectionObserver(
      (entries) => {
        const visible = entries.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
        if (!visible) return;
        this.activo.set(visible.target.id);
        const barra = this.chips()?.nativeElement;
        const chip = barra?.querySelector<HTMLElement>(`[data-id="${visible.target.id}"]`);
        if (barra && chip) barra.scrollTo({ left: chip.offsetLeft - (barra.clientWidth - chip.offsetWidth) / 2, behavior: 'smooth' });
      },
      { rootMargin: '-30% 0px -60% 0px' },
    );
    this.carta().secciones.forEach((s) => {
      const el = this.document.getElementById(s.id);
      if (el) obs.observe(el);
    });
  }
}
