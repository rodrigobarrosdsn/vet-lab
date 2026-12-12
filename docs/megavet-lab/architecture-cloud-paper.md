---
cursor:
  subagentId: "bc-e1a0012c-c318-5db2-acf4-c407ee914100"
---

# Architecture paper — cloud e deploy (Megavet Lab / vet-lab)

Posição de infraestrutura para o **produto/SaaS `vet-lab`** (**FastAPI + PostgreSQL + Next.js**, Docker Compose já no repo). **Mega Vet e Pet** é o **cliente/tenant âncora**, não o nome do produto. O **site institucional Mega Vet** é outra superfície — **deploy independente** do app.

Relacionado: [[project-context]] · [[vet-lab-overview]] · [[ai-agent-team]]

**Princípio:** cloud-agnostic first. Produção barata e previsível ≠ EKS no dia 1.

**Restrições travadas (Rodrigo — 2026-12-04):**
- **Deploy inicial gratuito** — staging/MVP do **sistema** no ar sem custo de hosting no começo (free tier / Always Free / trial).
- **Custo de servidor:** Rodrigo paga quando houver custo; não é CAPEX da clínica no início.
- **Domínio institucional:** Rodrigo levanta e resolve o domínio da clínica (site Mega Vet); serviço completo nesse sentido.
- **Site institucional ≠ sistema:** deploys **independentes**. Não empacotar landing Mega Vet e app `vet-lab` no mesmo deploy unit no day-1.
- **Diferenciador futuro (não MVP day-1):** `vet-lab` poder **subir/hospedar site institucional por tenant** — só depois, salvo nota explícita.

---

## 1. Postura

| Preferir | Evitar no início |
|---|---|
| Imagens Docker + Compose (ou Swarm simples) | Lock-in precoce em um único console cloud |
| IaC portável (Terraform/OpenTofu *quando* houver cloud) | “Clicar na UI” sem registrar o que foi criado |
| Postgres gerenciado **ou** Postgres em VM com backup testado | Cluster K8s como default de custo |
| Um ambiente **lab/practice** e um **clínica** com dados separados | Mesmo banco para Impossible System e tutores reais |
| **Free** no início; low-cost depois se free acabar | Conta AWS “aprendizado” misturada com cartão de produção sem budget alert |
| Site institucional e app com deploys separados | Empacotar landing Mega Vet + SaaS no mesmo deploy/entrypoint |

`vet-lab` já sobe com Compose (`db`, `api`, `web`). Essa é a **unidade de deploy do SaaS** a preservar: o que roda local deve ser a base do que roda na nuvem, com overlays de env/secrets — não um redesenho por provider. O site institucional do tenant (Mega Vet) **não** entra nessa unidade no day-1.

---

## 2. Camadas (alvo)

```
[ Público ]     → HTTPS → Site institucional Mega Vet  ← deploy próprio (fora do Compose day-1)
[ Staff ]       → HTTPS → Next.js app (vet-lab SaaS; tenant Mega Vet)
                              ↓ /api/*
                         FastAPI (api)
                              ↓
                         PostgreSQL 16
```

- **Site institucional:** marketing/contato da clínica Mega Vet — **deploy independente** do SaaS.
- **Web (app):** Next.js do `vet-lab` (SSR/proxy `/api/*`); Mega Vet = tenant.
- **API:** FastAPI + SQLAlchemy async + migrações versionadas.
- **DB:** Postgres; backups automáticos + restore drill periódico.
- **Ops:** healthchecks, logs estruturados, secrets fora do git, LGPD (minimização, acesso, retenção — política de produto, não só infra).

Impossible System (carga, falhas fabricadas, datasets enormes) só em **perfil/dados fictícios ou cópia anonimizada** — nunca no volume de produção clínica.

---

## 3. Domínio: institucional vs app (Mega Vet = cliente)

Rodrigo **possui o serviço de domínio institucional**: registrar, DNS, TLS, renovação do site da clínica. Candidato nas fontes do hub: `megavetpet.com.br` (nome Mega Vet já usado por terceiro em megavet.com.br).

| Superfície | Quem / papel | Deploy | Exemplos |
|---|---|---|---|
| **Site institucional Mega Vet** | Cliente/tenant — marketing, contato, endereço | **Independente** do `vet-lab` no day-1 | `https://megavetpet.com.br/` ou `https://www.…` |
| **Sistema (`vet-lab` app)** | Produto/SaaS — staff, login, agenda, CRM; Mega Vet como tenant | Compose/`vet-lab` | app URL própria (subdomínio, path ou host separado do site) |

