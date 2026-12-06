# Mega Vet e Pet — site institucional

Landing estática (Astro) para `megavetpet.com.br`. Sem login. Deploy independente do SaaS (`docker-compose` **não** inclui este projeto).

## Local

```bash
npm --prefix site ci
npm --prefix site run dev
npm --prefix site test
npm --prefix site run build   # also runs public copy guard on dist/
```

**Public copy guard:** `src/content/forbidden-phrases.ts` + Vitest + `scripts/check-public-copy.mjs` after build. Bloqueia jargão interno (ex.: “sem login”, SaaS, vet-lab) de ir ao ar.

## Vercel

1. Novo projeto apontando para este repositório.
2. **Root Directory:** `site`
3. Framework: Astro (ou Other). Build: `npm run build`. Output: `dist`.
4. Domínio customizado: `megavetpet.com.br` (apex canônico). Redirecionar `www` → apex.
5. DNS no **Registro.br** (nameservers `a.auto.dns.br` / `b.auto.dns.br` — zona externa):
   - Apex `@` → registros **A**: `216.198.79.1` e `64.29.17.1` (recomendação Vercel)
   - `www` → **CNAME**: `82307c443c11debe.vercel-dns-017.com.` (ou `cname.vercel-dns.com.`)
   Sem isso o painel mostra **Invalid Configuration** / `misconfigured: true`.

Paths desconhecidos (ex. `/login`) retornam 404 do host estático — **não** há rewrite para o app SaaS.
