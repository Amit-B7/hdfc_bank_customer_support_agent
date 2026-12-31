-- Run once in Supabase: SQL Editor
create extension if not exists vector with schema extensions;

create table if not exists public.hdfc_chunks (
  chunk_id      text primary key,
  doc_id        text not null,
  category      text not null,
  section_type  text not null,
  content       text not null,
  spoken_answer text,
  metadata      jsonb not null default '{}',
  content_hash  text not null,
  embedding     extensions.vector(384) not null,   -- all-MiniLM-L6-v2
  fts           tsvector generated always as (to_tsvector('english', content)) stored
);

create index if not exists hdfc_chunks_embedding_idx on public.hdfc_chunks
  using hnsw (embedding extensions.vector_cosine_ops);
create index if not exists hdfc_chunks_fts_idx on public.hdfc_chunks using gin (fts);
create index if not exists hdfc_chunks_category_idx on public.hdfc_chunks (category);

-- No policies on purpose: only your backend (secret / service_role key) can access it
alter table public.hdfc_chunks enable row level security;

-- Hybrid search: vector + keyword, merged with reciprocal rank fusion
create or replace function public.match_hdfc_chunks(
  query_embedding extensions.vector(384),
  query_text text,
  match_count int default 5,
  filter_category text default null
) returns table (chunk_id text, doc_id text, content text, spoken_answer text, metadata jsonb, score float)
language sql stable
set search_path = public, extensions
as $$
  with q as (
    select nullif(replace(plainto_tsquery('english', query_text)::text, '&', '|'), '')::tsquery as tsq
  ),
  sem as (
    select c.chunk_id, row_number() over (order by c.embedding <=> query_embedding) as r
    from hdfc_chunks c
    where filter_category is null or c.category = filter_category
    order by c.embedding <=> query_embedding
    limit 30
  ),
  kw as (
    select c.chunk_id, row_number() over (order by ts_rank_cd(c.fts, q.tsq) desc) as r
    from hdfc_chunks c, q
    where c.fts @@ q.tsq and (filter_category is null or c.category = filter_category)
    order by ts_rank_cd(c.fts, q.tsq) desc
    limit 30
  ),
  fused as (
    select coalesce(sem.chunk_id, kw.chunk_id) as id,
           coalesce(1.0 / (60 + sem.r), 0) + coalesce(1.0 / (60 + kw.r), 0) as score
    from sem full outer join kw on sem.chunk_id = kw.chunk_id
  )
  select c.chunk_id, c.doc_id, c.content, c.spoken_answer, c.metadata, f.score::float
  from fused f join hdfc_chunks c on c.chunk_id = f.id
  order by f.score desc
  limit match_count;
$$;
