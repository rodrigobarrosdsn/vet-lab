---
cursor:
  subagentId: "bc-e1a0012c-c318-5db2-acf4-c407ee914100"
---

# Architecture paper — cloud e deploy (Megavet Lab / vet-lab)

Posição de infraestrutura para o **sistema de produção** da clínica (Mega Vet e Pet) evoluído a partir de `vet-lab`: **FastAPI + PostgreSQL + Next.js**, Docker Compose já no repo.

Relacionado: [[project-context]] · [[vet-lab-overview]] · [[ai-agent-team]]

**Princípio:** cloud-agnostic first. Produção barata e previsível ≠ EKS no dia 1.

---

## 1. Postura

| Preferir | Evitar no início |
|---|---|
| Imagens Docker + Compose (ou Swarm simples) | Lock-in precoce em um único console cloud |
| IaC portável (Terraform/OpenTofu *quando* houver cloud) | “Clicar na UI” sem registrar o que foi criado |
| Postgres gerenciado **ou** Postgres em VM com backup testado | Cluster K8s como default de custo |
| Um ambiente **lab/practice** e um **clínica** com dados separados | Mesmo banco para Impossible System e tutores reais |
| Free / low-cost para validar MVP | Conta AWS “aprendizado” misturada com cartão de produção sem budget alert |

`vet-lab` já sobe com Compose (`db`, `api`, `web`). Essa é a **unidade de deploy** a preservar: o que roda local deve ser a base do que roda na nuvem, com overlays de env/secrets — não um redesenho por provider.

---

## 2. Camadas (alvo)

```
[ Tutores / staff ] → HTTPS → Next.js (web)
                              ↓ /api/*
                         FastAPI (api)
                              ↓
                         PostgreSQL 16
```

- **Web:** Next.js (SSR/proxy `/api/*` como no overview atual).
- **API:** FastAPI + SQLAlchemy async + migrações versionadas.
- **DB:** Postgres; backups automáticos + restore drill periódico.
- **Ops:** healthchecks, logs estruturados, secrets fora do git, LGPD (minimização, acesso, retenção — política de produto, não só infra).

Impossible System (carga, falhas fabricadas, datasets enormes) só em **perfil/dados fictícios ou cópia anonimizada** — nunca no volume de produção clínica.

---

## 3. Cloud-agnostic first

### O que “portável” significa aqui

1. **Artefato = imagem** — `api` e `web` buildáveis sem assumir AWS/GCP/Azure.
2. **Estado = Postgres + volumes/objetos** — migrar provider = dump/restore + apontar connection string.
3. **Config = env** — `DATABASE_URL`, `API_URL`, secrets; sem paths absolutos de um cloud.
4. **IaC como mentalidade** — mesmo em free tier, documentar recursos; quando houver conta paga, OpenTofu/Terraform descreve rede, VM/container, DB, DNS.
5. **DNS/TLS** — domínio da clínica (`megavetpet.com.br` nas fontes do hub) na frente; certificado via proxy (Caddy/Traefik/nginx) ou load balancer do provider.

### Perfis de ambiente

| Perfil | Uso | Dados |
|---|---|---|
| `local` | Dev no Compose | Seed / fake |
| `lab` | Impossible System / drills | Fictício ou anonimizado |
| `staging` | Homologação com sócias | Fake ou subset controlado |
| `prod` | Clínica | Tutores reais (LGPD) |

Mesmo repositório; **separação estrita de dados e credenciais**.

---

## 4. Opções de deploy inicial (grátis / barato)

Objetivo: colocar staging (e depois prod enxuta) no ar **sem** comprometer CAPEX de TI da abertura.

| Opção | Serve para | Limitações | Portabilidade |
|---|---|---|---|
| **Compose em VPS barata** (Hetzner, Oracle Always Free, etc.) | MVP real, custo baixo | Vocês operam patch/backup | Alta (Docker) |
| **Railway / Render / Fly.io** (free/trial) | Demo staging rápida | Sleep, limites, pricing muda | Média (Dockerfile ok; addons amarram) |
| **Container app “simples” do cloud** (ECS Fargate / Cloud Run / ACA) *depois* | Produção gerenciada | Conta e billing | Boa se imagens forem padrão |
| **Postgres gerenciado free-tier** | Menos dor de backup no começo | Limites de storage/conexões | Dump padrão SQL = portável |

**Recomendação prática para Megavet agora**

