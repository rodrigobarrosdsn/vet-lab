---
cursor:
  subagentId: "bc-e1a0012c-c318-5db2-acf4-c407ee914100"
---

# Pauta — reunião com as sócias (Carol, Blenda, Julia)

**Duração:** 45–60 minutos
**Objetivo:** alinhar o que o sistema `vet-lab` precisa no **dia 1 de operação** da Mega Vet e Pet, travar decisões de MVP e listar o que fica para depois.
**Facilitação:** Rodrigo (inovação/tecnologia)
**Participantes:** Carol (cirurgia/clínica), Blenda (anestesia/clínica), Julia (gestão/marketing/recepção)
**Produto:** sistema próprio sobre `vet-lab` (não lab-only) — ver [[project-context]]

Documento pronto para enviar/usar. Relacionado: [[ai-agent-team]] · [[architecture-cloud-paper]]

---

## Antes da reunião (5 min de prep)

- Confirmar se a clínica ainda está em fase de obra/implantação (sem data rígida de abertura).
- Levar 1 tela ou lista simples do que já existe no `vet-lab` (agenda/API) vs o que é intenção.
- Deixar claro: **WhatsApp fica fora do MVP day-1** (pode entrar depois).
- Não discutir preços de SaaS concorrentes em profundidade — só se pedirem (“por que construir?”).

---

## Agenda (45–60 min)

### 1. Abertura e meta (5 min)

**Meta da reunião:** sair com MVP day-1 escrito e decisões travadas (ou explicitamente adiadas).

Rodrigo explica em 1 minuto:
- Vamos **construir/evoluir** o sistema da clínica em cima do `vet-lab`.
- Time de entrega é de **agentes de IA**; decisões finais são do Rodrigo; vocês validam o que a clínica precisa.
- Dados reais de tutores só com cuidado LGPD; ambiente de teste separado.

**Pergunta de check:** “Tem alguma urgência de abertura que mude o que precisa existir no dia 1?”

---

### 2. Objetivos do sistema (8–10 min)

Alinhar **para que** o software existe no dia 1:

| Objetivo | Confirmar com as sócias |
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

Espaço para anotar na hora:

```
D1:
D2:
D3:
D4:
D5:
D6:
D7 (ordem):
```

---

### 5. Perguntas para as sócias (8–10 min)

Usar só as que ainda não foram respondidas em D1–D7.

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
8. As três sócias precisam de perfil admin? Alguém só “vê agenda”?
9. Estagiário / plantonista futuro: mesmo perfil de clínico?

**Fora do day-1 (só priorizar)**
10. Entre WhatsApp, prontuário, financeiro e fluxo de encaminhador — o que dói mais se atrasar 60–90 dias?

---

### 6. Próximos passos (5 min)

| O quê | Quem | Quando |
|---|---|---|
| Publicar ata com D1–D7 | Rodrigo | até 48h |
| Backlog day-1 no time de agentes | Rodrigo + PO agente | na sequência |
| Wireframes/listas de campos (tutor, pet, consulta, nota CRM) | Time IA | sprint seguinte |
| Nova sync curta (15–20 min) só se sobrar decisão aberta | Todos | a combinar |
| WhatsApp / encaminhador / prontuário | Backlog pós-MVP | após day-1 estável |

**Encerramento:** repetir em voz alta o MVP day-1 e o que ficou de fora.

---

## Texto curto para enviar no grupo (copiar/colar)

```
Oi Carol, Blenda e Julia — segue a pauta da nossa reunião de 45–60 min sobre o sistema da clínica.

Objetivo: travar o MVP do dia 1.
Proposta day-1: equipe com permissões (RBAC), cadastro de clientes/pets, agenda, CRM básico.
Fora do day-1: WhatsApp (entra depois), NF, internação, PDV etc.

Vamos decidir papéis de acesso, quem opera agenda/cadastro, e a ordem do que vem depois.
Podem ler a pauta e já anotar o que não pode faltar na abertura.
```

---

## Pós-reunião (checklist do Rodrigo)

- [ ] Ata com decisões D1–D7
- [ ] Atualizar [[project-context]] (MVP day-1 e open questions fechadas)
- [ ] Alimentar backlog do [[ai-agent-team]]
- [ ] Não prometer WhatsApp no day-1 se a decisão foi “fora”
