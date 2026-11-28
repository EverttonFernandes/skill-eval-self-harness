# Ciclo de vida da Skill

**Entradas e precondições.** Um autor autorizado fornece identidade, contexto, versão candidata, frontmatter, metadata de descoberta e ativação, conteúdo, dependências e compatibilidade declarada. O manifesto do contexto relaciona Skills, Evals, fixtures, metadata, versões e changelog, quando aplicáveis.

**Comportamento.** Validar metadata, caminhos, referências, dependências, ciclos e compatibilidade. Estruturar instruções com Progressive Disclosure e Conditional Details. Carregar referências, scripts e assets conforme necessidade. Preferir scripts determinísticos para operações previsíveis. Skills novas podem nascer no repositório central e passam pelos mesmos gates e revisão. A entidade mantém identidade lógica entre revisões.

**Saídas e pós-condições.** A validação emite diagnóstico ou snapshot identificável. Após HITL 1, merge e verificação, publicar Release imutável de Skill e de contexto conforme granularidade a decidir. Manifestos associam versões, hashes, compatibilidade, Skills alteradas, versões de Baseline, Evals, melhorias, gates, limitações, evidências, changelog e aprovação humana. SemVer é a proposta inicial. Canais dependem de necessidade validada. A versão anterior permanece recuperável para rollback.

**Restrições e falhas.** Referência ausente, dependência ambígua, incompatibilidade ou hash divergente bloqueia a etapa. Conflito de versão não permite sobrescrita. Retry de publicação reutiliza a mesma identidade se o conteúdo for idêntico. Atualizar o Champion após publicação confirmada.

**Aceitação.** Uma Skill descoberta pelo contexto carrega apenas detalhes pertinentes. Uma dependência inválida gera diagnóstico e impede avaliação. A Release liga o conteúdo exato à revisão e conserva a capacidade de recuperar o pin anterior.

## Rastreabilidade

FR-001, FR-007, NFR-002 no [PRD](../product/prd.md). ADRs [0001](../adr/0001-centralized-skill-management.md), [0003](../adr/0003-logical-skill-contexts.md), [0011](../adr/0011-immutable-versioned-releases.md).
