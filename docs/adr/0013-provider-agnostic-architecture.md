# 0013 — Arquitetura independente de provider

**Status** `Proposed`

## Contexto

Providers divergem em permissões, autenticação, métricas e cobrança.

## Decisão

Definir fronteira de adapter conforme casos reais e declarar capacidades e lacunas de cada integração.

## Alternativas consideradas

Acoplar o engine a um provider ou generalizar uma interface extensa antecipadamente.

## Justificativa

Contratos pequenos protegem política e fluxo de mudanças de integração.

## Consequências positivas

Permite substituição e testes com executor controlável.

## Consequências negativas

Adaptações e métricas podem ter fidelidade desigual.

## Riscos

Comparações inválidas entre ambientes. Registrar origem e capacidade de cada execução.

## Requisitos e documentação relacionados

FR-003, NFR-004 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/eval-contracts.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
