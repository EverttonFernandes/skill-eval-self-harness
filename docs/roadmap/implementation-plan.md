# Roadmap de implementação

A sequência é proposta e cada etapa começa após revisão de suas dependências. O [PRD](../product/prd.md) define os requisitos. Segurança, testabilidade, rastreabilidade e observabilidade mínima são transversais. Cada etapa deve verificar seus critérios, incluir testes adequados na implementação futura, atualizar documentação e registrar limitações e evidências de revisão.

Os milestones 1 e 2 entregam validação estrutural e evidência comportamental local. Os milestones 3 e 4 permitem validar políticas com candidatas manuais. A primeira automação autônoma pode então operar em ambiente controlado antes da integração com publicação e distribuição. O milestone 9 depende da validação manual dos fluxos que automatiza. Hardening no milestone 10 complementa proteções presentes desde a primeira execução.

O Milestone 4 está em revisão com evidência offline. O maintainer delimitou a decisão A à instrumentação local. A decisão B, que inclui o piloto com LangChain e a coleta de dados reais para calibração, fica adiada para uma possível v2 ou futura adoção corporativa. O [MVP Checklist](mvp-checklist.md) registra evidências e pendências. O avanço ao Milestone 5 depende de aprovação explícita.

## Milestone 0 — Fundação do projeto e arquitetura

- **Objetivo** — Estabelecer a base documental e metodológica.
- **Escopo** — Definir visão, requisitos, arquitetura, governança e plano incremental.
- **Dependências** — Nenhuma.
- **Entregáveis** — READMEs bilíngues, PRD, System Design, diagramas, ADRs, Specifications e Development Harness.
- **Aceitação** — A documentação explicita o estado planejado e permite seguir requisitos até critérios e marcos.
- **Riscos** — Confundir propostas com decisões aprovadas.
- **Definition of Done** — Conferir estrutura, idioma, links, diagramas e rastreabilidade. Obter aprovação do maintainer para iniciar o milestone seguinte.
- **Rastreabilidade** — FR-001 a FR-009, NFR-001 a NFR-006. ADRs [0015](../adr/0015-incremental-architecture.md).

## Milestone 1 — Gestão de Skills e estrutura de contextos

