# Self-Harness Engine

**Entradas e precondições.** Receber contexto, seleção de Skills, Champion, referências a Evaluation Contracts protegidos, política e limites configurados de orçamento, iterações, retries e concorrência. Exigir autorização para provider e acesso mínimo.

**Comportamento.** Descobrir Skills elegíveis e validar Baseline. Rodar Evals, identificar weaknesses e gerar uma candidata isolada a partir de diagnósticos permitidos. Enviar a candidata ao Benchmark Engine, comparar resultados e pedir decisão ao Quality Gate Engine. Registrar rejeição e repetir apenas enquanto houver orçamento, iterações e oportunidade. Encerrar antecipadamente se faltar evidência suficiente ou se continuar não for justificável. Retries transitórios consomem orçamento. O agendamento proposto roda por contexto e respeita limites do provider.

**Saídas e pós-condições.** Produzir evidência estruturada para cada resultado. Preparar uma PR central quando uma candidata satisfizer a política e houver autorização de escrita. Em execução periódica, preferir consolidar candidatas elegíveis por contexto, revalidando interações quando relevantes. Registrar histórico e preservar Champion até publicação confirmada.

**Restrições e falhas.** O otimizador altera apenas a candidata. Falha em um contexto não invalida resultados independentes. Uma execução interrompida ou sem ganho termina sem PR de promoção para a Skill afetada. Excluir dados sensíveis dos diagnósticos salvo autorização explícita.

**Aceitação.** Ao atingir limite, o loop termina com motivo e métricas disponíveis. Uma candidata rejeitada não altera o Champion. Execuções simultâneas respeitam o controle de concorrência e não produzem propostas duplicadas para a mesma revisão de contexto.

## Rastreabilidade

FR-005, FR-009, NFR-003, NFR-006 no [PRD](../product/prd.md). ADRs [0004](../adr/0004-eval-driven-evolution.md), [0006](../adr/0006-deterministic-orchestration.md), [0007](../adr/0007-protected-evaluation-contracts.md), [0008](../adr/0008-independent-evaluation-and-optimization.md), [0014](../adr/0014-scheduled-evolution-github-actions.md), [0015](../adr/0015-incremental-architecture.md).
