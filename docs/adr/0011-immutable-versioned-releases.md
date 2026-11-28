# 0011 — Releases imutáveis e versionadas

**Status** `Proposed`

## Contexto

Dependências mutáveis impedem reproduzir estados anteriores.

## Decisão

Publicar Releases de Skill e contexto com SemVer proposto, manifestos e hashes. Validar granularidade e armazenamento em QA-01.

## Alternativas consideradas

Distribuir snapshots da branch principal ou versões mutáveis por canal.

## Justificativa

Identidade estável permite pinning, integridade e rollback.

## Consequências positivas

Auditoria histórica e estado reproduzível.

## Consequências negativas

Retenção e coordenação entre versões exigem políticas.

## Riscos

Sobrescrita ou perda de artefato. Impedir conflito de versão e validar recuperação.

## Requisitos e documentação relacionados

FR-007, FR-008, NFR-002 no [PRD](../product/prd.md). Consulte [a especificação relacionada](../specifications/skill-lifecycle.md), o [System Design](../architecture/system-design.md) e o [roadmap](../roadmap/implementation-plan.md).
