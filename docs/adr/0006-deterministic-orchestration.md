# 0006 — Orquestração determinística

**Status** `Proposed`

## Contexto

Transições, limites e decisões de estado precisam ser previsíveis.

## Decisão

Controlar etapas, retries e orçamento por lógica determinística. Usar LLMs onde síntese ou avaliação semântica trouxer benefício.

## Alternativas consideradas

Delegar todo o controle a um agente ou restringir a evolução a transformações fixas.

## Justificativa

Controle explícito permite verificar limites sem excluir tarefas semânticas.

## Consequências positivas

Testabilidade do fluxo e rastreabilidade de decisões.

## Consequências negativas

Novas transições exigem desenvolvimento e revisão.

## Riscos

Complexidade do controlador. Introduzir estados conforme casos concretos.

## Requisitos e documentação relacionados

FR-004, FR-005, NFR-003 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/self-harness-engine.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
