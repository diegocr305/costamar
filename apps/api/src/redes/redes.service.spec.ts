import { BadRequestException, NotFoundException } from '@nestjs/common';
import { RedesService } from './redes.service';
import type { SupabaseService } from '../supabase/supabase.service';

const contenido = {
  id: '2026-12-12', titulo: 'Sábado 12 y Domingo 13',
  dias: [{ fecha: '2026-12-12', dia: 'Sábado', tema: 'Sábado', piezas: [
    { tipo: 'Reel', hora: '11:30', texto: 'Hola', portada: 'a-portada.jpg', archivos: ['a-reel.mp4', 'a-portada.jpg', '../otro.jpg'] },
  ] }],
};

function setup(json: unknown = contenido) {
  const bucket = {
    download: jest.fn().mockResolvedValue(json ? { data: { text: async () => JSON.stringify(json) }, error: null } : { data: null, error: { message: 'x' } }),
    createSignedUrls: jest.fn(async (paths: string[]) => ({ data: paths.map(p => ({ signedUrl: `https://firmado/${p}` })), error: null })),
    list: jest.fn().mockResolvedValue({ data: [{ name: '2026-12-12' }, { name: 'mal/nombre' }], error: null }),
  };
  const service = new RedesService({ client: { storage: { from: () => bucket } } } as unknown as SupabaseService);
  return { bucket, service };
}

describe('contenido de redes', () => {
  it('firma solo archivos con nombre válido de la semana pedida', async () => {
    const { bucket, service } = setup();
    const s = await service.semana('2026-12-12');
    expect(bucket.createSignedUrls).toHaveBeenCalledWith(['semanas/2026-12-12/a-reel.mp4', 'semanas/2026-12-12/a-portada.jpg'], expect.any(Number));
    expect(s.dias[0].piezas[0].archivos.map(a => a.nombre)).toEqual(['a-reel.mp4', 'a-portada.jpg']);
    expect(s.dias[0].piezas[0].archivos[0].video).toBe(true);
  });
  it('rechaza ids con rutas y avisa si no existe', async () => {
    await expect(setup().service.semana('../x')).rejects.toBeInstanceOf(BadRequestException);
    await expect(setup(null).service.semana('2026-12-01')).rejects.toBeInstanceOf(NotFoundException);
  });
  it('lista solo semanas con contenido', async () => {
    expect(await setup().service.semanas()).toEqual([{ id: '2026-12-12', titulo: 'Sábado 12 y Domingo 13' }]);
  });
});
