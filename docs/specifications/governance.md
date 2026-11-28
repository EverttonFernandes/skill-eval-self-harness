# Governança de publicação e adoção

**Entradas e precondições.** HITL 1 recebe uma candidata elegível e evidência completa. HITL 2 recebe uma Release já publicada e uma atualização autorizada para o projeto consumidor.

**Comportamento.** A PR central inclui alterações, métricas de Baseline e candidata, regressões, evidência, changelog, compatibilidade, resultados dos gates, riscos e limitações. Um maintainer central aprova a revisão exata. Após merge autorizado, verificar conteúdo e emitir Release imutável. A publicação torna a Release descobrível. A PR consumidora é independente, identifica versões e escopo afetado e exige aprovação de maintainer consumidor.

**Saídas e pós-condições.** Registrar a aprovação, revisão e evidência para HITL 1 e o pin e a revisão consumidora para HITL 2. Liberação do conteúdo central e alteração do estado consumidor são efeitos de operações distintas.

**Restrições e falhas.** Preparar PR não equivale a aprovação. Merge automático fica desabilitado por padrão. Mudanças no conteúdo autorizado exigem revisão renovada e revalidação das evidências afetadas. Ausência ou rejeição de aprovação preserva o estado anteriormente vigente.

**Aceitação.** Uma Release publicada sem ação do consumidor não altera o projeto. Uma PR pendente não aciona publicação nem adoção. Divergência entre conteúdo avaliado e aprovado bloqueia liberação.

## Rastreabilidade

FR-006, FR-007, FR-008, NFR-001 no [PRD](../product/prd.md). ADRs [0010](../adr/0010-human-governed-publication.md), [0011](../adr/0011-immutable-versioned-releases.md), [0012](../adr/0012-on-demand-consumer-adoption.md).
