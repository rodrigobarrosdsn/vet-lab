# Mega Vet e Pet — site institucional

Landing estática (Astro) para `megavetpet.com.br`. Sem login. Deploy independente do SaaS (`docker-compose` **não** inclui este projeto).

## Local

```bash
npm --prefix site ci
npm --prefix site run dev
npm --prefix site test
npm --prefix site run build
```

## Vercel

1. Novo projeto apontando para este repositório.
2. **Root Directory:** `site`
3. Framework: Astro (ou Other). Build: `npm run build`. Output: `dist`.
4. Domínio customizado: `megavetpet.com.br` (apex canônico). Redirecionar `www` → apex.
5. DNS no Registro.br: registros A/CNAME conforme o painel da Vercel.

Paths desconhecidos (ex. `/login`) retornam 404 do host estático — **não** há rewrite para o app SaaS.
