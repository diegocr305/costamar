-- Bucket privado para el contenido de redes sociales (posts, historias, reels y textos por semana).
-- Solo el backend (service_role) lee y escribe; el panel admin entrega URLs firmadas temporales.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('redes', 'redes', false, 52428800,
        array['image/jpeg', 'image/png', 'video/mp4', 'application/json', 'text/plain'])
on conflict (id) do update
  set public = false,
      file_size_limit = excluded.file_size_limit,
      allowed_mime_types = excluded.allowed_mime_types;
