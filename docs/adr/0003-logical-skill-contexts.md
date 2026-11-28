# 0003 — Organização em Logical Contexts

**Status** `Proposed`

## Contexto

Skills variam por tecnologia, projeto e ownership.

## Decisão

Agrupar por contexto lógico com identidade, manifesto e responsáveis. Compartilhar Eval Engine e Self-Harness Engine.

## Alternativas consideradas

Catálogo plano com tags ou pipelines separados por contexto.

## Justificativa

Contextos tornam explícitas as unidades de descoberta e assinatura.

## Consequências positivas

Novos agrupamentos podem ser adicionados sem alterar a infraestrutura comum.

## Consequências negativas

Dependências cruzadas exigem validação.

## Riscos

Colisões e ciclos. Detectar ambiguidade e exigir resolução explícita.

## Requisitos e documentação relacionados

FR-001, FR-008 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/skill-lifecycle.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
