# 0012 — Adoção sob demanda pelo consumidor

**Status** `Proposed`

## Contexto

Projetos têm janelas e restrições distintas para atualizações.

## Decisão

Descobrir Releases sob demanda ou opt-in e preparar atualização isolada com HITL 2.

## Alternativas consideradas

Propagar atualizações automaticamente ou copiar arquivos manualmente.

## Justificativa

O consumidor controla a decisão e protege seu estado local.

## Consequências positivas

Adoção rastreável, compatível e reversível.

## Consequências negativas

Consumidores podem permanecer em versões antigas.

## Riscos

Conflito de pins ou sobreposição de Skills. Validar antes de gerar proposta.

## Requisitos e documentação relacionados

FR-008, NFR-005 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/distribution.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
