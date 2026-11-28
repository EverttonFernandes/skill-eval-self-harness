# 0005 — Comparação Champion/Challenger

**Status** `Proposed`

## Contexto

Resultados isolados são sensíveis a mudanças de ambiente e provider.

## Decisão

Comparar a candidata ao Champion sob condições equivalentes. Usar controle justificado para Skills novas.

## Alternativas consideradas

Comparar apenas a uma meta absoluta ou usar uma única execução histórica.

## Justificativa

A comparação controlada ajuda a atribuir diferenças ao conteúdo avaliado.

## Consequências positivas

Evidência de ganhos e regressões para revisão.

## Consequências negativas

Repetir a Baseline eleva latência e custo.

## Riscos

Deriva de ambiente e variabilidade. Registrar condições e invalidar comparações incompatíveis.

## Requisitos e documentação relacionados

FR-003, NFR-002 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/eval-contracts.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
