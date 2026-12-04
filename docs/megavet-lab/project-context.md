---
cursor:
  subagentId: "bc-3613c8fd-1a9f-5aac-ae5b-d053883178df"
---

# Megavet Lab — project context

Durable orientation for Megavet Lab. Code was not changed. Companion snapshot: [[vet-lab-overview]].

## Durable docs (2026-12-04)

| Doc | Para quê |
|---|---|
| [[ai-agent-team]] | Time de agentes de IA (papéis, handoffs, o que nunca fazem); Rodrigo decide; Carol/Blenda/Julia stakeholders |
| [[reuniao-donas-pauta]] | Pauta 45–60 min com as sócias — MVP day-1, decisões, perguntas |
| [[architecture-cloud-paper]] | Deploy cloud-agnostic, free tier, AWS aprendizado, EKS como exercício |

## Strategic decision (locked — 2026-12-04)

**Rodrigo’s fork:** `vet-lab` **is** the clinic production system for **Mega Vet e Pet / Carol** — not lab-only forever, and not a separate thin production build. Production path = evolve `vet-lab` itself.

**Impossible System stays:** still how hard problems are practiced (concurrency, load, failures, huge datasets; cadence one architecture topic/week). Lab chaos / fabricated failures **never** run against live clinic data — only fictitious data, or an anonymized copy when needed.

## Goals

1. **Clinic production (`vet-lab`)** — Software that supports **Mega Vet e Pet BCJ LTDA** (Parada Modelo, Guapimirim/RJ): agenda, prontuário, vacinas, financeiro, WhatsApp, fluxo B2B de encaminhadores, follow-up pós-alta. Clinic is pre-open (obra/locação em andamento); Rodrigo = head de inovação e tecnologia (escopo de horas/entregas ainda em branco no hub). Repo: `/home/rodrigo/projects/vet-lab` (FastAPI + Postgres + Next.js).
2. **Impossible System (practice layer)** — Renato Augusto’s “projeto impossível” applied *inside* the same product lineage as study/drill, never as live ops. README may still say *not a product* for the practice posture; that does not reopen the production-path fork.

## Dual-frente tension

| Impossible System (practice) | Production (Carol / Mega Vet e Pet) |
|---|---|
| Invent problems; break things on purpose | Stability, LGPD, CFMV, uptime |
| Topic-driven modules; fake data | Clinic-driven MVP; real tutors later |
| Compete with *learning goals* | Compete with mature SaaS (~R$100–400/mês) |
| Safe to kill instances / flood load | Never run lab chaos against clinic data |

**Working rule:** clinic pain creates *study need*; Impossible System experiments stay off live clinic data (fictitious or anonymized copy). Do not merge “fabricate failures” into live clinic ops. Same codebase lineage (`vet-lab`); strict data/environment separation.

## Competitor takeaways

Source note (WSL/phone vault, not under `~/1_Projetos/...`):
`/mnt/c/Users/rodri/CrossDevice/moto g(60) (1)/storage/Documents/Obsidian/1_Projetos/Mega-Vet/megavet-sistema.md`
(+ embedded search screenshot `Screenshot_20261204-163901.png`). Hub clinic: same folder `Mega-Vet.md`. `CONTEXTO_MESTRE_MEGA_VET_E_PET_v2` not readable on this machine (Drive/segundo cérebro; only Recent .lnk).

**Named by Rodrigo:** Loopvet, Simplesvet, Pets in Vet, Nuvem Vet, Vetus, Vetwork.
**Also in his screenshot SERP:** Sispet, ZettaPET, Fly Vet.

What the market implies for the `vet-lab` production path:

- **All-in-one is table stakes** — clínica + petshop/banho e tosa: agenda, prontuário, vacinas, PDV/comanda, estoque, financeiro, comissões, often internação/fiscal as paid modules.
- **WhatsApp is a product feature** — reminders, confirmação, Cloud API; priced as module or per message on several vendors.
- **Compliance sells** — CFMV prontuário + LGPD called out (e.g. Fly Vet); custom build inherits that bar.
- **AI is a differentiator already** — ZettaPET pushes prontuário com IA; building “AI later” is not a moat by itself.
- **Buy is cheap vs full rebuild** — public list prices often ~R$109–400/mês before extras (internação, NF, WhatsApp). Building on `vet-lab` needs clear reasons beyond “we can code it” (clinic-specific gaps below).
- **Clinic-specific gaps SaaS may not nail** — hub asks for: registrar encaminhador + fluxo B2B (referenciado → relatório → alta → retorno ao colega); 2 canais WhatsApp (recepção / internação) com boletim em horário fixo; checklist diário pós-alta. Those remain the strongest *build* candidates inside `vet-lab`.

## Carol clinic as production target

- **Entity:** MEGA VET E PET BCJ LTDA · CNPJ 69.810.240/0001-58 · sócias 1/3: Carol (cirurgia/clínica), Blenda (anestesia/clínica), Julia (gestão/marketing/recepção).
- **Status:** implantação real (imóvel/obra); viabilidade financeira ainda não fechada; 8 critérios de abertura no hub.
- **Tech asks already in sources:** ativos digitais da empresa; WhatsApp dual; sistema com encaminhador + follow-up; CAPEX de TI; domínio `megavetpet.com.br` (nome Mega Vet já usado por terceiro em megavet.com.br).
- **Constraint:** dados reais de tutores só com LGPD; Impossible System practice stays fictitious / off live data.

## Open questions (clarify next)

1. **Buy / hybrid still open for modules?** Core path is build on `vet-lab`; which pieces (if any) stay SaaS/integrate vs native?
2. **What is day-1 MVP** for opening vs Renato’s topic backlog (consistency already started; topics 1–2 missing in README)?
3. **Escopo e horas** do papel de inovação (ainda `___` no hub) — quanto da semana é clínica vs practice/lab drills?
4. **Separation policy (environments)** — same repo with profiles vs two deployments; data must stay split even though production path is `vet-lab`.
5. **Non-negotiables for production** — CFMV prontuário, NF, internação, banho/tosa/PDV: which must exist before opening?
6. **Pull full `CONTEXTO_MESTRE_…_v2` into an accessible path** (Drive sync) so agents stop relying on incomplete CrossDevice copies.

## Source map

| What | Where |
|---|---|
| Lab / production code | `/home/rodrigo/projects/vet-lab` · [[vet-lab-overview]] |
| Competitor scratch + SERP shot | CrossDevice Obsidian `…/1_Projetos/Mega-Vet/megavet-sistema.md` |
| Clinic hub | same folder `Mega-Vet.md` |
| Impossible System concept | Renato Augusto — *Como estudar… sem esquecer* (`docs/canais/renatoaugustotech/…` in youtube-summarize) |
| Meeting / growth notes | `Reuniao-Carol-Plano-Negocios.md`, `Crescimento-Mega-Vet.md`; youtube-summarize `docs/mega-vet/reuniao-carol-2026-11-18.md` (draft caveats) |
