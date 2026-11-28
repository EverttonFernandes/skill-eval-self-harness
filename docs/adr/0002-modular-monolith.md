# 0002 — Modular Monolith inicial

**Status** `Proposed`

## Contexto

O pipeline compartilha contratos e ainda tem perfil de operação desconhecido.

## Decisão

Propor um Modular Monolith com fronteiras explícitas e execução de material não confiável isolada.

## Alternativas consideradas

Código sem fronteiras ou serviços distribuídos desde o início.

## Justificativa

Chamadas locais simplificam o controle e permitem testar módulos separadamente.

## Consequências positivas

Menor carga operacional e integração inicial direta.

## Consequências negativas

Escala e implantação tendem a ser compartilhadas.

## Riscos

Acoplamento entre módulos. Revisar dependências e extrair fronteiras apenas com evidência.

## Requisitos e documentação relacionados

FR-001, FR-005, NFR-001 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/self-harness-engine.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
