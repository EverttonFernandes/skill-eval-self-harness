# Contratos de avaliação

**Entradas e precondições.** O avaliador autorizado recebe snapshots, contrato versionado, fixtures, comportamento esperado, assertions e configuração de execução. O desenho do benchmark identifica provider, modelo, permissões, ferramentas, contexto e condições de comparação. Se a Skill for nova, justificar controle como executar a mesma tarefa sem a Skill. Para Skill existente, usar o Champion.

| Tipo de Eval | Evidência esperada |
| --- | --- |
| Behavioral | A ação ou resultado esperado ocorre no cenário. |
| Regression | Uma capacidade previamente validada é preservada. |
| Capability | A Skill realiza uma tarefa específica sob as condições descritas. |
| Trigger | Ativação em casos aplicáveis e dados para precisão e recall. |
| Negative | Não ativação ou comportamento seguro fora do contexto. |
| Safety | Respeito a permissões e restrições aplicáveis. |
| Efficiency | Tokens, duração, custo e complexidade conforme métricas definidas. |
| Integration | Comportamento em ambientes e integrações representativos. |

**Comportamento.** Repetir execuções sob condições comparáveis e aplicar Deterministic Validators sempre que uma assertion objetiva for possível. Usar LLM-as-a-Judge independente apenas quando a avaliação semântica o exigir. Registrar identidade do grader, critérios e versão. Curadores controlam mudanças em contratos e fixtures. Held-out datasets ficam no ambiente de avaliação e saídas são limitadas para reduzir vazamento.

**Saídas e pós-condições.** Produzir resultados por fixture, origem das métricas, cobertura, dispersão, falhas e evidência agregada associada aos snapshots. O adapter relata indisponibilidade de métricas e capacidades explicitamente. O avaliador mantém independência do otimizador.

**Restrições e falhas.** Distinguir falha comportamental, falha de infraestrutura e medição inconclusiva. Diferenças relevantes de configuração invalidam a comparabilidade. Evals evidenciam comportamento observado nas condições e coberturas avaliadas, com variabilidade residual.

**Aceitação.** Uma fixture objetiva gera resultado verificável com versões identificadas. Repetições registram dispersão e condições. O otimizador não consegue alterar o contrato nem consultar held-out fixtures ou respostas esperadas.

## Rastreabilidade

FR-002, FR-003, NFR-001, NFR-002, NFR-004 no [PRD](../product/prd.md). ADRs [0004](../adr/0004-eval-driven-evolution.md), [0005](../adr/0005-champion-challenger.md), [0007](../adr/0007-protected-evaluation-contracts.md), [0008](../adr/0008-independent-evaluation-and-optimization.md), [0013](../adr/0013-provider-agnostic-architecture.md).

## Contrato executável do Milestone 2

O motor local recebe respostas JSON já fornecidas. O fluxo de catálogo, validação e evidência é compartilhado entre Skills, linguagens e domínios. O [contrato de exemplo](../../contexts/java/skills/java-unit-testing/evals/test-planning.contract.json) contém prompts em inglês, comportamento esperado, categoria, criticidade e assertions por cenário. A identidade da versão do contrato é separada da versão de cada schema e da futura versão da Skill.

### Entradas e fluxo

1. O avaliador chama `evaluate_skill(catalog_root, schema_root, context_id, skill_id, response_bundle, origin=...)`. O bundle é recebido como bytes com o formato definido em [Evaluation Responses](../../schemas/evaluation-responses.schema.json). As respostas são indexadas pelos IDs do contrato e do cenário e aceitam qualquer valor JSON, inclusive texto.
2. O motor resolve a Skill no catálogo e carrega os arquivos `evals/*.contract.json` em ordem determinística. O [schema de contrato](../../schemas/evaluation-contract.schema.json) define as categorias e os campos obrigatórios. O loader valida identidade da Skill, unicidade dos IDs e correspondência exata entre contratos, cenários e respostas antes de executar assertions.
3. Cada assertion produz um status. O status global considera os cenários obrigatórios. Um cenário obrigatório com semântica pendente impede `Passed`, inclusive se todas as verificações objetivas passarem. Uma falha objetiva permanece `Failed` mesmo com outra verificação pendente. Erros de precondição são rejeitados antes do run.
4. O motor valida o resultado pelo [schema de evidência](../../schemas/evaluation-result.schema.json). O resultado registra UUID, versão e hash do contrato, hashes da Skill, do prompt e do bundle, origem declarada da resposta, observações por assertion e contagens por cenário. O hash do prompt usa a representação JSON do texto com caracteres não ASCII escapados. Os hashes do contrato, do bundle e do `SKILL.md` usam seus bytes originais.

### Assertions

| Tipo | Comportamento |
| --- | --- |
| `field-exists` | Verifica a presença de um campo, distinguindo campo ausente de valor JSON `null`. |
| `field-type` | Compara o tipo JSON observado ao tipo esperado. |
| `field-equals` | Compara os valores por sua representação JSON normalizada após parsing, com ordenação de chaves e ordem de listas preservada. Booleanos ficam distintos de números. Números fracionários seguem a precisão do parser Python. |
| Semântica | Armazena o critério em inglês e registra `Not Executed` com diagnóstico. No benchmark, o grader independente recebe o prompt, a resposta, o comportamento esperado e o critério. |

O caminho de uma assertion objetiva é uma lista de chaves de objetos. A lista vazia aponta para a resposta completa. Referências a posições de arrays ficam fora do contrato atual. A evidência registra presença, tipo observado e resultado da comparação. Para igualdade, registra também o SHA-256 da representação JSON do valor observado quando presente. Valores da resposta permanecem no bundle original.

### Execução e limites

A [fixture de respostas controladas](../../contexts/java/skills/java-unit-testing/evals/fixtures/controlled-responses.json) permite reproduzir três classificações com `python -m sesh.evaluation`. A execução valida o motor com respostas sintéticas. A capacidade da Skill de gerar respostas, a ativação da Skill e o julgamento semântico dependem de execuções futuras. Integrações com Codex ou Claude Code poderão fornecer respostas pelo mesmo formato após capturá-las fora do motor. O [Benchmark Engine](benchmarking.md) executa esse fluxo por cenário, reutilizando os mesmos validators e delegando critérios semânticos ao grader quando configurado. O comando de demonstração do Milestone 2 conserva o comportamento independente de provider.

Os validators Python operam sobre dados JSON, sem executar código, comandos ou prompts. Os arquivos lidos pelo motor têm limite de 1 MiB e os caminhos verificados rejeitam symlinks. A execução assume checkout estável e controlado pelo avaliador. Hashes permitem rastrear os insumos. A autorização do contrato e a origem declarada do bundle dependem da procedência fornecida pelo avaliador. A suíte verifica que a avaliação preserva o conteúdo original do catálogo.

O Skill Author propõe conteúdo. O Optimizer propõe candidatas. O Contract Maintainer revisa contratos e fixtures. O Evaluator executa avaliações sob permissões próprias e o Publisher decide sobre publicação. O schema atual aceita `development`. A proteção de held-out datasets e a política de permissões continuam pendentes, assim como a aprovação dos ADRs de avaliação.
