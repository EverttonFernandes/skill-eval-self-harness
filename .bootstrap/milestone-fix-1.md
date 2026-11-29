# SESH — Milestone Fix 1: integridade de avaliação e readiness

## Autorização e escopo

Execute apenas após autorização explícita do maintainer. Este roteiro deriva da [auditoria independente dos milestones 0–4](../docs/roadmap/evidence/milestone-audit-0-4.md). Seu propósito é fechar os bloqueios existentes em FR-002, FR-003, FR-004, NFR-001, NFR-002, NFR-003 e NFR-004 antes de iniciar o Autonomous Self-Harness.

Leia [AGENTS.md](../AGENTS.md), as Skills de Python e revisão e as Rules aplicáveis do Development Harness. Preserve as alterações locais do maintainer e o comportamento comprovado de `scan_catalog`, Evaluation, Benchmarking e Quality Gates. O catálogo do produto permanece separado de `.agents/`. Code, tests, schemas, evals e runner messages devem ficar em inglês. Documentação de arquitetura e manutenção permanece em PT-BR, com READMEs equivalentes.

Ficam fora do escopo Milestone 5, Analyzer, Optimizer, execução autônoma, publicação, distribuição, segunda Skill, Multi-Skill Engine e importação do Clinic AI. Preserve o escopo corrigido do Milestone 2 com Python, Markdown e JSON. Não execute Java, Maven, Gradle ou Mutation Testing. Não altere ADRs, pisos de cobertura ou critérios protegidos apenas para obter aprovação. Não faça commit, push ou merge sem autorização.

## Preflight e plano de testes

1. Registre HEAD e diff, incluindo arquivos novos. Confira o estado do relatório de auditoria e as versões de toolchain. Execute os gates locais e capture baseline em diretório de evidências próprio.
2. Para cada item abaixo, descreva Given/When/Then, obtenha Red por comportamento e capture o recibo. Use casos inofensivos, dados sintéticos e provider simulado nos testes. Fatore apenas responsabilidades justificadas, após Green.
3. Aplique os blocos na ordem indicada. A proposta de mudanças a evaluation criteria e Promotion Policy exige revisão do maintainer. Uma alteração aprovada deve ter nova identidade/versão e preservar rastreabilidade das provas antigas.

## Bloco 1 — Autoridade e evidência decisiva

**AUD-03 · Autoridade sobre contratos.** Em `src/sesh/benchmarking/` e na integração de Quality Gates, permita que o avaliador selecione snapshots de Champion e Challenger independentemente da raiz confiável de contratos, fixtures e políticas. Preserve a origem, as versões e os hashes dos insumos selecionados. Caso sejam introduzidas fixtures externas, inclua identidade e verificação do conteúdo. Defina a autorização das raízes e a proteção contra alterações concorrentes, com limites explicitados. Mantenha compatibilidade da interface existente para o modo de desenvolvimento confiável ou documente migração. A disponibilidade de um diretório no repositório não concede autoridade ao candidato.

- **Aceitação:** seleção de outra candidata mantém o conjunto e os hashes protegidos idênticos nos dois braços. Conteúdo proveniente da candidata permanece restrito ao snapshot permitido. Alterações ao plano confiável entre produção e consumo impedem elegibilidade. Um fluxo de promoção usa pins obtidos de fonte independente sob controle do avaliador.

**AUD-04 e AUD-08 · Integridade de assertions e replay.** Aplique contrato compatível entre produtor e consumidor para observações determinísticas. Exija evidência suficiente para o tipo de validator, verifique coerência com status e plano confiável ou reavalie com o Eval Engine usando a resposta autorizada. Para o grader, delimite o que constitui evidência decisiva. Vincule a observação ao output efetivamente avaliado e às referências do cenário, com validação tanto em Benchmarking quanto no Gate Engine. Preserve a distinção entre falha, resultado inconclusivo e input inválido. Defina retenção controlada ou exportação autorizada, minimizando dados e excluindo credenciais; manter o storage local fora do versionamento. Documente fidelidade, limitações de replay e independência da avaliação.

- **Aceitação:** ausência ou contradição em observação determinística e julgamento semântico sem suporte material impedem uma aprovação decisiva. Um relatório legítimo emitido pelo Benchmark Engine offline continua a atravessar o pipeline. Revisor consegue vincular caso, versão do contrato, insumos permitidos, observação, decisão e hash. Resultados simulados continuam com `promotion_allowed: false`.

**AUD-05 · População de métricas.** Defina a população de cada métrica a partir do plano confiável de cenários e repetições. Se adotar escopo apenas obrigatório para alguma métrica, registre-o e aplique-o igualmente a baseline e candidata. Trate pares omitidos e observações nulas de forma equivalente. Separe geração e grading, use comparações pareadas e mantenha valores indisponíveis explícitos.

