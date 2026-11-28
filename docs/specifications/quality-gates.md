# Quality Gates

**Entradas e precondições.** Receber evidência versionada e uma Promotion Policy explícita. A política identifica métricas obrigatórias, comparabilidade, cobertura mínima calibrada, restrições e regras de melhoria.

**Comportamento.** Verificar Behavioral Correctness, Regression Detection, Safety, Trigger Precision e Recall, cobertura, reprodutibilidade e variabilidade. Considerar Token Consumption, latência, complexidade, custo e orçamento. Aplicar primeiro restrições obrigatórias. Depois avaliar ganho mensurável e trade-offs por regras explícitas. Uma redução de tokens pode justificar custo de manutenção adicional somente se a política permitir e os critérios obrigatórios forem preservados. Prefira preservar o Champion diante de empate, incerteza relevante ou ausência de ganho demonstrado.

**Saídas e pós-condições.** Entregar decisão determinística com versão da política, critérios, medições, razões e referência à evidência. Resultados semânticos são entradas registradas e o gate aplica regras reproduzíveis a esses resultados.

**Restrições e falhas.** Evidência ausente, incomparável ou abaixo da cobertura exigida impede promoção. Thresholds permanecem provisórios até calibração experimental. Políticas são protegidas e a avaliação de uma candidata usa a revisão fixada.

**Aceitação.** Reprocessar as mesmas entradas produz decisão e motivos equivalentes. Uma violação obrigatória impede promoção mesmo com ganho em custo. A política explica uma promoção com trade-offs e registra a origem das medições.

## Rastreabilidade

FR-004, NFR-003 no [PRD](../product/prd.md). ADRs [0005](../adr/0005-champion-challenger.md), [0009](../adr/0009-deterministic-quality-gates.md).
