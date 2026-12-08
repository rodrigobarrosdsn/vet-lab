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

## Analytics (Google Analytics 4)

- **Liga com uma variável:** `PUBLIC_GA_MEASUREMENT_ID` (formato `G-XXXXXXXXXX`) no projeto da Vercel, ambiente Production, e depois um redeploy. Sem ela o build não tem aviso de cookies nem script do Google.
- **Dono:** a propriedade GA4 fica na conta Google da clínica. Quem mantém o site entra como Administrador com a própria conta.
- **Consentimento:** o script do Google só carrega depois do "Aceitar" no aviso de cookies. A escolha fica no `localStorage` (`megavetpet:analytics-consent`) e muda em "Preferências de cookies", no rodapé. Recusar desliga a medição e apaga os cookies `_ga`. Sinais de anúncio e Google Signals ficam desligados.
- **Eventos:** `whatsapp_click`, `instagram_click` e `phone_click`, com o parâmetro `cta_section`: `cabecalho`, `flutuante`, `instagram`, `rodape`, o id da seção (`topo`, `servicos`, `contato`…) ou `pagina`. No GA4, criar a dimensão personalizada de evento `cta_section` e marcar `whatsapp_click` como evento principal.
- **Por que não Vercel Web Analytics:** no plano Hobby não há UTM e o histórico é de 1 mês.

Teste local com um ID qualquer: `PUBLIC_GA_MEASUREMENT_ID=G-TEST123456 npm --prefix site run build`.
