# Handoff — próximo chat (2026-12-06)

Contexto da sessão anterior estourado. Use estes arquivos como âncora.

## Onde está o trabalho

| Item | Estado | Onde |
| --- | --- | --- |
| Site institucional Mega Vet | Shipped (SEO, blog, favicon); DNS A/CNAME ok; HTTPS depende cert Vercel | repositório privado `megavetpet` (fora do vet-lab desde 17/12/2026), domínio `megavetpet.com.br`, Vercel `megavetpet-site` |
| `staff-rbac` | **26/26 Done** | branch `feat/staff-rbac`, `.specs/features/staff-rbac/` |
| `tutors-pets` | Spec **draft** (não aprovado); Q1–Q8 abertas | `.specs/features/tutors-pets/spec.md` |
| `agenda` / `crm-basic` | Ainda não especificados | AD-007 |

## Pesquisa concorrentes (pedido desta sessão)

- **Relatório:** [`docs/megavet-lab/concorrentes-simplesvet-top3.md`](concorrentes-simplesvet-top3.md) (cópia também em `reports/Concorrentes SaaS vet BR.md`)
- **Notas:** `research_notes/Concorrentes SaaS vet BR/` — `simplesvet.md`, `vetus.md`, `nuvemvet.md`, `atendevet.md`
- Quatro analisados: **SimplesVet** + **Vetus** + **NuvemVet** + **AtendeVet**

## Tutors-pets — perguntas em aberto (responder para aprovar spec)

1. Vínculo tutor↔pet: **rec 1:N**
2. Campos tutor além nome+fone: **rec email + notes**
3. Campos pet: **rec breed, sex, birthdate, notes**
4. Espécie: **rec enum dog\|cat\|other**
5. Delete: **rec soft is_active**
6. Telefone único no tenant: **rec não**
7. Busca: **rec tutors q nome\|fone; pets via tutor**
8. UI day-1: **rec telas Tutores estilo /staff**

## Decisões úteis

Ver `.specs/STATE.md` (AD-001…AD-015). Skill: tlc-spec-driven em `.cursor/skills/tlc-spec-driven/`.

## Próximo passo sugerido

1. Ler relatório de concorrentes.
2. Responder Q1–Q8 tutors-pets (ou `ok` nas recs).
3. Aprovar spec → Design → Tasks → Execute.