- Institutional e app **não** compartilham o mesmo deploy unit no day-1.
- URLs devem permanecer **claramente distintas** (hosts diferentes ou, no mínimo, entrypoints separados).
- Certificado via proxy (Caddy/Traefik/nginx) ou TLS do PaaS free — por superfície.
- Staging do SaaS pode usar host separado (ex.: `staging.` / `lab.`) sem dados reais.
- **Depois do MVP:** opcional hospedar site institucional **por tenant** a partir do `vet-lab` (diferenciador); não assume day-1.

---

## 4. Cloud-agnostic first

### O que “portável” significa aqui

1. **Artefato = imagem** — `api` e `web` buildáveis sem assumir AWS/GCP/Azure.
2. **Estado = Postgres + volumes/objetos** — migrar provider = dump/restore + apontar connection string.
3. **Config = env** — `DATABASE_URL`, `API_URL`, secrets; sem paths absolutos de um cloud.
4. **IaC como mentalidade** — mesmo em free tier, documentar recursos; quando houver conta paga, OpenTofu/Terraform descreve rede, VM/container, DB, DNS.
5. **DNS/TLS** — domínio institucional do tenant (Mega Vet) e hosts do SaaS tratados à parte (ver §3).

### Perfis de ambiente

| Perfil | Uso | Dados |
|---|---|---|
| `local` | Dev no Compose | Seed / fake |
| `lab` | Impossible System / drills | Fictício ou anonimizado |
| `staging` | Homologação (Carol / depois sócias) | Fake ou subset controlado |
| `prod` | Tenant clínico (lead: Mega Vet) | Tutores reais (LGPD) |

Mesmo repositório SaaS; **separação estrita de dados e credenciais**. Site institucional Mega Vet fora desse Compose no day-1.

---

## 5. Opções de deploy inicial (**free** primeiro)

Objetivo: colocar staging (e depois prod enxuta) no ar **sem custo de hosting no início**. Rodrigo cobre o que eventualmente sair do free; a clínica não assume CAPEX de TI nesse momento.

| Opção | Serve para | Limitações | Portabilidade |
|---|---|---|---|
| **Oracle Always Free / free VPS** + Compose | MVP real, $0 se couber nos limites | Vocês operam patch/backup | Alta (Docker) |
| **Railway / Render / Fly.io** (free/trial) | Demo staging rápida | Sleep, limites, pricing muda | Média (Dockerfile ok; addons amarram) |
| **VPS barata paga** (Hetzner etc.) *depois do free* | Quando free não bastar | Custo mensal (Rodrigo) | Alta (Docker) |
| **Container app “simples” do cloud** (ECS Fargate / Cloud Run / ACA) *depois* | Produção gerenciada | Conta e billing | Boa se imagens forem padrão |
| **Postgres gerenciado free-tier** | Menos dor de backup no começo | Limites de storage/conexões | Dump padrão SQL = portável |

**Recomendação prática agora (SaaS + lead tenant Mega Vet)**

1. Manter **Compose local** como source of truth da orquestração leve do **`vet-lab`**.
2. **Primeiro hosting do sistema = free** (Always Free / PaaS free/trial / free tier) — preferir o que Rodrigo operar com menos atrito e $0.
3. **Site institucional Mega Vet** e **app `vet-lab`** em **deploys independentes** (§3); DNS do domínio institucional separado do host do SaaS.
4. Não escolher EKS/GKE/AKS para o tenant clínico no day-1.
5. Quando for aprender AWS, usar **conta/org separada** com budget alerts — ver §6.
6. Se o free acabar: custo com Rodrigo; documentar migração sem redesign.

WhatsApp, filas e object storage entram **depois** do MVP day-1 (staff, clientes, agenda, CRM básico); a arquitetura só precisa não impedir webhooks HTTPS futuros.

---

## 6. Trilha AWS Free Tier (aprendizado ≠ produção barata)

Usar Free Tier para **estudar** o mapa mental cloud, não como atalho automático para o stack clínico. Pode coincidir com “free deploy” se a conta for segura e separada — ainda assim, produção clínica prefere o caminho Compose/PaaS free mais simples (§5).

