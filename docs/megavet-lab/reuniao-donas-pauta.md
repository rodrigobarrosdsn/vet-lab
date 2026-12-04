---
cursor:
  subagentId: "bc-e1a0012c-c318-5db2-acf4-c407ee914100"
---

# Pauta — reunião com Carol (sócia / clínica)

**Duração:** 45–60 minutos
**Objetivo:** alinhar o que o SaaS `vet-lab` precisa no **dia 1 de operação** da Mega Vet e Pet (**cliente/tenant âncora**), travar decisões de MVP e listar o que fica para depois.
**Facilitação:** Rodrigo (inovação/tecnologia)
**Participantes desta reunião:** **Rodrigo + Carol** apenas (Blenda e Julia **não** entram nesta sync).
**Produto vs cliente:** `vet-lab` = produto/SaaS; **Mega Vet e Pet = cliente/tenant** — ver [[project-context]]. Site institucional Mega Vet ≠ app (deploys independentes).

Documento pronto para enviar/usar. Relacionado: [[ai-agent-team]] · [[architecture-cloud-paper]]

---

## Antes da reunião (5 min de prep)

- Confirmar se a clínica ainda está em fase de obra/implantação (sem data rígida de abertura).
- Levar 1 tela ou lista simples do que já existe no `vet-lab` (agenda/API) vs o que é intenção.
- Deixar claro: **WhatsApp fica fora do MVP day-1** (pode entrar depois).
- Não discutir preços de SaaS concorrentes em profundidade — só se pedirem (“por que construir?”).
- Lembrar restrições de infra já travadas com Rodrigo: **deploy inicial gratuito do sistema**; **domínio institucional** (site Mega Vet) sob responsabilidade dele; **site institucional ≠ app** — deploys independentes; Mega Vet = cliente do `vet-lab`.

---

## Agenda (45–60 min)

### 1. Abertura e meta (5 min)

**Meta da reunião:** sair com MVP day-1 escrito e decisões travadas (ou explicitamente adiadas).

Rodrigo explica em 1 minuto:
- O **`vet-lab` é o produto/SaaS**; a Mega Vet e Pet é o **cliente/tenant** (lead).
- Site institucional Mega Vet e o sistema são **coisas diferentes**, com **deploys independentes**.
- Time de entrega é de **agentes de IA**; decisões finais são do Rodrigo; Carol valida o que a clínica precisa.
- Dados reais de tutores só com cuidado LGPD; ambiente de teste separado.
- Custo de servidor do sistema: Rodrigo cobre; início com **deploy free**. Domínio **institucional**: Rodrigo levanta e resolve.

**Pergunta de check:** “Tem alguma urgência de abertura que mude o que precisa existir no dia 1?”

---

### 2. Objetivos do sistema (8–10 min)

Alinhar **para que** o software existe no dia 1:

| Objetivo | Confirmar com Carol |
|---|---|
| Operar agenda sem papel/WhatsApp improvisado | Quem marca, quem confirma, quem remarca? |
| Cadastro de clientes/tutores + pets | Campos mínimos no dia 1? |
| Equipe com papéis (RBAC) | Recepção ≠ veterinária ≠ gestão |
| CRM básico | O que é “básico”: anotações, próximo contato, origem do lead? |
| Fora do day-1 | WhatsApp automático, NF, internação, PDV/banho-tosa, IA no prontuário |

**Frase-guia:** *No dia 1 queremos que a recepção e o clínico trabalhem no mesmo sistema, com permissões claras — sem depender de planilha paralela.*

---

### 3. MVP day-1 — proposta para travar (12–15 min)

#### Incluso no day-1

1. **Staff + RBAC** — usuários da clínica, login, papéis mínimos (ex.: admin/gestão, recepção, clínico).
2. **Clientes (tutores) + animais** — cadastro, busca, vínculo tutor↔pet.
3. **Agenda / scheduling** — marcar, remarcar, cancelar, ver dia/semana; evitar double-booking básico.
4. **CRM básico** — origem do contato, status simples (lead / ativo / inativo), notas e próximo follow-up manual.

#### Explicitamente fora do day-1

- **WhatsApp** (API, lembretes, 2 canais recepção/internação)
- Prontuário CFMV completo, vacinas avançadas, financeiro/NF, estoque, PDV, internação, boletim automático, fluxo B2B encaminhador end-to-end

*(Esses itens entram no backlog “pós day-1 / abertura”; não são esquecidos.)*

**Decisão pedida:** “Concordam com incluso / fora acima? O que dói demais se faltar no dia 1?”

---

### 4. Decisões a travar nesta reunião (10–12 min)

Marcar **Sim / Não / Depois** em cada item:

