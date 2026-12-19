import { Component, afterNextRender, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { SeoService } from '../../core/seo.service';
import { usePlainLayout } from '../../core/plain-layout';
import { CARTAS_MESA } from './noche.data';

/** QR "de mesa": elige la carta. Durante el día destaca la carta general (barcos, menú); desde las 19:00, la noche. */
@Component({
  selector: 'cm-mesa',
  standalone: true,
  imports: [RouterLink],
  template: `
    <div class="m">
      <img src="assets/brand/costamar-logo.png" alt="Costa Mar Barra Cevichera" width="96" height="96" />
      <h1>Bienvenido a <em>Costa Mar</em></h1>
      <p class="m-sub">Elige tu carta</p>
      <nav class="m-list" aria-label="Cartas">
        @for (c of cartas; track c.id) {
          <a [routerLink]="c.ruta" [class.ahora]="(ahora() === 'dia') === (c.id === 'dia') && ahora() !== ''">
            <span class="m-t">{{ c.titulo }}</span>
            <span class="m-s">{{ c.sub }}</span>
            @if ((ahora() === 'dia') === (c.id === 'dia') && ahora() !== '') { <span class="m-b">Ahora</span> }
          </a>
        }
      </nav>
      <p class="m-foot">Av. Rafael Ariztía 220, Quillota<br />Valores en pesos chilenos (CLP), IVA incluido.</p>
    </div>
  `,
  styles: [`
    :host { display: block; }
    .m { min-height: 100vh; padding: 2rem 1.1rem 2.5rem; text-align: center; color: #f7f4ee; font-family: var(--cm-font-body);
      background: radial-gradient(120% 50% at 50% 0%, #17323d 0%, #0c171c 60%) no-repeat, #0c171c; }
    img { display: block; margin: 0 auto 1rem; }
    h1 { color: #f7f4ee; margin: 0; font-family: var(--cm-font-head); font-weight: 400; font-size: clamp(1.9rem, 8vw, 2.6rem); line-height: 1.1; }
    h1 em { display: block; font-style: italic; color: #f2a541; }
    .m-sub { margin: .7rem 0 1.4rem; color: #a9bdc2; letter-spacing: .14em; text-transform: uppercase; font-size: .76rem; }
    .m-list { display: grid; gap: .8rem; max-width: 460px; margin: 0 auto; }
    a { position: relative; display: grid; gap: .2rem; padding: 1.1rem 1rem; min-height: 72px; text-align: left; text-decoration: none; color: inherit;
      border-radius: 18px; background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1); }
    a.ahora { border-color: rgba(242,165,65,.55); background: linear-gradient(180deg, rgba(242,165,65,.14), rgba(255,255,255,.05)); }
    .m-t { font-family: var(--cm-font-head); font-size: 1.3rem; }
    .m-s { color: #a9bdc2; font-size: .9rem; }
    .m-b { position: absolute; top: .8rem; right: .9rem; font-size: .66rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase;
      color: #172e38; background: #f2a541; padding: .14rem .55rem; border-radius: 999px; }
    .m-foot { margin: 1.8rem 0 0; color: #a9bdc2; font-size: .82rem; }
  `],
})
export class MesaComponent {
  protected readonly cartas = CARTAS_MESA;
  /** Carta destacada según la hora de Chile; se calcula en el navegador (en el servidor no se destaca ninguna). */
  protected readonly ahora = signal('');

  constructor() {
    usePlainLayout();
    inject(SeoService).update({
      title: 'Elige tu carta | Costa Mar Barra Cevichera',
      description: 'Carta del día y propuesta nocturna de Costa Mar Barra Cevichera en Quillota.',
      path: '/mesa',
    });
    afterNextRender(() => {
      const hora = Number(new Intl.DateTimeFormat('es-CL', { hour: '2-digit', hourCycle: 'h23', timeZone: 'America/Santiago' }).format(new Date()));
      this.ahora.set(hora >= 19 || hora < 4 ? 'noche' : 'dia');
    });
  }
}
