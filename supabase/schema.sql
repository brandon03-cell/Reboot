-- =====================================================================
--  Reboot · Esquema de base de datos para Supabase
--  Cómo usarlo: Supabase > SQL Editor > New query > pega todo > Run.
--  Se puede ejecutar más de una vez sin romper nada.
-- =====================================================================

create extension if not exists pgcrypto;

-- Fases por las que pasa un equipo (en el mismo orden que la web)
do $$ begin
  create type estado_pedido as enum (
    'solicitado',   -- el cliente ha pedido la recogida
    'recogido',     -- el equipo va camino del taller
    'diagnostico',  -- en boxes: revisión y presupuesto final
    'quirofano',    -- cambio de piezas y limpieza
    'instalando',   -- instalando Linux
    'trasplante',   -- pasando fotos, archivos y marcadores
    'pruebas',      -- pruebas de estrés y control de calidad
    'enviado',      -- de vuelta a casa
    'entregado'     -- ¡resucitado!
  );
exception when duplicate_object then null; end $$;

-- Código de seguimiento corto y fácil de dictar por teléfono (sin 0/O ni 1/I)
create or replace function generar_codigo() returns text
language plpgsql as $$
declare
  alfabeto text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  resultado text := 'RB-';
begin
  for i in 1..5 loop
    resultado := resultado || substr(alfabeto, 1 + floor(random() * length(alfabeto))::int, 1);
  end loop;
  return resultado;
end $$;

create table if not exists pedidos (
  id uuid primary key default gen_random_uuid(),
  codigo text unique not null default generar_codigo(),
  created_at timestamptz not null default now(),
  -- cliente
  nombre text not null check (char_length(nombre) between 2 and 120),
  email text not null check (email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  telefono text not null check (char_length(telefono) between 9 and 20),
  direccion text not null check (char_length(direccion) between 5 and 200),
  cp text not null check (cp ~ '^[0-9]{5}$'),
  municipio text,
  -- logística
  metodo text not null check (metodo in ('local', 'mensajeria', 'taller', 'consultar')),
  fecha_preferida date,
  franja text check (franja in ('manana', 'tarde')),
  -- equipo
  tipo_equipo text not null,
  marca_modelo text,
  sintomas text[] not null default '{}',
  opciones text[] not null default '{}',
  presupuesto_estimado numeric(8, 2),
  notas text check (char_length(notas) <= 1000),
  estado estado_pedido not null default 'solicitado'
);

create table if not exists pedido_eventos (
  id bigint generated always as identity primary key,
  pedido_id uuid not null references pedidos(id) on delete cascade,
  estado estado_pedido not null,
  nota text,
  created_at timestamptz not null default now()
);

create table if not exists mensajes (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  nombre text not null check (char_length(nombre) between 2 and 120),
  email text not null check (email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
  tipo text not null default 'particular' check (tipo in ('particular', 'empresa', 'taller', 'reacondicionado', 'otro')),
  mensaje text not null check (char_length(mensaje) between 5 and 3000)
);

-- Cada cambio de estado deja una línea en el historial (lo que ve el cliente en "Seguimiento")
create or replace function registrar_evento() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if tg_op = 'INSERT' or new.estado is distinct from old.estado then
    insert into pedido_eventos (pedido_id, estado) values (new.id, new.estado);
  end if;
  return new;
end $$;

drop trigger if exists trg_evento on pedidos;
create trigger trg_evento after insert or update of estado on pedidos
  for each row execute function registrar_evento();

-- ---------------------------------------------------------------------
-- Seguridad: nadie puede leer las tablas desde la web. Solo se puede
-- crear pedidos y consultar el TUYO con código + email (funciones de abajo).
-- ---------------------------------------------------------------------
alter table pedidos enable row level security;
alter table pedido_eventos enable row level security;
alter table mensajes enable row level security;

drop policy if exists "cualquiera puede escribir" on mensajes;
create policy "cualquiera puede escribir" on mensajes for insert to anon, authenticated with check (true);

create or replace function crear_pedido(datos jsonb) returns text
language plpgsql security definer set search_path = public as $$
declare
  nuevo text;
begin
  insert into pedidos (nombre, email, telefono, direccion, cp, municipio, metodo, fecha_preferida, franja,
                       tipo_equipo, marca_modelo, sintomas, opciones, presupuesto_estimado, notas)
  values (
    trim(datos->>'nombre'), lower(trim(datos->>'email')), trim(datos->>'telefono'), trim(datos->>'direccion'),
    datos->>'cp', datos->>'municipio', datos->>'metodo', nullif(datos->>'fecha_preferida', '')::date,
    nullif(datos->>'franja', ''), datos->>'tipo_equipo', datos->>'marca_modelo',
    coalesce(array(select jsonb_array_elements_text(datos->'sintomas')), '{}'),
    coalesce(array(select jsonb_array_elements_text(datos->'opciones')), '{}'),
    (datos->>'presupuesto_estimado')::numeric, datos->>'notas'
  )
  returning codigo into nuevo;
  return nuevo;
end $$;

create or replace function seguimiento(p_codigo text, p_email text) returns jsonb
language sql security definer set search_path = public stable as $$
  select jsonb_build_object(
    'codigo', p.codigo,
    'nombre', split_part(p.nombre, ' ', 1),
    'estado', p.estado,
    'metodo', p.metodo,
    'tipo_equipo', p.tipo_equipo,
    'marca_modelo', p.marca_modelo,
    'created_at', p.created_at,
    'eventos', coalesce((
      select jsonb_agg(jsonb_build_object('estado', e.estado, 'nota', e.nota, 'fecha', e.created_at) order by e.created_at)
      from pedido_eventos e where e.pedido_id = p.id
    ), '[]'::jsonb)
  )
  from pedidos p
  where p.codigo = upper(trim(p_codigo)) and p.email = lower(trim(p_email));
$$;

revoke all on function crear_pedido(jsonb) from public;
revoke all on function seguimiento(text, text) from public;
grant execute on function crear_pedido(jsonb) to anon, authenticated;
grant execute on function seguimiento(text, text) to anon, authenticated;
