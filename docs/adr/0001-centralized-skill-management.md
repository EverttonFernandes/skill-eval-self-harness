# 0001 — Gestão centralizada de Skills

**Status** `Proposed`

## Contexto

Cópias por projeto dispersam correções e dificultam associar comportamento a versões.

## Decisão

Manter autoria, catálogo e histórico em um repositório central com consumo explícito de Releases.

## Alternativas consideradas

Manter cópias independentes por projeto ou federar catálogos desde o início.

## Justificativa

A fonte central permite relacionar evidência, conteúdo distribuído e ownership.

## Consequências positivas

Reúso e rastreabilidade comuns.

## Consequências negativas

A revisão central demanda coordenação.

## Riscos

Gargalo de manutenção. Delegar revisão por contexto e medir a fila.

## Requisitos e documentação relacionados

FR-001, FR-007, FR-008 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/skill-lifecycle.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
