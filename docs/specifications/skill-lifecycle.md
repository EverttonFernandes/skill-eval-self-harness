# Ciclo de vida da Skill

As regras de ciclo de vida a seguir descrevem o fluxo previsto até a publicação. O [contrato estrutural do Milestone 1](#contrato-estrutural-do-milestone-1) delimita as capacidades disponíveis no catálogo local.

**Entradas e precondições.** Um autor autorizado fornece identidade, contexto, versão candidata, frontmatter, metadata de descoberta e ativação, conteúdo, dependências e compatibilidade declarada. O manifesto do contexto relaciona Skills, Evals, fixtures, metadata, versões e changelog, quando aplicáveis.

**Comportamento.** Validar metadata, caminhos, referências, dependências, ciclos e compatibilidade. Estruturar instruções com Progressive Disclosure e Conditional Details. Carregar referências, scripts e assets conforme necessidade. Preferir scripts determinísticos para operações previsíveis. Skills novas podem nascer no repositório central e passam pelos mesmos gates e revisão. A entidade mantém identidade lógica entre revisões.

**Saídas e pós-condições.** A validação emite diagnóstico ou snapshot identificável. Após HITL 1, merge e verificação, publicar Release imutável de Skill e de contexto conforme granularidade a decidir. Manifestos associam versões, hashes, compatibilidade, Skills alteradas, versões de Baseline, Evals, melhorias, gates, limitações, evidências, changelog e aprovação humana. SemVer é a proposta inicial. Canais dependem de necessidade validada. A versão anterior permanece recuperável para rollback.

**Restrições e falhas.** Referência ausente, dependência ambígua, incompatibilidade ou hash divergente bloqueia a etapa. Conflito de versão não permite sobrescrita. Retry de publicação reutiliza a mesma identidade se o conteúdo for idêntico. Atualizar o Champion após publicação confirmada.

**Aceitação.** Uma Skill descoberta pelo contexto carrega apenas detalhes pertinentes. Uma dependência inválida gera diagnóstico e impede avaliação. A Release liga o conteúdo exato à revisão e conserva a capacidade de recuperar o pin anterior.

## Rastreabilidade

FR-001, FR-007, NFR-002 no [PRD](../product/prd.md). ADRs [0001](../adr/0001-centralized-skill-management.md), [0003](../adr/0003-logical-skill-contexts.md), [0011](../adr/0011-immutable-versioned-releases.md).

## Contrato estrutural do Milestone 1

A [organização física do repositório](../architecture/system-design.md#organização-física-do-repositório) define onde ficam o catálogo, o código compartilhado e os testes da plataforma.

O catálogo local recebe o caminho do diretório `contexts/`. Cada entrada desse diretório é um Logical Context de conhecimento. A organização em disco segue `contexts/<context-id>/context.toml` e `contexts/<context-id>/skills/<skill-name>/SKILL.md`. Artefatos opcionais ficam dentro da Skill e podem ser adicionados quando houver conteúdo. Incluir um novo contexto ou Skill nessa estrutura dispensa alterações no código. Logical Contexts mantêm a distinção em relação aos [DDD Bounded Contexts](../architecture/bounded-contexts.md).

| Metadata | Contrato implementado |
| --- | --- |
| Contexto | O manifesto TOML exige `id`, `name`, `description` e `schema_version = 1`. O identificador é kebab-case minúsculo e coincide com o nome do diretório. A versão descreve o schema do manifesto. Ownership e compatibilidade do contexto ficam abertos até existir um uso concreto. |
| Agent Skill | `SKILL.md` é UTF-8, com frontmatter YAML delimitado por `---`, corpo Markdown e campos obrigatórios `name` e `description`. O nome tem até 64 caracteres, usa kebab-case minúsculo e coincide com o diretório. A descrição tem até 1024 caracteres. O parser aceita campos adicionais de texto, carrega só os dois campos básicos e rejeita chaves duplicadas, aliases, anchors e tags explícitas. |
| SESH | O manifesto pode declarar `[dependencies]` com listas de nomes de Skills por Skill do próprio contexto. Os nomes são únicos no catálogo e as dependências podem cruzar contextos. Destino ausente ou ambíguo, proprietário ausente e ciclos invalidam o catálogo. |
| Evaluation | A Skill Java mantém os Draft Eval Definitions em `evals/` e possui um contrato JSON com prompts de avaliação e uma fixture de respostas controladas para validar o motor no Milestone 2. Consulte os [contratos de avaliação](eval-contracts.md#contrato-executável-do-milestone-2). |
| Release | Identidade, manifesto de Release, SemVer e evidências de publicação seguem o fluxo proposto de milestones posteriores. |

`scan_catalog(Path(...))` retorna um snapshot válido de contextos e Skills ou diagnósticos com caminho relativo, código e mensagem em ordem determinística. O catálogo verifica a existência e o tipo de arquivos apontados por links e imagens CommonMark no `SKILL.md`, incluindo links por referência. O corpo fica separado da metadata, e as referências retornam como caminhos. O consumidor pode escolher a leitura de referências com base na necessidade da tarefa.

Links relativos permanecem dentro do diretório da Skill. O catálogo rejeita travessia, caminhos absolutos, symlinks nos caminhos usados e arquivos especiais. Links externos HTTP, HTTPS e mailto ficam sem resolução. Fragmentos, links HTML e referências transitivas ficam fora da validação inicial. A leitura tem limites de 1 MiB por manifesto ou `SKILL.md` e 8192 caracteres por frontmatter. O checkout deve permanecer estável durante a leitura. Os testes atuais cobrem o filesystem local em Linux. Compatibilidade com providers e seus formatos adicionais permanece pendente de validação.

### Escolhas locais para revisão

Python 3.11+ permite usar `tomllib`, e `unittest` evita uma dependência exclusiva de testes. `pyproject.toml` usa setuptools e pip, com PyYAML para interpretar YAML e markdown-it-py para extrair links CommonMark sem heurísticas sobre blocos de código. Um subconjunto escrito à mão reduziria dependências, com custo de manter parsers e menor cobertura de formatos. A política de formatter e linter permanece proposta para revisão quando houver automação que justifique adotá-la. A descoberta baseada em contexto e o contrato de schema inicial são reversíveis. O status dos ADRs 0001–0003 permanece `Proposed`.