- **Objetivo** — Validar o modelo de autoria e descoberta.
- **Escopo** — Estrutura inicial, metadata, manifestos, referências, dependências e validação.
- **Dependências** — 0 e aprovação dos ADRs aplicáveis.
- **Entregáveis** — Uma Skill representativa e validação estrutural determinística. Consulte o [contrato implementado](../specifications/skill-lifecycle.md#contrato-estrutural-do-milestone-1) e as evidências no [MVP Checklist](mvp-checklist.md).
- **Aceitação** — Um manifesto válido permite descoberta e referências inválidas são diagnosticadas.
- **Riscos** — Acoplar agrupamento de conhecimento à implantação.
- **Definition of Done** — Verificar descoberta, metadata, colisões e ciclos em fixtures locais. Documentar convenções aprovadas.
- **Rastreabilidade** — FR-001, NFR-001. ADRs [0001](../adr/0001-centralized-skill-management.md), [0002](../adr/0002-modular-monolith.md), [0003](../adr/0003-logical-skill-contexts.md).

## Milestone 2 — Contratos e Eval Engine determinístico

- **Objetivo** — Medir comportamento em cenários controlados.
- **Escopo** — Contratos JSON, prompts, respostas sintéticas, assertions determinísticas em Python e evidência estruturada. Assertions semânticas são declaradas para integração futura.
- **Dependências** — 1.
- **Entregáveis** — Executor local integrado ao catálogo, schemas de contrato, respostas e resultado, e evidências com fixtures sintéticas. Veja a [Specification](../specifications/eval-contracts.md#contrato-executável-do-milestone-2).
- **Aceitação** — A mesma fixture objetiva gera classificações consistentes e evidência rastreável. O motor lê contratos sob controle do avaliador e trata respostas como dados.
- **Riscos** — Manipulação ou baixa representatividade de fixtures.
- **Definition of Done** — Validar aprovação e reprovação objetivas, pendência semântica, rejeição de insumos inválidos e identificação dos insumos. Definir permissões para held-out datasets antes do uso desses dados.
- **Rastreabilidade** — FR-002, NFR-001. ADRs [0004](../adr/0004-eval-driven-evolution.md), [0007](../adr/0007-protected-evaluation-contracts.md), [0008](../adr/0008-independent-evaluation-and-optimization.md).

## Milestone 3 — Benchmarking e Champion/Challenger

- **Objetivo** — Comparar candidatas com controles adequados.
- **Escopo** — Baselines, repetições, comparabilidade, adapter experimental e evidências.
- **Dependências** — 2.
- **Entregáveis** — Benchmark com resultados pareados e diagnóstico de variabilidade.
- **Aceitação** — Uma Skill nova usa controle justificado. Uma existente usa o Champion.
- **Riscos** — Deriva de ambiente, variabilidade e custo.
- **Definition of Done** — Executar benchmark em condições registradas e rejeitar comparação incompatível. Registrar lacunas do adapter.
- **Rastreabilidade** — FR-003, NFR-002, NFR-004. ADRs [0005](../adr/0005-champion-challenger.md), [0013](../adr/0013-provider-agnostic-architecture.md).

## Milestone 4 — Quality Gates e Promotion Policies

- **Objetivo** — Decidir promoção com regras reproduzíveis.
- **Escopo** — Políticas configuráveis, métricas obrigatórias e regras de trade-off.
- **Dependências** — 3.
- **Entregáveis** — Quality Gate Engine, política piloto versionada e evidência de decisões controladas. Veja a [Specification](../specifications/quality-gates.md#contratos-executáveis-do-milestone-4).
- **Aceitação** — Mesma evidência e política geram a mesma decisão. Violações críticas e dados insuficientes bloqueiam avanço.
- **Riscos** — Calibrar política com amostra estreita.
- **Definition of Done** — Revisar política piloto, casos limítrofes, custos e motivos de decisão antes de ampliar o uso.
- **Rastreabilidade** — FR-004, NFR-003. ADRs [0006](../adr/0006-deterministic-orchestration.md), [0009](../adr/0009-deterministic-quality-gates.md).

## Milestone 5 — Self-Harness Engine autônomo

- **Objetivo** — Gerar melhorias para Skills existentes com limites verificáveis.
- **Escopo** — Loop de exploração, avaliação independente, orçamento, retries e geração de resultado elegível para publicação.
- **Dependências** — 4.
- **Entregáveis** — Engine executável em ambiente controlado e relatório de evidência.
- **Aceitação** — Sem ganho ou ao atingir limite, encerrar com evidência e manter Champion.
- **Riscos** — Excesso de custo e vazamento entre avaliador e otimizador.
- **Definition of Done** — Demonstrar execução limitada, falhas isoladas e rastreamento desde a candidata ao resultado.
- **Rastreabilidade** — FR-005, NFR-001, NFR-003, NFR-006. ADRs [0004](../adr/0004-eval-driven-evolution.md), [0006](../adr/0006-deterministic-orchestration.md), [0007](../adr/0007-protected-evaluation-contracts.md), [0008](../adr/0008-independent-evaluation-and-optimization.md).

## Milestone 6 — Publicação governada por humanos

- **Objetivo** — Tornar propostas revisáveis sob HITL 1.
- **Escopo** — Preparação de PR central, evidências e aprovação da revisão exata.
- **Dependências** — 5.
- **Entregáveis** — Workflow de proposta e revisão central, com merge autorizado.
- **Aceitação** — Elegibilidade prepara PR. Alteração do conteúdo invalida aprovação anterior.
- **Riscos** — Sobrecarga de revisão e credenciais excessivas.
- **Definition of Done** — Verificar aprovação, rejeição e mudança de conteúdo. A emissão de Releases entra no milestone 7.
- **Rastreabilidade** — FR-006, NFR-001, NFR-002. ADRs [0010](../adr/0010-human-governed-publication.md).

## Milestone 7 — Skill Registry e Releases imutáveis

- **Objetivo** — Entregar versões rastreáveis e recuperáveis.
- **Escopo** — Registro, versionamento, publicação, changelog, Recovery e verificação de hash.
- **Dependências** — 6.
- **Entregáveis** — Release Manifests, histórico de Champions e descoberta por versão.
- **Aceitação** — Uma Release aprovada pode ser recuperada por identidade e verificada contra o manifesto.
- **Riscos** — Sobrescrita, publicação parcial e perda de artefatos.
- **Definition of Done** — Demonstrar retry seguro, recusa de conflito e recuperação de conteúdo anterior.
- **Rastreabilidade** — FR-007, NFR-002. ADRs [0001](../adr/0001-centralized-skill-management.md), [0010](../adr/0010-human-governed-publication.md), [0011](../adr/0011-immutable-versioned-releases.md).

## Milestone 8 — Distribuição e CLI para consumidores

- **Objetivo** — Permitir adoção isolada e reversível.
- **Escopo** — Subscriptions, pins, CLI, manifesto, lockfile, materialização, HITL 2 e rollback.
- **Dependências** — 7.
- **Entregáveis** — Fluxos determinísticos de consulta, instalação, atualização e rollback.
- **Aceitação** — O consumidor aprova independentemente e mantém a branch atual e alterações locais intactas.
- **Riscos** — Incompatibilidade entre sistemas operacionais e colisões.
- **Definition of Done** — Validar atualização e rollback em projetos representativos, incluindo falhas de integridade e de compatibilidade.
- **Rastreabilidade** — FR-008, NFR-005. ADRs [0011](../adr/0011-immutable-versioned-releases.md), [0012](../adr/0012-on-demand-consumer-adoption.md).

## Milestone 9 — Automação agendada de CI/CD

- **Objetivo** — Operar evolução periódica com revisão previsível.
- **Escopo** — Workflows de validação, Evals, agenda, gates, publicação e descoberta opcional.
- **Dependências** — 6, 7 e 8 para integração completa.
- **Entregáveis** — Workflows de GitHub Actions com limites e evidências.
- **Aceitação** — Somente contextos elegíveis geram PR central. Falha localizada, concorrência e orçamento respeitam a política.
- **Riscos** — Restrições de provider, credenciais e sobreposição de execuções.
- **Definition of Done** — Validar disparos autorizados, isolamento, ausência de merge automático por padrão e ausência de adoção automática.
- **Rastreabilidade** — FR-009, FR-006, FR-007, FR-008, NFR-001, NFR-003. ADRs [0010](../adr/0010-human-governed-publication.md), [0012](../adr/0012-on-demand-consumer-adoption.md), [0014](../adr/0014-scheduled-evolution-github-actions.md).

## Milestone 10 — Observabilidade, hardening e Evals avançados

- **Objetivo** — Ampliar capacidade de diagnóstico e confiança nas avaliações.
- **Escopo** — Análise estatística aprofundada, Integration Evals, métricas de custo e hardening baseado em evidências.
- **Dependências** — 3 e 5 para histórico de avaliações, 8 e 9 para cobertura operacional integrada.
- **Entregáveis** — Relatórios históricos, medidas de segurança revisadas e cenários integrados.
- **Aceitação** — Operador consegue identificar regressões, variabilidade e Skills com custo de evolução desproporcional.
- **Riscos** — Coleta excessiva e custo de benchmarks.
- **Definition of Done** — Demonstrar trilha de decisões, retenção aprovada e regressões cobertas em ambientes representativos.
- **Rastreabilidade** — FR-002, FR-003, NFR-001, NFR-002, NFR-003, NFR-006. ADRs [0004](../adr/0004-eval-driven-evolution.md), [0007](../adr/0007-protected-evaluation-contracts.md), [0013](../adr/0013-provider-agnostic-architecture.md), [0015](../adr/0015-incremental-architecture.md).


## Aceitação integrada do MVP

Os critérios abaixo complementam os marcos existentes. O sequenciamento proposto coloca a segunda Skill e a validação Multi-Skill após o piloto de evolução. A escolha da segunda Skill e a autorização de leitura/importação para integração futura cabem ao maintainer.

| Critérios | Marcos propostos | Prova de aceitação |
| --- | --- | --- |
| MVP-024 | 5 | Evoluir a primeira Skill por um loop limitado com Benchmark Report e decisão rastreada. |
| MVP-025 e MVP-026 | 5–7 | Criar a segunda Skill junto aos seus Evals e validar coexistência, Trigger Evals positivos e negativos e End-to-End Evals com Expected Outputs. |
| MVP-027 e MVP-028 | 5–8 | Importar Skills existentes do Clinic AI com autorização e preservar origem. Demonstrar evolução autônoma da cópia integrada. |
| MVP-029 | 6–7 | Publicar versões imutáveis com aprovação humana vinculada ao conteúdo. |
| MVP-030 e MVP-031 | 8 | Demonstrar adoção opcional de Skills globais e específicas pelo Clinic AI e rollback para versões anteriores. |