| Fase | Foco | Exercício alinhado ao vet-lab |
|---|---|---|
| A | IAM, billing alarm, VPC básica | Conta safe; zero recurso sem tag `project=megavet-lab` |
| B | EC2 ou Lightsail + Docker | Subir o **mesmo** Compose; comparar com VPS |
| C | RDS Postgres free-tier (se elegível) | Apontar API via `DATABASE_URL`; testar backup/restore |
| D | ECR + deploy de imagens | Build CI → registry → host |
| E | ALB + HTTPS / Route 53 (quando fizer sentido) | Domínio staging + split landing/app |
| F | **EKS como exercício** | Ver §7 |

**Regras da trilha**

- Free Tier **expira** e serviços “baratos” viram surpresa na fatura — alarmes desde o dia 1.
- Não misturar cartão/org de aprendizado com dados reais de tutores.
- Preferir serviços com escape hatch (Postgres padrão, containers OCI) sobre proprietários demais no início.

---

## 7. EKS: exercício, não default de produção barata

**Kubernetes/EKS** é excelente para aprender orquestração, HPA, service mesh mental model e “como o mercado grande opera”. Para uma clínica SMB no Guapimirim no dia 1, o custo fixo (control plane + nós + complexidade) **não** compete com Compose em uma VM ou um PaaS simples (ainda mais sob restrição de **free**).

| Usar EKS quando… | Não usar EKS quando… |
|---|---|
| Objetivo é **aprendizado** (Impossible System / tópico de arquitetura) | Objetivo é **abrir a clínica com custo zero/baixo** |
| Há necessidade clara de multi-serviço com escala elástica e time para operar | Time = Rodrigo + agentes; ainda sem SRE dedicado |
| Já existe disciplina de imagens, health, migrations, observabilidade | Ainda estável no Compose |

No backlog Impossible System: um tópico “levar o stack para EKS efêmero e destruir” é válido — **desde que** use dados fictícios e não vire o caminho default de `prod`.

---

## 8. Alinhamento com o produto clínica

| Requisito de produto (MVP day-1) | Implicação de arquitetura |
|---|---|
| Staff + RBAC | Auth na API; secrets de sessão/JWT; HTTPS obrigatório em staging/prod |
| Clientes + pets | Modelo relacional no Postgres; backups importam cedo |
| Agenda | Consistência (já há tema de concurrent bookings no lab) — mesmo cuidado em prod |
| CRM básico | Mesmo DB; sem microserviço no início |
| Site institucional ≠ app | Deploys independentes; URLs distintas; Mega Vet = tenant |
| Deploy free inicial (SaaS) | Escolher host $0; Compose/Dockerfile portável |
| WhatsApp depois | HTTPS público estável + webhook; fila opcional mais tarde |
| LGPD | Separação lab/prod; acesso por papel; política de retenção (produto + ops) |

Stack congelada como premissa: **não** reescrever em outro framework por moda de cloud. Evoluir `vet-lab`.

---

## 9. Decisões propostas (para Rodrigo travar)

Plano de execução até o go-live (2027-01-12), com passos, decisões D1–D6 e calendário: [`plans/vet-lab-go-live-2027-01.md`](../../plans/vet-lab-go-live-2027-01.md).

1. **Unidade de deploy inicial:** Docker Compose (local = staging shape).
2. **Primeiro hosting:** **free** (Always Free / PaaS free/trial) — escolher um; documentar no runbook. Custo futuro com Rodrigo.
3. **Domínio institucional vs app:** Rodrigo registra/resolve o domínio do site Mega Vet; app `vet-lab` em host/deploy separado; URLs distintas.
4. **Postgres:** um servidor/serviço por ambiente; backup automático + teste de restore antes de dados reais.
5. **AWS Free Tier:** conta de aprendizado separada; pode ajudar no free, mas não é obrigatório como plano A se outro free for mais simples.
6. **EKS:** só como exercício Impossible System / estudo; não como produção barata/free default.
7. **IaC:** introduzir OpenTofu/Terraform quando houver recursos cloud estáveis o bastante para versionar; até lá, Compose + runbook.
8. **Site-por-tenant no produto:** backlog pós-MVP (diferenciador); não day-1.

---

## 10. Não-objetivos deste paper

- Comparar preços spot de todo provider
- Desenhar multi-região / DR enterprise
- Definir stack de WhatsApp/NF/PDV
- Substituir a decisão estratégica “produção = evoluir vet-lab” (já locked em [[project-context]])
