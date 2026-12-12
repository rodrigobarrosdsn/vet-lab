# Blueprint: Mega Vet operando no vet-lab até 2027-01-12

**Objetivo:** a equipe da Mega Vet e Pet usa o vet-lab em produção, com dados reais de tutores, até terça-feira **2027-01-12**.
**Corte:** só o mínimo para abrir. O resto vai para a [fase 2](#fase-2-depois-do-go-live).
**Gerado em:** 2026-12-12, com o skill `ecc:blueprint`, a partir de `main` em `e6f5587`. Revisado por um subagente adversarial no mesmo dia (ver [Histórico](#histórico)).
**Dono:** Rodrigo decide e faz o merge. Agentes executam um passo por PR e nunca fazem merge.

## Por que o caminho crítico é infra, não feature

O MVP do dia 1 combinado com a Carol (AD-007, AD-008) já está em `main`: equipe com permissões (staff-rbac), tutores e pets, agenda e CRM básico. O que impede a clínica de usar o sistema hoje:

1. **Não há host de produção.** A VM Always Free da OCI (A1, sa-saopaulo-1) falhou 623 vezes com "Out of host capacity" desde 2026-12-06. Depois disso veio o rate limit do tenant (HTTP 429). O script `scripts/oci_launch_retry.py` está parado.
2. **O build de produção do web quebra.** `web/Dockerfile` roda `next dev`. O `next build` falha na checagem de tipos (`TS5097` em `web/app/(app)/agenda/professional-options.test.ts`, porque `allowImportingTsExtensions` está desligado). Não existe `web/.dockerignore`, então o build copia `node_modules` e `.next` do host.
3. **O rewrite `/api` do web é fixado no build.** `web/next.config.ts` monta o destino a partir de `API_URL`, e o Next grava os rewrites quando faz o build. Ativação, reset de senha e health passam por esse rewrite. Uma imagem sem `API_URL` no build quebra a ativação em produção.
4. **O schema não migra, e o seed mistura laboratório com produção.**
   - `db/init/*.sql` só roda num volume vazio.
   - Esse mesmo seed cria as tabelas e linhas fictícias do laboratório (`001`, `002`).
   - O `005_tutors_pets.sql` transforma o "Test Owner" e os pets de laboratório em tutores e pets da Mega Vet.
   - Sem o tenant, `main/auth/bootstrap.py` pula a criação do admin com um aviso no log e ninguém consegue entrar.
5. **Não há CI.** Não existe `.github/workflows/`. O pre-commit local é o único gate.
6. **O e-mail não sai.** O Mailpit só captura. Ativação de equipe e reset de senha dependem de e-mail real. Um admin não ativado não consegue usar "esqueci a senha" (`main/routes/auth_password.py:70` exige `is_active`).
7. **Não há backup.** O paper de arquitetura (§9.4) exige backup automático e restore testado antes de dado real.
8. **Há buracos de segurança para produção.**
   - A rota de laboratório `/appointments` (`main/routes/appointments.py`) está montada sem autenticação nem tenant.
   - `/v1/auth/login` não tem limite de tentativas; só MFA e "esqueci a senha" têm.
   - O `/docs` fica aberto.
   - Nada impede a API de subir com `JWT_SECRET`, `FERNET_KEY` ou senha de bootstrap de desenvolvimento.
9. **A clínica não tem configuração inicial.** Nenhum seed cria tipos de atendimento, e `agenda_appointments.visit_type_id` é `NOT NULL`. Sem configurar a agenda, não dá para marcar a primeira consulta.

Feature que entra antes do go-live: **access-profiles** (nomes de cargo da clínica nos grupos: Administrador, Recepcionista, Veterinário, Esteticista e Gestor). Mas o `tasks.md` e parte do spec foram escritos contra uma árvore que tinha o editor de documentos (`006_document_templates.sql`, `tests/test_document_templates.py` e a permissão `document:manage`). Esse editor só existe na branch parada `wip/document-templates`. Precisa ser regerado (D0).

Pendência herdada, fora do caminho crítico: o `validate_verification.py` de tutors-pets ainda não saiu com 0 (`.specs/STATE.md`, Blockers).

## Decisões abertas (bloqueiam passos)

| # | Decisão | Quem | Prazo | Recomendação | Bloqueia |
| --- | --- | --- | --- | --- | --- |
| D0 | Regerar o spec e o `tasks.md` de access-profiles contra `main` | Rodrigo aprova | 2026-12-15 | Tirar `document:manage` (C2 e C17 contradizem o PROF-07) e a T4. Incluir `tests/test_agenda.py` e `tests/test_crm.py` na troca de nomes. Renomear o SQL para `009_access_profiles.sql`. Decidir se o rename in-place (T1 e T3) ainda vale: não existe banco de produção, e o passo 4 aposenta o `db/init`. A aprovação fica escrita nas palavras do Rodrigo (regra 1 do tlc-spec-driven). | 1 |
| D1 | Host de produção | Rodrigo | 2026-12-16 | VPS pequena paga, em região Brasil se possível, com Docker Compose e Postgres na própria VM. A capacidade A1 da OCI é loteria e não cabe no prazo. Isso **contraria** o AD-004 e o paper ("deploy inicial gratuito"): registrar um AD novo que substitui essa parte do AD-004 e atualizar o paper. O host precisa liberar SMTP de saída na 587 ou na 2525 (ver D3). | 6a, 7, 8 |
| D2 | URL do app | Rodrigo | 2026-12-16 | `sistema.megavetpet.com.br`: o domínio já é da clínica (AD-010, AD-012) e o app continua com deploy separado do site (AD-002). Um domínio próprio do produto vet-lab fica para quando houver o segundo tenant. | 6a |
| D3 | Provedor de e-mail transacional | Rodrigo | 2026-12-16 | Plano gratuito com SMTP + **STARTTLS na 587 ou na 2525**. O código não fala SMTPS na 465 (`main/auth/mail.py:13-15`). Enviar de um subdomínio (ex.: `mail.megavetpet.com.br`), para não mexer no SPF do apex da clínica. | 6a |
| D4 | Prontuário no dia 1 | Carol | 2026-12-19 | Papel nas primeiras semanas, com `clinical-record` como primeira feature da fase 2. Prontuário no sistema até 12/01 exige aprovar um recorte do spec e executar em paralelo com toda a infra, o que põe a data em risco. | 8 |
| D5 | Dados iniciais | Carol | 2026-12-19 | Começar vazio e cadastrar na recepção. A clínica ainda não abriu, então não há base para importar. | 8 |
| D6 | LGPD mínimo | Rodrigo + Carol | 2026-12-30 | A clínica é a controladora; o Rodrigo (vet-lab) é o operador. Antes do primeiro dado real: termo de operador assinado, aviso de privacidade na recepção e um contato para incidentes. O termo registra onde ficam o host e os backups: se ficarem fora do Brasil, é transferência internacional (LGPD, art. 33). O texto final fica com quem cuida do jurídico da clínica. | 8 |

Registrar cada decisão tomada em `.specs/STATE.md` como um novo AD.

## Invariantes (valem depois de todo passo)

- `docker compose exec -T api pytest -q` passa.
- `pre-commit run --all-files` passa.
- `docker compose up -d` local continua subindo `db`, `mailpit`, `api` e `web` como hoje.
- Nenhum segredo entra no git (gitleaks no pre-commit e, a partir do passo 3, no CI).
- Dado real de tutor só existe no banco de produção. Linhas e rotas de laboratório nunca chegam à produção (AD-003).
- Um passo é um PR. O agente commita, faz push e abre o PR. Quem faz o merge é o Rodrigo.

## Grafo de dependências

```text
 D0 ──────► 1 access-profiles ──┬──────────────► 4 migrações ──┬─► 5 hardening ──┐
                                │                               │                 │
 0 build do web ─┬► 2 imagens ──┼───────────────────────────────┘                 ├─► 7 staging + UAT ─► 8 go-live
                 │              └─► 6a host + deploy ◄── 4, D1 D2 D3 ─────────────┤                       ▲
                 └► 3 CI ─────────────────────────────────────────────────────────┘    6b backup + ops ───┤
                                                                                                  D4 D5 D6 ┘
```

- **0** destrava o build do web e não depende de nada.
- **1** depende de D0. **2** e **3** dependem de 0. Os três rodam em paralelo.
- **4** depende de 1 e 2. **5** depende de 1, 2 e 4 (em série depois do 4: os dois mexem em `main/`, no Compose de produção e no README).
- **6a** depende de 2, 4 e D1–D3. Roda em paralelo com o 5.
- **6b** depende de 6a. Roda em paralelo com o 7.
- **7** depende de 1, 3, 4, 5 e 6a. **8** depende de 7, 6b e D4–D6.

## Calendário alvo

| Janela | Entrega |
| --- | --- |
| 12/12 – 16/12 | D0 (15/12) e D1–D3 (16/12) decididos. Passo 0 com merge. Passos 2 e 3 abertos. |
| 17/12 – 22/12 | Passos 1, 2 e 3 com merge. Passo 4 aberto. VM e DNS provisionados (6a). |
| 23/12 – 29/12 | Passos 4, 5 e 6a com merge (o Natal reduz o ritmo). Staging no ar até 29/12. |
| 30/12 – 06/01 | D6 fechado (30/12). UAT com a Carol (marcar o dia agora, por causa do feriado). Correção dos bloqueadores. Passo 6b com merge. |
| 07/01 – 11/01 | Staging desmontado. Ensaio do go-live. |
| **12/01** | Go-live. |

---

## Passo 0: Destravar o build do web

- **Branch:** `fix/web-build` · **Modelo:** padrão · **Depende de:** nada

**Contexto.** O `next build` em `web/` falha na checagem de tipos com `TS5097`. O arquivo `web/app/(app)/agenda/professional-options.test.ts` importa outro `.ts` com extensão, e `web/tsconfig.json` tem `"noEmit": true` sem `allowImportingTsExtensions`. Esse teste roda com `node --experimental-strip-types --test` (é a prova do agenda em `.specs/features/agenda/tasks.md`). Uma pasta `.next/` velha no host aponta para páginas apagadas do editor de documentos e também quebra a checagem.

**Arquivos deste passo:** `web/tsconfig.json`, `web/.dockerignore`.

**Tarefas.**

1. Ligar `"allowImportingTsExtensions": true` em `web/tsconfig.json` (permitido com `noEmit`).
2. Criar `web/.dockerignore` com `node_modules`, `.next` e `cache`.

**Verificação.**

- `rm -rf web/.next`, depois `npm --prefix web ci` e `npm --prefix web run build` terminam sem erro.
- `node --experimental-strip-types --test "web/app/(app)/agenda/professional-options.test.ts"` passa.
- `npm --prefix web run lint -- --max-warnings=0` passa.

**Pronto quando.** O build e o teste do web passam a partir de um checkout limpo.

**Rollback.** Reverter o PR.

---

## Passo 1: Executar access-profiles

- **Branch:** `feat/access-profiles` · **Modelo:** padrão · **Depende de:** D0 · **Paralelo com:** 2, 3

**Contexto.** O vet-lab é um SaaS multi-tenant (FastAPI, SQLAlchemy async, Postgres 16, Next.js 16). A Mega Vet é o tenant âncora. Os grupos hoje se chamam Admin, Reception e Clinician. O AD-016 renomeia para os cargos da clínica e cria Esteticista e Gestor sem permissão. Os nomes antigos aparecem nos testes de RBAC, auth, tutors, pets, agenda (`tests/test_agenda.py:31`) e CRM (`tests/test_crm.py:26,152`). O `tasks.md` regerado no D0 é a fonte de verdade deste passo.

**Tarefas.**

1. Ativar o skill `tlc-spec-driven` e seguir o fluxo Execute do `tasks.md` aprovado (gate e commit atômico por task, Verifier no fim).
2. Abrir o PR quando `validate_verification.py` sair com 0.

**Verificação.** `docker compose down -v && docker compose up -d --build`, depois `docker compose exec -T api pytest -q`; `ruff check main tests`; `npm --prefix web run lint -- --max-warnings=0`.

**Pronto quando.** As cinco seeds aparecem em `/groups` num banco novo, um grupo sem permissão salva, e o PR está aberto com todos os checks do `tasks.md` provados.

**Rollback.** Reverter o PR. Ainda não existe banco de produção.

---

## Passo 2: Imagens e Compose de produção

- **Branch:** `feat/prod-images` · **Modelo:** padrão · **Depende de:** 0 · **Paralelo com:** 1, 3

**Contexto.**

- `docker-compose.yml` é de desenvolvimento: monta o código, roda `uvicorn --reload` e `next dev`, expõe o Postgres na 5433 e inclui o Mailpit.
- A unidade de deploy continua sendo um Compose (paper de arquitetura, §1), com um arquivo próprio para produção.
- O navegador só fala com o web. O web chama a API de duas formas:
  - pelo BFF (`web/app/bff/`), com `API_URL` lido em tempo de execução;
  - pelo rewrite `/api/*` de `web/next.config.ts`, que é **fixado no build**. `NEXT_PUBLIC_APP_URL` (`web/app/layout.tsx`) também.
- O cookie de acesso só ganha `secure` com `NODE_ENV=production`.
- A API lê a configuração do ambiente do container (`main/config.py`). A imagem não leva `.env`.

**Arquivos deste passo:** `web/Dockerfile.prod`, `Dockerfile`, `docker-compose.yml` (só o `target: dev`), `docker-compose.prod.yml`, `deploy/Caddyfile`, `.env.prod.example`, uma seção nova "Deploy" no `README.md`.

**Tarefas.**

1. Web: build multi-stage com `next build`, `output: "standalone"` e usuário sem root.
   - Passar `ARG API_URL=http://api:8000` e `ARG NEXT_PUBLIC_APP_URL` **antes** do `next build`.
   - `NODE_ENV=production` no runtime.
   - O `web/Dockerfile` de dev fica como está.
2. API:
   - o `Dockerfile` ganha um alvo `dev` (com pytest, usado por `docker-compose.yml` e pelo CI) e um alvo `prod` (sem pytest e sem `--reload`), os dois com usuário sem root;
   - dependências de teste vão para `requirements-dev.txt`.
3. `docker-compose.prod.yml`:
   - `db`: sem porta publicada, volume nomeado e healthcheck. **Até o passo 4**, monta `./db/init` só leitura; isso vale só para staging, porque esse seed traz linhas de laboratório.
   - `api`: alvo `prod`, `env_file: .env.prod`, `TZ=America/Sao_Paulo` (o CRM usa `date.today()` em `main/crm/clock.py`) e nenhuma porta publicada.
   - `web`: `env_file: .env.prod` e nenhuma porta publicada.
   - `caddy`: portas 80 e 443, TLS automático para `${APP_HOST}`, proxy **só** para `web:3000` e resposta só para `${APP_HOST}`.
   - Todos os serviços: `restart: unless-stopped` e rotação de log do Docker (`json-file`, `max-size` e `max-file`).
   - Nenhum bind mount de código e nenhum Mailpit.

4. `.env.prod.example`: toda variável de `main/config.py` e do web, com valor placeholder. Ao lado de cada segredo, o comando que gera um valor real.
5. README, seção "Deploy": como fazer o build, subir e atualizar o Compose de produção.

**Verificação.**

- `docker compose -f docker-compose.prod.yml config -q` (com uma `.env.prod` copiada do exemplo).
- Com `APP_HOST=localhost`, `docker compose -f docker-compose.prod.yml up -d --build`. Depois:
  - `curl -kfsS https://localhost/api/health` imprime `{"status":"ok"}`, o que prova o rewrite;
  - `curl -kfsS https://localhost/login -o /dev/null -w '%{http_code}\n'` imprime `200`.
- O login do admin de bootstrap funciona pelo navegador em `https://localhost`.
- `docker compose up -d` de desenvolvimento e `docker compose exec -T api pytest -q` continuam passando.

**Pronto quando.** O stack de produção sobe localmente com TLS (certificado interno do Caddy), `/api/health` responde pelo Caddy, e as imagens não montam código.

**Rollback.** Reverter o PR.

---

## Passo 3: CI no GitHub Actions

- **Branch:** `chore/ci` · **Modelo:** padrão · **Depende de:** 0 · **Paralelo com:** 1, 2

**Contexto.**

- O repositório é público, então o Actions é gratuito.
- Os testes da API precisam do Postgres com o schema e rodam com `docker compose exec api pytest`.
- O pre-commit usa `pre-commit-uv`.
- O hook `web-eslint` é `language: system` e chama `npm --prefix web run lint`, então precisa de `npm ci` em `web/` antes.
- O gitleaks do pre-commit só olha mudança staged, então não verifica nada no CI.
- O web tem um teste unitário em node (`professional-options.test.ts`), além de `lint` e `build`.

**Arquivos deste passo:** `.github/workflows/ci.yml`.

**Tarefas.**

1. Job `pre-commit`: setup-node 22, `npm ci --prefix web`, `uv tool install pre-commit --with pre-commit-uv` e `pre-commit run --all-files`.
2. Job `secrets`: `gitleaks/gitleaks-action` no histórico do PR.
3. Job `api`: `cp .env.example .env`, `docker compose up -d --build db mailpit api` e `docker compose exec -T api pytest -q`.
4. Job `web`:
   - `npm ci`;
   - `npm run lint -- --max-warnings=0`;
   - `node --experimental-strip-types --test "app/(app)/agenda/professional-options.test.ts"`;
   - `npm run build`.
5. Gatilhos: `pull_request` e `push` em `main`. Cancelar execuções antigas da mesma branch.

**Verificação.** `gh pr checks` mostra os quatro jobs verdes. Um commit com `assert False`, enviado para a branch do PR, deixa o job `api` vermelho; um commit de revert devolve o verde.

**Pronto quando.** Todo PR roda os quatro jobs. O Rodrigo pode marcar os jobs como obrigatórios na proteção da `main`.

**Rollback.** Apagar o workflow.

---

## Passo 4: Migrações e seed de tenant sem laboratório

- **Branch:** `feat/alembic-migrations` · **Modelo:** o mais forte (risco de perder dado) · **Depende de:** 1, 2

**Contexto.** O schema e os seeds estão em `db/init/001_schema.sql` … `008_crm.sql` (mais o `009` do passo 1), executados pelo entrypoint do Postgres só num volume vazio. Esses arquivos misturam três coisas:

- **Schema e catálogo de permissões:** todo banco precisa.
- **Tenant `megavet`:** grupos (`004`, renomeados no passo 1) e origens do CRM (`008_crm.sql:15-30`). Só a produção da Mega Vet precisa.
- **Laboratório:** tabelas `vets`, `owners` e `appointments` com linhas fictícias (`001`, `002`). O `005_tutors_pets.sql:13-52` renomeia `owners` para `tutors` e transforma o "Test Owner" e os pets "Rex (fictitious)" e "Mia" em dados da Mega Vet.

O admin de bootstrap não é seed: a API o cria a partir de `BOOTSTRAP_ADMIN_*` (`main/auth/bootstrap.py`), e pula a criação sem erro se o tenant não existir. Os testes (`tests/conftest.py`) usam o banco do Compose e esperam o tenant `megavet` e as linhas de laboratório.

**Arquivos deste passo:**

- `alembic.ini`, `migrations/`, `main/cli.py` (só `seed-tenant` e `seed-dev`) e `db/init/` (reduzido ou removido);
- `Dockerfile` (copiar `alembic.ini` e `migrations/`) e `docker-compose.yml` e `docker-compose.prod.yml` (só o serviço de migração e a retirada do mount de `db/init` em produção);
- `tests/conftest.py`, `requirements.txt` e a seção "Migrações" do README.

**Tarefas.**

1. Alembic com `env.py` usando `main.config.settings.DATABASE_URL`.
2. Revisão baseline com o schema atual (inclusive as tabelas de laboratório, para o laboratório continuar funcionando) e o catálogo de permissões. Nenhuma linha de tenant ou de laboratório entra nas migrações.
3. `python -m main.cli seed-tenant <slug> "<nome>"`: idempotente. Cria o tenant, os cinco grupos do AD-016 com as permissões aprovadas e as origens do CRM de `008`.
4. `python -m main.cli seed-dev`: idempotente, só para dev e CI. Roda `seed-tenant megavet` e insere as linhas de laboratório. Recusa rodar quando `DATABASE_URL` não for local (ou, depois do passo 5, com `ENVIRONMENT` diferente de `local`).
5. Um caminho só para o schema: o Compose de dev e o de produção rodam `alembic upgrade head` num serviço `migrate` de uma execução, antes da API. O Compose de dev roda `seed-dev` em seguida. O `docker-compose.prod.yml` deixa de montar `db/init`.
6. README: como criar uma migração, como fazer o seed de um tenant novo e o que fazer quando uma migração falhar.

**Verificação.**

- Banco A, criado pelo `db/init` de `main`, e banco B, criado por `alembic upgrade head`: `pg_dump --schema-only` dos dois difere só em `alembic_version`.
- `docker compose down -v && docker compose up -d` e depois `docker compose exec -T api pytest -q` passa.
- Banco novo com `alembic upgrade head` e `seed-tenant megavet "Mega Vet e Pet"` rodado **duas vezes**:
  - 1 tenant, 5 grupos, as origens do CRM;
  - **0** linhas em `tutors`, `pets`, `agenda_appointments` e `owners`/`vets`/`appointments` de laboratório.
- `alembic downgrade base && alembic upgrade head` roda sem erro num banco descartável.

**Pronto quando.** Um banco de produção nasce só de migrações e de `seed-tenant`, sem nenhuma linha de laboratório, e os testes continuam passando com `seed-dev`.

**Rollback.** Reverter o PR. Ainda não existe banco de produção.

---

## Passo 5: Endurecer a configuração de produção

- **Branch:** `feat/prod-hardening` · **Modelo:** o mais forte (segurança) · **Depende de:** 1, 2, 4

**Contexto.**

- `main/config.py` aceita qualquer segredo, inclusive os de `.env.example` (`JWT_SECRET=vetlab-local-only-…` e `FERNET_KEY` todo zero).
- O `FastAPI(...)` de `main/app.py` deixa `/docs` e `/openapi.json` abertos.
- `main/routes/__init__.py` monta a rota de laboratório `/appointments`, sem autenticação nem tenant. Ela é alcançável em `https://${APP_HOST}/api/appointments` pelo rewrite.
- `/v1/auth/login` (`main/routes/auth.py`) não tem limite de tentativas. Só MFA (`mfa_failures`) e "esqueci a senha" (`forgot_limiter`) têm. Os dois limitadores são em memória e só funcionam com **um processo** da API.
- A API só recebe requisições do container do web, com `Host: api:8000`. Por isso `TrustedHostMiddleware` na API rejeitaria tudo: o host é imposto pelo Caddy (passo 2).
- O admin de bootstrap é criado com a senha de `BOOTSTRAP_ADMIN_PASSWORD`. Um admin não ativado não consegue usar "esqueci a senha".

**Arquivos deste passo:** `main/config.py`, `main/app.py`, `main/routes/__init__.py`, `main/routes/auth*.py`, `main/auth/*`, `main/cli.py` (só `invite-admin`), `web/next.config.ts` (só `headers()`), `.env.example`, `.env.prod.example`, testes novos em `tests/` e a seção "Segurança" do README.

**Tarefas.**

1. Setting `ENVIRONMENT` (`local` | `staging` | `prod`), com padrão `local`. Fora de `local`, a API se recusa a subir com:
   - segredo de exemplo;
   - `FERNET_KEY` todo zero;
   - `SMTP_HOST=mailpit`;
   - `APP_PUBLIC_URL` sem https;
   - `SMTP_FROM` em `.local`.
2. Fora de `local`:
   - sem `/docs`, `/redoc` e `/openapi.json`;
   - **sem registrar os routers de laboratório** (`/appointments`).
3. Limite de login com falha por `tenant + e-mail` (por exemplo, 5 em 15 minutos), com o mesmo `RateLimiter`. Limite por IP fica fora: toda requisição chega do container do web.
4. Admin de bootstrap fora de `local`: recebe um link de ativação, sem senha vinda do ambiente.
5. `python -m main.cli invite-admin <tenant> <email>`: cria o admin se não existir e emite ou reemite o link de ativação. Isso resolve um e-mail perdido ou expirado.
6. Cabeçalhos de segurança no web: CSP básica, `X-Content-Type-Options`, `Referrer-Policy` e `frame-ancestors 'none'`. O HSTS vem do Caddy.
7. Logs: nenhum telefone, e-mail, CPF ou nome de tutor em nível INFO.
8. Rodar `/ecc:security-review` e o agente `ecc:security-reviewer` sobre o diff e sobre `main/auth/`. Corrigir todo achado crítico ou alto neste PR e listar o resto no corpo do PR.
9. README, seção "Segurança": a API roda com 1 processo, por causa dos limitadores em memória.

**Verificação.** Os testes novos seguem o padrão `test_<ação>_when_<condição>`:

- `test_startup_refuses_when_environment_prod_and_secret_is_example`
- `test_docs_returns_404_when_environment_prod`
- `test_lab_appointments_returns_404_when_environment_prod`
- `test_login_returns_429_when_failures_exceed_limit`
- `test_invite_admin_sends_activation_when_admin_missing`

`docker compose exec -T api pytest -q` passa.

**Pronto quando.** O stack de produção só sobe com segredos reais, a rota de laboratório não existe fora de `local`, o login tem limite de tentativas, e a revisão de segurança não deixa achado crítico ou alto aberto.

**Rollback.** Reverter o PR.

---

## Passo 6a: Host e deploy

- **Branch:** `feat/deploy` · **Modelo:** padrão · **Depende de:** 2, 4, D1, D2, D3 · **Paralelo com:** 5

**Contexto.**

- O host vem de D1, a URL de D2 e o SMTP de D3.
- O DNS de `megavetpet.com.br` é operado pelo Rodrigo. O apex aponta para a Vercel do site institucional, que não muda (AD-013).
- Os manifests em `k8s/` ficam como tópico de laboratório e não são o caminho de produção.
- Este passo tem uma parte fora do código (contas e DNS) e um PR com scripts.

**Arquivos deste passo:** `deploy/deploy.sh`, `.github/workflows/images.yml`, o começo de `docs/runbook-producao.md` (deploy e rollback).

**Tarefas.**

1. VM:
   - chave SSH sem senha de root;
   - firewall liberando só as portas 22, 80 e 443;
   - atualizações automáticas de segurança;
   - Docker e o plugin Compose;
   - usuário `deploy`.
2. DNS: registro A/AAAA de `${APP_HOST}` apontando para a VM.
3. E-mail:
   - subdomínio de envio verificado no provedor de D3 (SPF, DKIM e DMARC `p=none`);
   - teste de SMTP **a partir da VM** na porta escolhida;
   - um e-mail de ativação enviado para uma conta Gmail chega fora do spam.
4. Imagens: `images.yml` publica `api` (alvo `prod`) e `web` no GHCR, com a tag do SHA, a cada push em `main`. Passa `API_URL` e `NEXT_PUBLIC_APP_URL` como build args. Se o pacote ficar privado, a VM faz `docker login ghcr.io` com um token `read:packages`.
5. `deploy.sh <sha>`, na VM, nesta ordem:
   1. `pg_dump` do banco atual;
   2. pull das imagens do SHA;
   3. migrações;
   4. subida do Compose.

   O rollback de código é o mesmo comando com o SHA anterior. Se a migração não for compatível com o código anterior, o rollback é restaurar o dump do passo 1.

6. Runbook: deploy e rollback.

**Verificação.** `deploy.sh <sha>` sobe o stack na VM. `https://${APP_HOST}/api/health` responde `{"status":"ok"}` com certificado válido. Um admin de teste recebe o e-mail de ativação e consegue ativar.

**Pronto quando.** Um deploy e um rollback foram executados na VM, e o e-mail sai de lá.

**Rollback.** Desligar o registro DNS. A VM só guarda dado fictício até o passo 8.

---

## Passo 6b: Backup, alertas e runbook

- **Branch:** `feat/ops` · **Modelo:** padrão · **Depende de:** 6a · **Paralelo com:** 7

**Arquivos deste passo:** `deploy/backup.sh`, `deploy/restore.sh` e `docs/runbook-producao.md` (restore, segredos e contatos).

**Tarefas.**

1. Backup:
   - `pg_dump` noturno comprimido e criptografado, com a chave fora da VM;
   - envio para um bucket fora da VM, na região registrada no D6;
   - retenção de 30 dias;
   - alerta se o job falhar.
2. Monitoramento: checagem externa de uptime em `https://${APP_HOST}/api/health` (passa pelo web e pela API), a cada 5 minutos, com alerta para o Rodrigo.
3. Runbook:
   - restore;
   - rotação de segredos;
   - onde ficam as credenciais (o local, nunca o valor);
   - quem chamar.

**Verificação.**

- Ensaio de restore: restaurar o último dump num banco descartável e comparar `count(*)` de `tutors`, `pets`, `agenda_appointments` e `staff_users` com a origem.
- O alerta de uptime dispara ao parar o `api` por 10 minutos.

**Pronto quando.** Backup, restore e alerta foram executados uma vez cada e estão no runbook.

**Rollback.** Não se aplica.

---

## Passo 7: Staging e UAT com a Carol

- **Branch:** uma por correção (`fix/uat-…`) · **Modelo:** padrão · **Depende de:** 1, 3, 4, 5, 6a

**Contexto.** O stack roda na VM com `ENVIRONMENT=staging` e dados fictícios (AD-003). A equipe da clínica faz um dia de trabalho de mentira, para achar o que impede o uso real. O spec aprovado da agenda **permite** dois agendamentos no mesmo horário (`.specs/features/agenda/spec.md:40`).

**Tarefas.**

1. Subir o staging com `deploy.sh`, `seed-tenant megavet "Mega Vet e Pet"` e `invite-admin megavet <e-mail da Carol>`.
2. Roteiro da UAT (de 90 a 120 minutos, com a Carol e quem fizer recepção):
   - ativar a conta pelo e-mail e convidar a equipe, com um grupo para cada pessoa;
   - **configurar a clínica:** tipos de atendimento com status e áreas, horários da agenda e escala;
   - entrar com MFA opcional;
   - cadastrar tutor e pet, e buscar pelos dois;
   - marcar, remarcar e cancelar uma consulta, e ver o dia e a semana. Duas pessoas marcando o mesmo horário: **os dois agendamentos passam (spec)**;
   - mover um contato de lead para ativo no CRM;
   - esquecer a senha e redefinir.

3. Cada problema vira uma issue com o label `uat`, marcada como bloqueador ou fase 2. Proibir sobreposição na agenda, se a Carol pedir, é mudança de spec e vai para a fase 2, a não ser que ela chame de bloqueador.
4. Corrigir os bloqueadores, um PR por correção.
5. Anotar a configuração que a Carol fez (tipos de atendimento, agenda e escala), para refazer no passo 8.

**Verificação.** Nenhuma issue `uat` bloqueadora aberta. O "ok" da Carol fica registrado no último PR de correção ou numa issue.

**Pronto quando.** A Carol aprova o uso real.

**Rollback.** Não se aplica (não há dado real).

---

## Passo 8: Go-live

- **Branch:** `docs/go-live` (registro em `STATE.md` e no runbook) · **Modelo:** padrão · **Depende de:** 7, 6b, D4, D5, D6

**Tarefas.**

1. Desmontar o staging e apagar o volume do banco.
2. Subir com `ENVIRONMENT=prod`, segredos novos (diferentes dos de staging), `alembic upgrade head` e `seed-tenant megavet "Mega Vet e Pet"`.
3. Antes do primeiro uso, conferir: 1 tenant, 5 grupos, **0** tutores, **0** pets e **0** agendamentos.
4. `invite-admin megavet <e-mail da Carol>`. A Carol ativa a conta, convida a equipe e refaz a configuração anotada na UAT.
5. Confirmar o primeiro backup noturno e restaurá-lo num banco descartável.
6. Primeira semana:
   - a agenda em papel fica de contingência;
   - o Rodrigo confere logs, backup e uptime todo dia;
   - os problemas viram issue `prod`.
7. Registrar o go-live em `.specs/STATE.md` (data, SHA e host) e as decisões D0–D6 como ADs.

**Verificação.** A conferência do item 3 bate. A primeira consulta real é marcada no sistema. O primeiro backup de produção é restaurado com sucesso.

**Pronto quando.** A clínica opera uma semana no sistema sem voltar para o papel.

**Rollback.** Se aparecer um bloqueador na primeira semana: a agenda volta para o papel, e o Rodrigo guarda o `pg_dump` para restaurar depois da correção.

---

## Fase 2 (depois do go-live)

Cada item passa pelo `tlc-spec-driven` (Specify → Design → Tasks → Execute). Todos têm spec de paridade escrito e não aprovado (AD-017). Ordem sugerida, por valor para a clínica e por dependência:

1. `clinical-record` com `clinical-catalogs` (espécie, raça e patologia): prontuário e vacinas. O CFMV exige prontuário, e o D4 deixou isso no papel.
2. `client-chart`: ficha completa do cliente, que substitui o recorte de nome e telefone de tutors-pets.
3. `documents`: anexos no histórico do animal.
4. `sales-pos` e depois `finance`: venda, caixa e contas.
5. `messaging`: WhatsApp (lembretes e os dois canais, recepção e internação).
6. `fiscal`, `hospitalization`, `inventory`, `nps`, `portal`, `commissions`, `intelligence`, `site-cms` e `access-parity`, conforme a operação pedir.

Os tópicos do Impossible System continuam em paralelo, sempre com dados fictícios (AD-003).

## Riscos

| Risco | Efeito | Mitigação |
| --- | --- | --- |
| D0 atrasa | O passo 1 não começa, e 4, 5, 7 e 8 escorregam | D0 é a primeira coisa da semana; a correção está escrita na própria decisão |
| Carol sem agenda entre Natal e Ano-Novo | A UAT escorrega e a janela de correção encolhe | Marcar o dia da UAT agora; o staging precisa estar pronto até 29/12 |
| VPS bloqueia SMTP de saída | A equipe não consegue ativar a conta | Escolher D1 e D3 juntos; teste de SMTP a partir da VM no 6a |
| E-mail novo cai no spam | A equipe não consegue ativar a conta | SPF, DKIM e DMARC no subdomínio; teste no Gmail; `invite-admin` reemite o link |
| D1 atrasa | 6a, 7 e 8 escorregam juntos | Prazo duro em 16/12; a recomendação já está escrita |
| VM única cai | A clínica fica sem sistema | Contingência em papel, backup fora da VM, `deploy.sh` reproduz o stack em outra VM |
| Linha de laboratório vaza para produção | Dado fictício misturado com tutores reais | Passo 4 separa `seed-tenant` de `seed-dev`; o passo 8 confere 0 tutores antes do uso |
| Migração apaga ou corrompe dado depois do go-live | Perda de dado real | `deploy.sh` faz `pg_dump` antes de migrar; restore ensaiado no 6b |
| Prontuário pedido em cima da hora | Escopo cresce no fim | D4 decidido até 19/12; qualquer mudança vira um passo novo pelo protocolo abaixo |

## Protocolo de mudança do plano

- **Dividir um passo:** criar `Na` e `Nb`, cada um com contexto, verificação e critério de pronto próprios, e atualizar o grafo.
- **Inserir um passo:** dar o próximo número livre, declarar as dependências e dizer qual passo ele bloqueia.
- **Pular ou abandonar um passo:** marcar `~~Passo N~~` com a data e o motivo. Nunca apagar a seção.
- **Registro:** toda mudança entra no histórico abaixo, com data e motivo.

## Histórico

- 2026-12-12: plano criado (`ecc:blueprint`). Objetivo e prazo escolhidos pelo Rodrigo: "Clínica usando o sistema", "Em até 1 mês".
- 2026-12-12: revisão adversarial (subagente). 15 achados: 2 críticos, 5 altos, 6 médios e 2 baixos. Todos aplicados:
  - **D0:** o `tasks.md` de access-profiles foi escrito para outra árvore.
  - **Passo 0:** o build do web quebra hoje.
  - **Seeds:** `seed-tenant` separado de `seed-dev`, para nenhuma linha de laboratório chegar à produção.
  - **Comandos novos:** `invite-admin`, rewrite `/api` fixado no build, TrustedHost trocado por Caddy.
  - **Segurança:** rota de laboratório fora da produção e limite de login.
  - **Grafo:** 4 e 5 em série; 6 dividido em 6a e 6b.
  - **CI:** com `npm ci` e gitleaks.
  - **Backup:** `pg_dump` antes de migrar e nomes reais das tabelas.
  - **SMTP:** STARTTLS na 587 ou 2525.
  - **Prazos e registros:** D6 adiantado para 30/12, D1 registrado como exceção ao AD-004, TZ e configuração da agenda na UAT.
