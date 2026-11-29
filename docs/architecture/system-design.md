# System Design

## Drivers e fronteira

O SESH gerencia artefatos usados por AI Coding Agents durante o desenvolvimento. Skills são entidades com identidade e histórico. Evals são contratos comportamentais. A proposta de Modular Monolith privilegia coesão, baixo acoplamento, contratos explícitos e testes isolados. Providers, Git, CI/CD e Consumer Projects são integrações externas. O Development Harness em [AGENTS.md](../../AGENTS.md) governa o desenvolvimento do SESH. O Self-Harness Engine é uma capacidade planejada do produto.

## Organização física do repositório

| Caminho | Responsabilidade |
| --- | --- |
| `contexts/` | Catálogo central organizado por Logical Context, com manifestos, Skills e seus artefatos de autoria, como References, Eval Definitions e Fixtures. |
| `src/sesh/` | Pacote Python com os módulos compartilhados e executáveis da plataforma. No Milestone 1, reúne a descoberta do catálogo e a validação estrutural. |
| `agents/` e `prompts/` | Instruções versionadas dos agentes do produto e templates para a orquestração. |
| `artifacts/` | Relatórios locais de execução fora do Git. |
| `policies/` | Promotion Policies declarativas, selecionadas por um avaliador autorizado. |
| `schemas/` | JSON Schemas compartilhados dos contratos e resultados de avaliação. |
| `tests/` | Testes automatizados da plataforma, incluindo fixtures de teste isoladas. |
| `docs/` | Documentação de produto e arquitetura, Specifications, ADRs e governança. |
| `.github/workflows/` | Local previsto para os workflows de automação a partir do milestone de CI/CD. |

