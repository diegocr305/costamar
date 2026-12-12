import { HttpClient } from '@angular/common/http';
import { Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { firstValueFrom } from 'rxjs';
import { environment } from '../../../environments/environment';

export interface ArchivoRedes { nombre: string; url: string; video: boolean }
export interface PiezaRedes { tipo: string; hora: string; texto: string; portada: string; portadaUrl: string; archivos: ArchivoRedes[] }
export interface DiaRedes { fecha: string; dia: string; tema: string; piezas: PiezaRedes[] }
export interface SemanaRedes { id: string; titulo: string; dias: DiaRedes[] }

/** Contenido listo para Instagram y Facebook: ver, copiar texto y descargar (tambien desde el celular). */
@Component({
  selector: 'cm-redes', standalone: true, imports: [FormsModule],
  templateUrl: './redes.component.html', styleUrl: './redes.component.css',
})
export class RedesComponent implements OnInit {
  private readonly http = inject(HttpClient);
  private readonly base = `${environment.apiUrl}/redes/semanas`;
  protected readonly semanas = signal<{ id: string; titulo: string }[]>([]);
  protected readonly semana = signal<SemanaRedes | null>(null);
  protected readonly loading = signal(false);
  protected readonly error = signal('');
  protected readonly copiado = signal('');
  protected readonly hechos = signal<Record<string, true>>({});
  protected seleccion = '';

  async ngOnInit(): Promise<void> {
    this.loading.set(true);
    try {
      const lista = await firstValueFrom(this.http.get<{ id: string; titulo: string }[]>(this.base));
      this.semanas.set(lista);
      const hoy = new Date().toISOString().slice(0, 10);
      // la semana mas reciente que ya empezo; si no, la primera de la lista
      const actual = [...lista].sort((a, b) => a.id.localeCompare(b.id)).filter(s => s.id <= hoy).pop() ?? lista[0];
      if (actual) { this.seleccion = actual.id; await this.cargar(); }
    } catch { this.error.set('No pudimos cargar el contenido de redes.'); }
    finally { this.loading.set(false); }
  }

  protected async cargar(): Promise<void> {
    if (!this.seleccion) return;
    this.loading.set(true); this.error.set('');
    try {
      this.semana.set(await firstValueFrom(this.http.get<SemanaRedes>(`${this.base}/${encodeURIComponent(this.seleccion)}`)));
      this.hechos.set(JSON.parse(localStorage.getItem(this.claveHechos()) ?? '{}'));
    } catch { this.error.set('No pudimos cargar esta semana. Inténtalo de nuevo.'); }
    finally { this.loading.set(false); }
  }

  protected async copiar(p: PiezaRedes, id: string): Promise<void> {
    try {
      await navigator.clipboard.writeText(p.texto);
    } catch {
      const t = document.createElement('textarea');
      t.value = p.texto; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove();
    }
    this.copiado.set(id);
    setTimeout(() => this.copiado.set(''), 1800);
  }

  /** URL firmada que fuerza la descarga con el nombre del archivo. */
  protected descarga(a: ArchivoRedes): string {
    return `${a.url}${a.url.includes('?') ? '&' : '?'}download=${encodeURIComponent(a.nombre)}`;
  }

  protected descargarTodo(p: PiezaRedes): void {
    p.archivos.forEach((a, i) => setTimeout(() => {
      const link = document.createElement('a');
      link.href = this.descarga(a); link.download = a.nombre; document.body.appendChild(link); link.click(); link.remove();
    }, i * 700));
  }

  private claveHechos(): string { return `cm-redes-${this.seleccion}`; }
  protected marcar(id: string): void {
    const h = { ...this.hechos() };
    if (h[id]) delete h[id]; else h[id] = true;
    this.hechos.set(h);
    localStorage.setItem(this.claveHechos(), JSON.stringify(h));
  }
  protected fecha(iso: string): string {
    const [y, m, d] = iso.split('-').map(Number);
    return new Intl.DateTimeFormat('es-CL', { day: 'numeric', month: 'long' }).format(new Date(y, m - 1, d));
  }
}
