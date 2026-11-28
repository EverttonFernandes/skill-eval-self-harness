# 0008 — Independência de avaliação e otimização

**Status** `Proposed`

## Contexto

O gerador de candidatas tem incentivo para explorar a forma de pontuação.

## Decisão

Separar papéis, permissões e entradas. O otimizador modifica a candidata e consome diagnósticos autorizados. O avaliador controla a medição.

## Alternativas consideradas

Usar um único agente para editar e julgar ou separar papéis só no prompt.

## Justificativa

Uma fronteira de execução reduz influência direta sobre resultados.

## Consequências positivas

Evidências revisáveis de origem conhecida.

## Consequências negativas

Coordenação e transferência de dados precisam de contratos.

## Riscos

Correlação de vieses do grader. Usar validação determinística quando possível e calibrar julgamento semântico.

## Requisitos e documentação relacionados

FR-002, FR-005, NFR-001 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/eval-contracts.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
