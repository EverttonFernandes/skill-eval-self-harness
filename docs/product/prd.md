# Requisitos do produto

## Atores e casos de uso

| Ator | Caso de uso | Resultado esperado |
| --- | --- | --- |
| Autor de Skills | Registrar uma Skill nova ou editar uma existente | Artefato identificável, validado e avaliado |
| Curador de Evals | Versionar contratos, fixtures e políticas | Avaliações reproduzíveis com acesso controlado |
| Self-Harness Engine | Gerar e comparar candidatas | Evidências e proposta de promoção quando elegível |
| Maintainer central | Revisar proposta e autorizar publicação | Aprovação auditável associada à versão publicada |
| Maintainer consumidor | Descobrir, adotar ou reverter uma Release | Pin explícito, estado reproduzível e revisão local |
| Operador | Diagnosticar execução, custo ou regressão | Histórico consultável com dados autorizados |

## Requisitos funcionais e critérios de aceitação

A última coluna liga cada critério à especificação e ao milestone que o entrega. Os ADRs correspondentes aparecem nas especificações e no [roadmap](../roadmap/implementation-plan.md).

| ID | Requisito | Critério de aceitação | Especificação | Milestone |
| --- | --- | --- | --- | --- |
| FR-001 | Gerenciar Skills e Logical Contexts | Uma Skill com metadata, dependências e referências válidas pode ser descoberta pelo contexto. Uma referência inválida impede a validação. | [Ciclo de vida](../specifications/skill-lifecycle.md) | 1 |
| FR-002 | Avaliar Skills com contratos comportamentais versionados | Dado um contrato com fixture e assertion objetivas, o resultado identifica versões, cenário e evidência. O otimizador recebe acesso somente às informações autorizadas. | [Evals](../specifications/eval-contracts.md) | 2 |
| FR-003 | Comparar Baseline e candidata | O benchmark usa a versão aprovada ou um controle justificado para Skill nova e registra resultados repetidos sob condições comparáveis. | [Evals](../specifications/eval-contracts.md) | 3 |
| FR-004 | Aplicar Promotion Policies | As mesmas evidências e a mesma política produzem a mesma decisão e os mesmos motivos. Evidência insuficiente impede promoção. | [Quality Gates](../specifications/quality-gates.md) | 4 |
| FR-005 | Evoluir Skills existentes com autonomia limitada | Ao esgotar orçamento ou iterações sem candidata elegível, a execução termina com evidência e preserva o Champion. | [Self-Harness](../specifications/self-harness-engine.md) | 5 |
| FR-006 | Governar publicação com revisão humana | A PR registra evidências e fica pendente até revisão. Alterar o conteúdo avaliado invalida a autorização anterior. | [Governança](../specifications/governance.md) | 6 |
| FR-007 | Publicar Releases imutáveis e rastreáveis | Um manifesto associa conteúdo verificável, versões, evidências e aprovação. Uma versão publicada é recuperável pelo identificador original. | [Ciclo de vida](../specifications/skill-lifecycle.md) | 7 |
| FR-008 | Distribuir Releases sob demanda | Um consumidor valida compatibilidade e integridade, atualiza manifesto e lockfile em branch isolada e adota após aprovação própria. Rollback restaura um conjunto anterior verificável. | [Distribuição](../specifications/distribution.md) | 8 |
| FR-009 | Executar evolução em agenda configurável | A agenda respeita limites e produz propostas somente onde houver candidatas elegíveis. Falha em um contexto preserva o processamento independente dos demais. | [Self-Harness](../specifications/self-harness-engine.md) | 9 |

## Requisitos não funcionais e critérios de aceitação

| ID | Requisito | Critério de aceitação | Especificação | Milestone |
| --- | --- | --- | --- | --- |
| NFR-001 | Segurança e privilégio mínimo | Autor e otimizador ficam impedidos de modificar contratos, políticas e held-out datasets por meio da execução de uma candidata. | [Evals](../specifications/eval-contracts.md) | 2 |
| NFR-002 | Reprodutibilidade e auditabilidade | O registro identifica inputs, condições, versões, repetições, limitações e a política que sustenta a decisão. | [Evals](../specifications/eval-contracts.md) | 3 |
| NFR-003 | Eficiência e controle de custo | Validação observa tokens, latência, complexidade e custo quando aplicáveis. A execução encerra dentro dos limites configurados, inclusive quando houver retries. | [Quality Gates](../specifications/quality-gates.md), [Self-Harness](../specifications/self-harness-engine.md) | 4–5 |
| NFR-004 | Portabilidade entre providers | O fluxo usa contratos de execução comuns e explicita capacidades e métricas indisponíveis. A troca de adapter preserva as regras de avaliação e governança. | [Evals](../specifications/eval-contracts.md) | 3 |
| NFR-005 | Isolamento e reversibilidade | Uma atualização ou falha preserva a branch atual e os arquivos locais. Um pin anterior pode ser restaurado sob revisão do consumidor. | [Distribuição](../specifications/distribution.md) | 8 |
| NFR-006 | Observabilidade com minimização de dados | Evidência permite correlacionar Skill, contexto e execução sem coletar informações sensíveis ou proprietárias sem autorização. | [Self-Harness](../specifications/self-harness-engine.md) | 5 e 10 |

## Escopo e restrições

A proposta de MVP é o ciclo central revisável e versionado dos milestones 1 a 7. Os milestones 1 a 4 permitem validar localmente estrutura, contratos e políticas antes de automatizar a evolução. Distribuição via CLI, evolução agendada, análise estatística avançada, Integration Evals ampliados e hardening são capacidades posteriores. O Milestone 0 entrega somente a fundação documental.

São restrições do produto a aprovação humana independente de publicação e adoção, Releases imutáveis e ausência de dependências implícitas na branch principal. Escolhas como Modular Monolith e GitHub Actions constam como propostas nos [ADRs](../adr/README.md). Runtime Agent Adaptation e publicação ou adoção autônomas ficam fora do escopo.

## Premissas, riscos e questões abertas

Há mantenedores capazes de curar contratos e revisar evidências, e tarefas representativas poderão ser obtidas com autorização. Essas premissas precisam de validação antes de ampliar a cobertura. Baixa representatividade, variabilidade, custo e sobrecarga de revisão podem inviabilizar uma promoção. Permissões de automação e compatibilidade de consumidores também precisam ser verificadas. O [System Design](../architecture/system-design.md#questões-abertas) registra alternativas e trade-offs.