| # | Decisão | Opções / nota |
|---|---|---|
| D1 | MVP day-1 = staff+RBAC + clientes + agenda + CRM básico; WhatsApp fora | Confirmar |
| D2 | Papéis mínimos de usuário no dia 1 | Quais nomes oficiais? |
| D3 | Quem é “dono” operacional do cadastro e da agenda | Julia? Recepção futura? |
| D4 | Agenda: só clínica ou já petshop/banho? | Recomendação: **só clínica** no day-1 |
| D5 | CRM: o que conta como lead vs cliente ativo | Definição em 1 frase |
| D6 | Dados de teste vs dados reais — quando migrar tutores reais | Só após LGPD mínimo + ambiente prod |
| D7 | Prioridade pós-MVP (ordenar top 3) | Ex.: encaminhador B2B, WhatsApp, prontuário, financeiro |
| D8 | Domínio institucional vs app; Mega Vet = cliente | Site institucional (domínio Mega Vet, Rodrigo) **≠** app `vet-lab` (deploys independentes). Confirmar nome/`megavetpet.com.br`. Hospedar site-por-tenant no produto = **depois**, não day-1 |
| D9 | Hosting inicial free do **sistema**; custo com Rodrigo | Informar; não pedir CAPEX de TI da clínica no início |

Espaço para anotar na hora:

```
D1:
D2:
D3:
D4:
D5:
D6:
D7 (ordem):
D8 (domínio / URLs):
D9 (hosting):
```

---

### 5. Perguntas para Carol (8–10 min)

Usar só as que ainda não foram respondidas em D1–D9.

**Operação**
1. No primeiro mês aberto, quantas pessoas usam o sistema ao mesmo tempo (ordem de grandeza)?
2. Consulta é marcada só pela recepção ou o clínico também agenda?
3. Precisam de encaixe / encaixe urgente / retorno com regra diferente já no day-1?
4. Há convênio ou só particular no começo?

**Cadastro / CRM**
5. Quais dados são obrigatórios do tutor no day-1 (CPF? endereço? Instagram?)?
6. Como chega o cliente hoje (indicação, Instagram, Google, encaminhador)? Queremos registrar isso já?
7. Follow-up pós-consulta: manual no CRM no day-1 basta?

**Papéis e acesso**
8. Carol (e depois Blenda/Julia) precisam de perfil admin? Alguém só “vê agenda”?
9. Estagiário / plantonista futuro: mesmo perfil de clínico?

**Domínio / presença digital (institucional vs app)**
10. Site institucional Mega Vet e o sistema (`vet-lab`) ficam em **deploys e URLs distintas** — ok? Preferência de hosts (ex. site em `megavetpet.com.br`, app em host próprio)? Confirmar que Mega Vet é **cliente** do SaaS, não o nome do produto.

**Fora do day-1 (só priorizar)**
11. Entre WhatsApp, prontuário, financeiro e fluxo de encaminhador — o que dói mais se atrasar 60–90 dias?

---

### 6. Próximos passos (5 min)

| O quê | Quem | Quando |
|---|---|---|
| Publicar ata com D1–D9 | Rodrigo | até 48h |
| Backlog day-1 no time de agentes | Rodrigo + PO agente | na sequência |
| Wireframes/listas de campos (tutor, pet, consulta, nota CRM) | Time IA | sprint seguinte |
| Levantar/registrar domínio institucional Mega Vet + DNS (site ≠ app) | Rodrigo | na sequência |
| Staging do **sistema** em deploy free (independente do site) | Rodrigo + time IA | após DNS mínimos |
| Sync curta com Blenda/Julia se precisar validar papéis/agenda | A combinar | só se Carol pedir |
| WhatsApp / encaminhador / prontuário | Backlog pós-MVP | após day-1 estável |

**Encerramento:** repetir em voz alta o MVP day-1 e o que ficou de fora.

---

## Texto curto para enviar à Carol (copiar/colar)

```
Oi Carol — segue a pauta da nossa reunião de 45–60 min (só nós duas nesta sync) sobre o sistema da clínica.

Objetivo: travar o MVP do dia 1.
Proposta day-1: equipe com permissões (RBAC), cadastro de clientes/pets, agenda, CRM básico.
Fora do day-1: WhatsApp (entra depois), NF, internação, PDV etc.

O vet-lab é o produto/SaaS; a Mega Vet é cliente/tenant. Site institucional e sistema são separados (deploys independentes). Domínio institucional eu resolvo.
Deploy inicial gratuito do sistema; custo de servidor fica comigo.

Podem ler a pauta e já anotar o que não pode faltar na abertura.
```

---

## Pós-reunião (checklist do Rodrigo)

- [ ] Ata com decisões D1–D9
- [ ] Atualizar [[project-context]] (MVP day-1 e open questions fechadas)
- [ ] Alimentar backlog do [[ai-agent-team]]
- [ ] Não prometer WhatsApp no day-1 se a decisão foi “fora”
- [ ] Registrar domínio institucional vs app (Mega Vet = cliente; deploys independentes) em [[architecture-cloud-paper]]