Cada Logical Context organiza artefatos por conhecimento e responsabilidade. O mesmo código em `src/sesh/` atende a todos os contextos. `scan_catalog` recebe o caminho do catálogo e aplica o [contrato estrutural do Milestone 1](../specifications/skill-lifecycle.md#contrato-estrutural-do-milestone-1). A [distinção entre Logical Contexts, módulos e DDD Bounded Contexts](bounded-contexts.md) também se aplica à organização em disco.

Evaluation, Benchmarking, Quality Gates, Self-Harness, Skill Registry e Distribution serão módulos compartilhados de `src/sesh/`, introduzidos respectivamente nos milestones 2, 3, 4, 5, 7 e 8. O [roadmap](../roadmap/implementation-plan.md) orienta essa evolução. Crie diretórios de implementação e de automação quando houver entregáveis para eles. A convenção detalha a aplicação dos [ADRs propostos](../adr/README.md) e sua adoção formal segue a revisão do maintainer.

## Componentes e contratos

| Componente | Responsabilidade e fronteira de integração |
| --- | --- |
| Skill Management | Valida autoria, metadata, conteúdo, descoberta, ativação, dependências e compatibilidade. Entrega snapshots identificáveis para avaliação. |
| Context Management | Resolve identidade, conteúdo e ownership de Logical Contexts. Compartilha o mesmo pipeline entre contextos. |
| Skill Registry | Indexa Skills, Champions e Releases para descoberta por contexto e versão. Expõe referências a artefatos imutáveis. |
| Eval Engine | Executa contratos versionados com fixtures, validators e graders em ambiente isolado. Emite resultados por cenário. |
| Benchmark Engine | Estabelece Baseline, coordena repetições comparáveis e agrega métricas, dispersão e cobertura. |
| Self-Harness Engine | Seleciona Skills elegíveis, analisa evidências permitidas e propõe candidatas em escopo isolado. Delega avaliação e decisão. |
| Quality Gate Engine | Aplica uma versão de Promotion Policy às evidências e retorna decisão com motivos. |
| Provider Adapters | Traduzem configuração de modelo, autenticação, contexto de execução, carregamento de Skills e permissões de ferramentas. Normalizam resultados, tokens, custo, erros, timeouts e rate limits. |
| Governance | Vincula aprovação humana à revisão exata e aplica responsabilidades independentes de publicação e adoção. |
| Release Management | Gera versões e manifestos imutáveis a partir de conteúdo aprovado, valida integridade e atualiza o registro do Champion após publicação. |
| Distribution and Subscription | Descobre Releases, resolve pins, valida compatibilidade e integridade e prepara materialização isolada. |
| CLI | Expõe operações determinísticas de descoberta, instalação, atualização e rollback quando implementadas. Delega resolução e validação à distribuição. |
| CI/CD Integration | Aciona validação, avaliação, evolução e publicação conforme evento e permissões. |
| Observability | Correlaciona dados operacionais e evidências autorizadas, com acesso e retenção controlados. |

## Fluxo de dados e controle

O Milestone 2 integra o catálogo ao Eval Engine local. O runner resolve a Skill, valida contratos e aplica validators Python a respostas JSON de desenvolvimento. Assertions semânticas aguardam um Grader Agent. A execução de agentes e a obtenção das respostas ficam fora do motor. Consulte a [Specification de Eval Contracts](../specifications/eval-contracts.md#contrato-executável-do-milestone-2).

O Milestone 3 acrescenta comparação pareada de snapshots ou comparação com um workspace sem Skill. O Benchmark Engine integra o Codex por um adapter, reutiliza as assertions do Eval Engine e delega critérios semânticos a um grader independente. Consulte a [Specification de Benchmarking](../specifications/benchmarking.md).

A autoria produz um snapshot da Skill. O Eval Engine combina snapshots e Evaluation Contracts versionados e retorna dados de execução. O Benchmark Engine compara Champion e Challenger, ou usa um controle justificado para uma Skill nova. O Self-Harness Engine usa diagnósticos autorizados para gerar candidatas. O Quality Gate Engine avalia evidências semânticas e determinísticas já coletadas sob política versionada. O Milestone 4 introduz a [decisão determinística](../specifications/quality-gates.md) com verificação de comparabilidade e integridade e bloqueio de evidência simulada para promoção real. Uma candidata elegível segue para revisão humana. Após aprovação e merge, Release Management verifica o conteúdo autorizado e publica. A descoberta da Release pode iniciar uma atualização apenas por ação ou configuração explícita do consumidor. Evidência, revisão e hashes ligam os fluxos.

Os diagramas detalham [contexto](diagrams/system-context.md), [componentes](diagrams/component-architecture.md), [ciclo da Skill](diagrams/skill-lifecycle.md), [evolução](diagrams/self-harness-workflow.md), [avaliação](diagrams/evaluation-workflow.md), [publicação](diagrams/publication-workflow.md) e [adoção](diagrams/adoption-workflow.md).

## Segurança e recuperação

Trate texto, scripts, fixtures e saídas de providers como entradas não confiáveis. Execute candidatas com permissões mínimas, sem credenciais de publicação, com ferramentas autorizadas e isolamento por execução. Separe manutenção de contratos, otimização, avaliação e publicação por permissões. Restrinja held-out datasets ao ambiente avaliador e limite a exposição de diagnósticos. Verifique hashes na publicação e no consumo. Mantenha secrets fora de logs e artefatos.

Falha de infraestrutura é distinguida de falha comportamental. Retry é limitado e reservado a falhas transitórias, descontando orçamento. Um resultado incompleto impede promoção. A publicação deve permitir retomar a mesma operação verificando identidade e conteúdo e sinalizar conflitos de versão. O Champion é preservado em falhas e quando não há melhoria comprovada. A atualização do consumidor usa branch isolada, preserva o estado local e pode ser revertida por uma nova revisão.

## Automação planejada

| Trigger conceitual | Responsabilidade | Dependência e controle |
| --- | --- | --- |
| PR de Skill ou contrato | Validação estrutural, Evals autorizados e Quality Gates | Snapshots e políticas versionados. Código não confiável roda sem credenciais privilegiadas. |
| Agenda configurável ou despacho autorizado | Evolução periódica, preferencialmente no fim de semana para revisão na segunda | Providers validados, limites de custo, concorrência e iterações, isolamento por contexto. Preferir uma PR consolidada por contexto elegível. Sem candidata elegível, encerrar com evidência. |
| Merge após aprovação central | Gerar Release e publicar artefatos verificados | Confirmar aprovação da revisão avaliada, match de hashes e identidade da Release. |
| Consulta do consumidor ou verificação opt-in | Descobrir Releases e metadados | Credenciais de leitura. PR consumidora exige autorização explícita e adoção exige revisão própria. |

Automação de merge fica desabilitada por padrão. A agenda não concede autoridade de publicação nem de adoção. Providers como OpenAI Codex e Anthropic Claude Code são possibilidades. Métodos de autenticação, subscriptions, permissões, CLI e cobrança precisam de validação específica.

## Observabilidade e custos

Correlacione execuções por Skill, contexto, versão, contrato, política e provider. Registre resultados, tokens, latência, uso de modelo, custo estimado e sua fonte, aceites, rejeições, regressões, decisões dos gates e evolução por Skill e contexto. Separe métricas indisponíveis de valores zero. Compare custo recorrente com ganho observado e frequência de uso para priorizar ou suspender avaliações de baixo retorno. Orçamentos, retries limitados e encerramento antecipado operam no fluxo de controle. Evidência estruturada sustenta auditoria e benchmarking histórico. Dados sensíveis, proprietários ou de consumidores exigem autorização explícita para coleta.

## Questões abertas

| ID | Decisão pendente | Recomendação provisória e trade-off |
| --- | --- | --- |
| QA-01 | Granularidade e armazenamento de Releases | Experimentar versão por Skill e snapshot por contexto com pins exatos. Versão só por contexto simplifica distribuição, mas acopla mudanças. Comparar armazenamento Git e artefatos de Release pela retenção e integridade. Avaliar canais quando houver público ou política distintos. |
| QA-02 | Políticas, cobertura e thresholds | Calibrar com amostras representativas por tipo de Skill. Política única simplifica operação, mas pode ocultar diferenças de variabilidade, custo e risco. |
| QA-03 | Providers e isolamento | Começar com um adapter experimental atrás do contrato comum e validar outro antes de estabilizá-lo. Avaliar limites do isolamento local versus runners segregados e seu custo operacional. |
| QA-04 | Materialização e compatibilidade | Começar avaliando cópia verificada pela portabilidade. Comparar symlinks para caches imutáveis em sistemas operacionais e CI, considerando permissões e colisões. |
| QA-05 | Acesso e retenção de contratos e evidências | Separar papéis e começar com metadados mínimos. Decidir fronteira de armazenamento protegido, vida útil e acesso aos detalhes de auditoria antes de usar dados sensíveis. |
| QA-06 | Agenda, concorrência e economia | Pilotar uma agenda configurável com revisão centralizada. Ajustar janela e concorrência à disponibilidade e aos limites dos providers. Calibrar o custo aceitável diante do ganho observado. |

Os riscos dominantes são vazamento de datasets, regressões além da cobertura, divergência de ambiente, crescimento do custo, colisões entre contextos e acúmulo de propostas sem revisão. Os [ADRs](../adr/README.md) registram decisões propostas e alternativas. O [roadmap](../roadmap/implementation-plan.md) define quando validá-las.