1. Manter **Compose local** como source of truth de orquestração leve.
2. Staging inicial: **uma VPS + Docker Compose + Caddy/Traefik** *ou* um PaaS com Dockerfile — o que Rodrigo conseguir operar com menos atrito.
3. Não escolher EKS/GKE/AKS para a clínica no day-1.
4. Quando for aprender AWS, usar **conta/org separada** com budget alerts — ver §5.

WhatsApp, filas e object storage entram **depois** do MVP day-1 (staff, clientes, agenda, CRM básico); a arquitetura só precisa não impedir webhooks HTTPS futuros.

---

## 5. Trilha AWS Free Tier (aprendizado ≠ produção barata)

Usar Free Tier para **estudar** o mapa mental cloud, não como atalho automático para o stack clínico.

| Fase | Foco | Exercício alinhado ao vet-lab |
|---|---|---|
| A | IAM, billing alarm, VPC básica | Conta safe; zero recurso sem tag `project=megavet-lab` |
| B | EC2 ou Lightsail + Docker | Subir o **mesmo** Compose; comparar com VPS |
| C | RDS Postgres free-tier (se elegível) | Apontar API via `DATABASE_URL`; testar backup/restore |
| D | ECR + deploy de imagens | Build CI → registry → host |
| E | ALB + HTTPS / Route 53 (quando fizer sentido) | Domínio staging |
| F | **EKS como exercício** | Ver §6 |

**Regras da trilha**

- Free Tier **expira** e serviços “baratos” viram surpresa na fatura — alarmes desde o dia 1.
- Não misturar cartão/org de aprendizado com dados reais de tutores.
- Preferir serviços com escape hatch (Postgres padrão, containers OCI) sobre proprietários demais no início.

---

## 6. EKS: exercício, não default de produção barata

**Kubernetes/EKS** é excelente para aprender orquestração, HPA, service mesh mental model e “como o mercado grande opera”. Para uma clínica SMB no Guapimirim no dia 1, o custo fixo (control plane + nós + complexidade) **não** compete com Compose em uma VM ou um PaaS simples.

| Usar EKS quando… | Não usar EKS quando… |
|---|---|
| Objetivo é **aprendizado** (Impossible System / tópico de arquitetura) | Objetivo é **abrir a clínica com custo baixo** |
| Há necessidade clara de multi-serviço com escala elástica e time para operar | Time = Rodrigo + agentes; ainda sem SRE dedicado |
| Já existe disciplina de imagens, health, migrations, observabilidade | Ainda estável no Compose |

No backlog Impossible System: um tópico “levar o stack para EKS efêmero e destruir” é válido — **desde que** use dados fictícios e não vire o caminho default de `prod`.

---

## 7. Alinhamento com o produto clínica

| Requisito de produto (MVP day-1) | Implicação de arquitetura |
|---|---|
| Staff + RBAC | Auth na API; secrets de sessão/JWT; HTTPS obrigatório em staging/prod |
| Clientes + pets | Modelo relacional no Postgres; backups importam cedo |
| Agenda | Consistência (já há tema de concurrent bookings no lab) — mesmo cuidado em prod |
| CRM básico | Mesmo DB; sem microserviço no início |
| WhatsApp depois | HTTPS público estável + webhook; fila opcional mais tarde |
| LGPD | Separação lab/prod; acesso por papel; política de retenção (produto + ops) |

Stack congelada como premissa: **não** reescrever em outro framework por moda de cloud. Evoluir `vet-lab`.

---

## 8. Decisões propostas (para Rodrigo travar)

1. **Unidade de deploy inicial:** Docker Compose (local = staging shape).
2. **Primeiro hosting de staging:** VPS+Compose **ou** PaaS com Dockerfile — escolher um; documentar no runbook.
3. **Postgres:** um servidor/serviço por ambiente; backup automático + teste de restore antes de dados reais.
4. **AWS Free Tier:** conta de aprendizado separada; não é o plano A de custo da clínica.
5. **EKS:** só como exercício Impossible System / estudo; não como produção barata default.
6. **IaC:** introduzir OpenTofu/Terraform quando houver recursos cloud estáveis o bastante para versionar; até lá, Compose + runbook.

---

## 9. Não-objetivos deste paper

- Comparar preços spot de todo provider
- Desenhar multi-região / DR enterprise
- Definir stack de WhatsApp/NF/PDV
- Substituir a decisão estratégica “produção = evoluir vet-lab” (já locked em [[project-context]])
