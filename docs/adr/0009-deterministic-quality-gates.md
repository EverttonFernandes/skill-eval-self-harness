# 0009 — Quality Gates determinísticos

**Status** `Proposed`

## Contexto

Evidências incluem métricas com diferentes escalas e sinais semânticos.

## Decisão

Aplicar política versionada a evidência fixa e registrar critérios, decisões e motivos.

## Alternativas consideradas

Voto livre de um LLM ou ranking baseado apenas em métrica agregada.

## Justificativa

Restrições obrigatórias e preferências explícitas tornam trade-offs auditáveis.

## Consequências positivas

Decisões reproduzíveis e proteção para critérios críticos.

## Consequências negativas

A política precisa ser calibrada e mantida.

## Riscos

Thresholds mal calibrados. Validar com experimentos e tratar dados insuficientes como impedimento.

## Requisitos e documentação relacionados

FR-004, NFR-003 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/quality-gates.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
