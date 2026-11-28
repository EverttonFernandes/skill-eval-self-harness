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
