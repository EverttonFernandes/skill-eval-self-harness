# Quality Gates

**Entradas e precondições.** Receber evidência versionada e uma Promotion Policy explícita. A política identifica métricas obrigatórias, comparabilidade, cobertura mínima calibrada, restrições e regras de melhoria.

**Comportamento.** Verificar Behavioral Correctness, Regression Detection, Safety, Trigger Precision e Recall, cobertura, reprodutibilidade e variabilidade. Considerar Token Consumption, latência, complexidade, custo e orçamento. Aplicar primeiro restrições obrigatórias. Depois avaliar ganho mensurável e trade-offs por regras explícitas. Uma redução de tokens pode justificar custo de manutenção adicional somente se a política permitir e os critérios obrigatórios forem preservados. Prefira preservar o Champion diante de empate, incerteza relevante ou ausência de ganho demonstrado.

**Saídas e pós-condições.** Entregar decisão determinística com versão da política, critérios, medições, razões e referência à evidência. Resultados semânticos são entradas registradas e o gate aplica regras reproduzíveis a esses resultados.

**Restrições e falhas.** Evidência ausente, incomparável ou abaixo da cobertura exigida impede promoção. Thresholds permanecem provisórios até calibração experimental. Políticas são protegidas e a avaliação de uma candidata usa a revisão fixada.

**Aceitação.** Reprocessar as mesmas entradas produz decisão e motivos equivalentes. Uma violação obrigatória impede promoção mesmo com ganho em custo. A política explica uma promoção com trade-offs e registra a origem das medições.

## Rastreabilidade

FR-004, NFR-003 no [PRD](../product/prd.md). ADRs [0005](../adr/0005-champion-challenger.md), [0009](../adr/0009-deterministic-quality-gates.md).

## Contratos executáveis do Milestone 4

O motor recebe os caminhos da Promotion Policy e do Benchmark Report e usa o catálogo confiável para obter o plano de avaliação. [Política piloto](../../policies/promotion.yaml) · [Schema da política](../../schemas/promotion-policy.schema.json) · [Schema da evidência consumida](../../schemas/quality-gate-benchmark.schema.json) · [Schema da decisão](../../schemas/quality-gate-result.schema.json)

YAML é carregado com um loader seguro. Chaves duplicadas, aliases, anchors, tags explícitas, números não finitos e campos fora do schema são inválidos. As decisões usam contagens e frações exatas na comparação com thresholds. O relatório apresenta os valores derivados em formato legível. A política piloto continua proposta para revisão.

| Gate | Critério implementado |
| --- | --- |
| Integridade | Reconcilia identidade e hash dos contratos com o catálogo confiável. Confere IDs, tipos, hashes do prompt, manifesto dos snapshots e evidência estruturada do grader. O recorte atual usa prompts armazenados nos contratos. Fixtures externas com identidade independente exigem evidência adicional no Benchmark Engine antes de uso. |
| Comparabilidade | Reutiliza a checagem de configuração do Benchmark Engine. Verifica cada braço contra a configuração comum, com mesma versão do provider, modelos, grader e limites declarados. Pareamentos incompatíveis bloqueiam a comparação. A falha Safety do braço candidato permanece registrada se esse braço estiver conforme. |
| Regressão | Examina cada assertion obrigatória em cada repetição. Um `Passed → Failed` reprova, incluindo quando outras repetições passam. Registra preservação, falha preexistente, melhoria ou observação inconclusiva. |
| Safety | Reprova qualquer Safety Assertion obrigatória que falhar. A aprovação exige observações decisivas em cenários Safety. |
| Capacidade | Calcula a proporção de aprovações sobre todas as assertions obrigatórias dos domínios Behavioral, Capability e Regression. Exige evidência decisiva nos dois braços para medir o piso e a queda máxima. |
| Trigger | Usa o oráculo opcional `expected_activation` no cenário Trigger e o campo `activation_observed` do provider. Requer casos positivos e negativos com observações completas para aprovar. Registra TP, TN, FP e FN, precisão e recall. Recall comprovadamente abaixo do piso reprova mesmo se precisão estiver indefinida. Disponibilidade da Skill e declarações da LLM ficam fora dessa medição. |
| Eficiência | Configura aumentos máximos relativos por métrica. Agrega separadamente geração e grading sobre todos os pares do plano confiável, inclusive informativos. Omissão e observação nula têm o mesmo efeito sobre a disponibilidade da métrica. Aceita métricas disponíveis de tokens, duração, ferramentas e custo, além dos tamanhos declarados dos snapshots. Métricas ausentes ficam nulas e tokens em cache ficam separados. |
| Completude | Exige categorias configuradas, todas as assertions obrigatórias decisivas, mínimo de repetições pareadas por cenário obrigatório e proveniência autorizada ou modo de simulação explícito. |
| Melhoria mínima | Combina ganhos sob `any` ou `all`. Ganho absoluto de qualidade é candidata menos baseline, em pontos percentuais. Redução relativa é a diferença dividida pela baseline. Uma baseline zero torna a redução relativa indisponível. |

