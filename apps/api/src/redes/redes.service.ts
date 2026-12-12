import { BadRequestException, Injectable, NotFoundException } from '@nestjs/common';
import { SupabaseService } from '../supabase/supabase.service';

const BUCKET = 'redes';
const FIRMA_SEGUNDOS = 4 * 3600;
const ID_VALIDO = /^[0-9A-Za-z_-]{1,40}$/;
const ARCHIVO_VALIDO = /^[0-9A-Za-z._-]{1,120}$/;

export interface PiezaRedes {
  tipo: string;
  hora: string;
  texto: string;
  portada: string;
  archivos: { nombre: string; url: string; video: boolean }[];
  portadaUrl: string;
}
export interface DiaRedes { fecha: string; dia: string; tema: string; piezas: PiezaRedes[] }
export interface SemanaRedes { id: string; titulo: string; dias: DiaRedes[] }

interface ContenidoJson {
  id: string;
  titulo: string;
  dias: { fecha: string; dia: string; tema: string; piezas: { tipo: string; hora: string; texto: string; portada: string; archivos: string[] }[] }[];
}

/** Contenido de redes generado con tools/redes (semana.py + subir.py), guardado en el bucket privado 'redes'. */
@Injectable()
export class RedesService {
  constructor(private readonly supabase: SupabaseService) {}

  private get bucket() {
    return this.supabase.client.storage.from(BUCKET);
  }

  private async leer(id: string): Promise<ContenidoJson | null> {
    const { data, error } = await this.bucket.download(`semanas/${id}/contenido.json`);
    if (error || !data) return null;
    try {
      return JSON.parse(await data.text()) as ContenidoJson;
    } catch {
      return null;
    }
  }

  async semanas(): Promise<{ id: string; titulo: string }[]> {
    const { data, error } = await this.bucket.list('semanas', { limit: 100, sortBy: { column: 'name', order: 'desc' } });
    if (error) throw new BadRequestException('No pudimos cargar el contenido de redes.');
    const ids = (data ?? []).map(x => x.name).filter(n => ID_VALIDO.test(n)).slice(0, 20);
    const out = await Promise.all(ids.map(async id => ({ id, c: await this.leer(id) })));
    return out.filter(x => x.c).map(x => ({ id: x.id, titulo: x.c!.titulo || x.id }));
  }

  async semana(id: string): Promise<SemanaRedes> {
    if (!ID_VALIDO.test(id)) throw new BadRequestException('Semana no válida.');
    const c = await this.leer(id);
    if (!c) throw new NotFoundException('No encontramos ese contenido.');
    const nombres = new Set<string>();
    for (const d of c.dias) for (const p of d.piezas) for (const a of [...p.archivos, p.portada]) if (ARCHIVO_VALIDO.test(a)) nombres.add(a);
    const lista = [...nombres];
    const { data, error } = await this.bucket.createSignedUrls(lista.map(n => `semanas/${id}/${n}`), FIRMA_SEGUNDOS);
    if (error) throw new BadRequestException('No pudimos preparar las descargas.');
    const url = new Map<string, string>();
    (data ?? []).forEach((x, i) => { if (x.signedUrl) url.set(lista[i], x.signedUrl); });
    return {
      id, titulo: c.titulo,
      dias: c.dias.map(d => ({
        fecha: d.fecha, dia: d.dia, tema: d.tema,
        piezas: d.piezas.map(p => ({
          tipo: p.tipo, hora: p.hora, texto: p.texto, portada: p.portada,
          portadaUrl: url.get(p.portada) ?? '',
          archivos: p.archivos.filter(a => url.has(a)).map(a => ({ nombre: a, url: url.get(a)!, video: a.toLowerCase().endsWith('.mp4') })),
        })),
      })),
    };
  }
}
