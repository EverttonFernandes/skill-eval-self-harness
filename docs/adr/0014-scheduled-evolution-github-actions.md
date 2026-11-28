# 0014 — Evolução agendada por GitHub Actions

**Status** `Proposed`

## Contexto

A revisão periódica precisa agrupar evidências e respeitar disponibilidade de revisores.

## Decisão

Propor agenda configurável em GitHub Actions após estabilizar execução manual e controles. Preferir uma PR por contexto com ganho comprovado.

## Alternativas consideradas

Executar apenas manualmente ou manter scheduler próprio.

## Justificativa

Reúne execução e revisão no fluxo do repositório sem operar um scheduler dedicado.

## Consequências positivas

Execução repetível e previsível para revisão.

## Consequências negativas

Depende de restrições de runners e providers.

## Riscos

Concorrência, custo e credenciais. Isolar contextos, limitar tentativas e usar privilégios mínimos.

## Requisitos e documentação relacionados

FR-009, NFR-003, NFR-006 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/self-harness-engine.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