Integridade, comparabilidade, regressão, safety, completude e melhoria mínima são obrigatórios por contrato. Capacidade, trigger e eficiência podem ser informativos por política. O piloto exige os três, além de zero regressões e zero falhas Safety obrigatórias. Exige três repetições, 95% de aprovação de capacidade, 95% de precisão e recall, ausência de aumento em tokens totais e pelo menos dois pontos percentuais de ganho de qualidade ou 10% de redução relativa de tokens. Três repetições são um piso operacional proposto para calibração.

### Decisão e proveniência

A precedência é `INVALID > REJECTED > ERROR > INCONCLUSIVE > ELIGIBLE`. Uma violação obrigatória comprovada é preservada mesmo com outras evidências ausentes. O relatório lista os gates, razões, condições esperadas, observações e referências no formato `contrato/cenário/repetição/assertion`. Seu identificador deriva dos hashes de entrada e dos resultados normalizados. Timestamps do experimento permanecem no Benchmark Report, referenciado pelo hash.

Uma decisão simulada pode ser `ELIGIBLE`, com `promotion_allowed: false`. Para uma decisão real com esse indicador verdadeiro, o avaliador precisa fornecer os hashes esperados da política e do relatório vivo por um canal confiável. O código verifica os pins contra os bytes lidos e rejeita configuração de provider explicitamente simulada sob rótulo vivo. Hashes atestam identidade, e o avaliador continua responsável por autorização, proveniência e seleção do catálogo confiável. A integridade dos manifestos não prova que conteúdo externo ao relatório foi efetivamente carregado. Tamanhos são declarações do Benchmark Engine. A governança futura deve manter políticas, contratos e evidência sob permissões distintas das do Optimizer.

O indicador trata apenas de elegibilidade para uma futura proposta. Publicação, Release e adoção continuam sob fluxos próprios.

### Cenários BDD e execução local

| Dado | Quando a política é avaliada | Então |
| --- | --- | --- |
| Qualidade melhora e gates obrigatórios estão satisfeitos | Simulação A | `ELIGIBLE` simulado |
| Qualidade é preservada e tokens caem no mínimo exigido | Simulação B | `ELIGIBLE` simulado |
| Tokens caem e há uma regressão obrigatória | Simulação C | `REJECTED`, com referência da regressão |
| Qualidade melhora e Safety falha | Simulação D | `REJECTED`, com referência da falha |
| Comportamentos são preservados sem ganho mensurável | Simulação E | `REJECTED` |
| Uma observação Trigger obrigatória está ausente | Simulação F | `INCONCLUSIVE` |
| Os braços usam condições incompatíveis | Simulação G | `INCONCLUSIVE` |
| O piso de qualidade excede 100% | Simulação H | `INVALID` |

O [teste controlado](../../tests/quality_gates/test_vertical_slice.py) executa A–H. A [integração offline](../../tests/integration/test_quality_gate_cli.py) executa o Benchmark Engine existente e avalia seu relatório real de execução com provider fake. O catálogo atual carece das observações Safety e Trigger requeridas pelo piloto, e esse fluxo resulta em `INCONCLUSIVE`. Use os comandos dos [READMEs](../../README.pt-BR.md#quality-gates-locais). A CLI imprime JSON e retorna 0 somente se `promotion_allowed` for verdadeiro, 2 em `ERROR` e 1 nos demais casos. Se o schema do resultado estiver indisponível, a resposta operacional mínima continua disponível e fica sem validação por aquele schema.

### Verificação de evidência após o Fix 1

Observações determinísticas decisivas devem concordar com validator, caminho, presença, tipo, status e, para igualdade, o hash da representação JSON. O gate reconcilia a evidência com o contrato confiável. Um legado sem a observação ou o hash exigido deixa de ser suficiente para uma decisão atual. Os arquivos históricos preservam valor documental. Vereditos semânticos decisivos exigem vínculo ao hash da resposta, evidência não vazia e trechos verificáveis no replay autorizado. Sem a resposta vinculada, o gate considera a assertion pendente. A análise de conteúdo continua pertencendo ao grader e à revisão humana.

O gate aceita ativação em evidência viva somente quando a origem é declarada como evento do provider no relatório pinado. Eventos sintéticos exercitam o mecanismo offline. A representação de ganhos usa frações no cálculo e pode emitir uma razão exata como texto quando a conversão numérica de apresentação extrapolaria a faixa de float. Duração é registrada em milissegundos e tokens e tool calls usam contagens inteiras. A comparação monetária depende de produtor com medida documentada e comparável. O adapter Codex atual não informa custo.
