# 0004 — Evolução de Skills orientada por Evals

**Status** `Proposed`

## Contexto

Uma edição plausível pode introduzir regressões ou ter ganho incerto.

## Decisão

Usar contratos comportamentais versionados e manter a versão aprovada sem melhoria demonstrada.

## Alternativas consideradas

Revisão manual isolada ou otimização por impressão qualitativa.

## Justificativa

Resultados comparáveis ligam cada mudança a comportamento observado.

## Consequências positivas

Histórico para revisão e proteção dos cenários avaliados.

## Consequências negativas

Autoria e manutenção de Evals consomem esforço.

## Riscos

Cobertura estreita favorece overfitting. Registrar limitações e manter held-out datasets.

## Requisitos e documentação relacionados

FR-002, FR-005, NFR-002 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/eval-contracts.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