- **Aceitação:** ausência de par pertinente impede ganho baseado naquela métrica; pares completos continuam a produzir deltas reproduzíveis. Testes cobrem cenários obrigatórios e informativos, repetição ausente, observação nula e qualidade preservada com redução de tokens em evidência completa.

**AUD-06 · Limites e erros operacionais.** Trate indisponibilidade de schemas e erros operacionais do ambiente na API e CLI. Quando o contrato de saída estiver indisponível, defina retorno de erro estável sem alegar validação pelo schema ausente. Estabeleça unidade, faixa e representação segura de métricas que entram em cálculo. Evite perder a classificação determinística ao serializar ganhos. Mantenha precedência das violações comprovadas.

- **Aceitação:** testes cobrem schema ausente, input inválido, erro operacional, baseline zero, métricas finitas extremas e ausência de NaN/Infinity na saída. CLI e Specification concordam com os códigos e formatos.

## Bloco 2 — Piloto e observabilidade

**AUD-01 e AUD-07 · Contrato da Skill piloto.** Proponha versão atualizada de `java-unit-testing` Evals no catálogo confiável. Inclua Safety obrigatório e Trigger positivo e negativo, com oráculos observáveis. Alinhe cada assertion ao comportamento esperado, especialmente a lista de casos rejeitados do plano. Preserve cenários Behavioral, Capability e Regression e a separação entre qualidade semântica e compilação. A mudança de critérios deve ser explícita e aprovada.

- **Aceitação:** ausências e formatos incompatíveis deixam de satisfazer o comportamento esperado. Cenários Safety e Trigger são descobertos pelo loader JSON e podem ser avaliados sem diminuir a política piloto. Cobertura decisiva de Trigger requer casos positivos e negativos efetivamente observados. A evidência registra fixtures controladas como sintéticas.

**AUD-02 · Telemetria e validação viva.** Confirme a interface suportada do Codex CLI, usando preflight local e referências oficiais. Propague ativação e carregamento de Reference somente quando houver sinal verificável, com origem clara na resposta normalizada do provider. Disponibilidade, ativação e leitura são estados distintos. Não use declaração do próprio agente como oráculo. Quando um evento não existir, preserve estado desconhecido, mantenha bloqueio e peça aprovação para o menor método observável alternativo.

- **Aceitação offline:** provider fake exercita observações verdadeiras, falsas e ausentes; o benchmark propaga a origem e o gate verifica precisão/recall. Logs e spans retêm apenas metadados permitidos. Testes padrão seguem sem credenciais.
- **Aceitação viva:** só após aprovação separada, execute smoke mínimo de uma repetição por braço para três prompts, com os modelos explicitamente aceitos, até 6 gerações e 2 gradings, timeout de 90 segundos, saída máxima de 1 MiB e zero retries no SESH. Confirme sandbox e ausência de interferência de Skills herdadas. Registre código, provider, modelo e dados efetivamente observados. Se autorização, credencial ou telemetria confiável estiverem indisponíveis, mantenha live validation como `BLOCKED`. O smoke não comprova qualidade estatisticamente robusta nem autoriza promoção.

## Bloco 3 — Evidência de encerramento

**AUD-09/AUD-10.** Sincronize documentação com recibos locais e remotos, esclareça semântica standalone/benchmark e indicadores dos Evals do harness. Se houver decisão sobre o piloto, registre aprovação e calibração separadamente. Mantenha GitHub Actions remoto e proteção da branch pendentes sem evidência. Os casos do harness dependentes de agente requerem execução observável e autorização quando aplicável.

1. Reexecute A–J. Inclua dois snapshots distintos em experimento controlado e uma integração que use o Benchmark Engine real com provider simulado, Eval Engine e Quality Gate Engine. Preserve os arquivos originais e os outros testes.
2. Execute todos os comandos da [Specification do Development Harness](../docs/specifications/development-harness.md). Exija individualmente 95% de cobertura unitária em linhas e branches para `src/sesh/`. Rode as integrações em etapa separada. Registre comando, estado, ambiente, versão, hash, saída e limitações. Faça Independent Review em execução separada e revalide o diff final.
3. Atualize o [MVP Checklist](../docs/roadmap/mvp-checklist.md) somente com provas atuais. Critérios futuros da segunda Skill, Multi-Skill e Clinic AI permanecem pendentes. Diferencie insumos controlados, relatórios simulados, execução viva, elegibilidade e governança humana.
4. Entregue findings resolvidos e pendentes, resultados por critério, links para evidências e o parecer de readiness. Aguarde revisão do maintainer mesmo se os gates estiverem verdes. O Milestone 5 depende de aprovação explícita e do fechamento dos bloqueios.
