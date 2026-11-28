# Ciclo de vida da Skill

O ciclo inclui revisão central e decisão independente por consumidor. A rejeição de uma candidata preserva o Champion existente.

```mermaid
stateDiagram-v2
  state "Em autoria ou revisão" as Draft
  state "Em avaliação" as Eval
  state "Candidata elegível" as Candidate
  state "Candidata rejeitada" as Rejected
  state "Aprovada para publicação" as Approved
  state "Release publicada" as Published
  state "Release adotada pelo consumidor" as Adopted
  state "Pin anterior restaurado" as Rollback
  [*] --> Draft
  Draft --> Eval: Snapshot válido
  Eval --> Rejected: Gates falham ou evidência insuficiente
  Eval --> Candidate: Gates satisfeitos
  Candidate --> Rejected: Revisão central rejeita
  Rejected --> Draft: Nova proposta
  Candidate --> Approved: HITL 1
  Approved --> Published: Merge e verificação do conteúdo
  Approved --> Draft: Revisão diverge do conteúdo aprovado
  Published --> Adopted: HITL 2 no consumidor
  Adopted --> Rollback: Rollback revisado
```

[System Design](../system-design.md)
