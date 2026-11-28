# 0007 — Proteção de contratos e datasets

**Status** `Proposed`

## Contexto

Candidatas podem explorar acesso a fixtures, políticas ou respostas esperadas.

## Decisão

Versionar contratos e políticas sob controle de curadores e reservar held-out datasets ao avaliador autorizado.

## Alternativas consideradas

Compartilhar todo o dataset com o otimizador ou restringir acesso apenas por convenção.

## Justificativa

Isolamento protege a independência da evidência.

## Consequências positivas

Menor chance de manipulação e vazamento.

## Consequências negativas

Diagnóstico e reprodução exigem acesso controlado.

## Riscos

Vazamento por logs ou diagnósticos. Restringir saídas e auditar acesso.

## Requisitos e documentação relacionados

FR-002, NFR-001 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/eval-contracts.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
