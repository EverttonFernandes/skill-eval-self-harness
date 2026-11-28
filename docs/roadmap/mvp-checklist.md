# MVP Checklist

O [roadmap](implementation-plan.md) define a sequência, e o [PRD](../product/prd.md) define os requisitos. O checklist inclui o MVP central proposto e os marcos posteriores necessários para acompanhamento.

Use `Pending`, `In Progress`, `Implemented`, `Validated` ou `Blocked`. `Validated` exige evidência verificável vinculada ao critério. Para os itens estruturais do Milestone 1, execute `PYTHONPATH=src python3 -m unittest discover -s tests -v` em um ambiente com as dependências do projeto, ou siga os [passos de instalação e teste](../../README.pt-BR.md#validação-local). Foram executados 19 testes em Python 3.14.4 no Linux, sem falhas ou skips.

Na revisão da [organização física](../architecture/system-design.md#organização-física-do-repositório), a suíte passou novamente com 19 testes. Para reproduzir a verificação direta do catálogo do repositório, execute `scan_catalog(Path("contexts"))` conforme o README. O resultado foi o contexto `java`, a Skill `java-unit-testing`, duas referências locais e zero diagnósticos (MVP-002 a MVP-005).

| ID | Capacidade | Milestone | Status | Aceitação | Evidência | Requisitos |
| --- | --- | --- | --- | --- | --- | --- |
| MVP-001 | Fundação documental | 0 | Validated | Visão, requisitos, arquitetura, ADRs, Specifications, diagramas e roadmap navegáveis. | [Fundação versionada](../../README.md), commit local `7b981cb`. | FR-001 a FR-009, NFR-001 a NFR-006 |
| MVP-002 | Logical Context Management | 1 | Validated | Descobrir vários contextos com manifestos válidos e diagnosticar manifests inválidos. | [Testes](../../tests/test_catalog.py) `test_discovers_multiple_contexts_and_skills`, `test_malformed_and_unsupported_manifests`. | FR-001 |
| MVP-003 | Autoria de Skill | 1 | Validated | Criar uma Skill no catálogo com metadata e instruções, sem alterar código para registrá-la. | [Skill Java](../../contexts/java/skills/java-unit-testing/SKILL.md) e `test_reference_skill_passes_structural_validation`. | FR-001 |
| MVP-004 | Skill Discovery | 1 | Validated | Encontrar e carregar múltiplas Skills por contexto, com nome, descrição e corpo. | `test_discovers_multiple_contexts_and_skills`, `test_loads_multiline_description`. | FR-001 |
| MVP-005 | Validação estrutural de Skills | 1 | Validated | Diagnosticar referências, estrutura, colisões, ciclos e caminhos inseguros sem executar material. | `test_broken_and_unsafe_references`, `test_duplicate_names_are_reported_for_both_contexts`, `test_detects_cycles`, `test_symlinks_cannot_escape_catalog_or_skill_boundaries`, `test_does_not_execute_instructions_or_scripts`. | FR-001, NFR-001 (controles estruturais) |
| MVP-006 | Eval Contracts | 2 | Implemented | Versionar contratos executáveis e proteger datasets. | [Contrato com prompts e assertions](../../contexts/java/skills/java-unit-testing/evals/test-planning.contract.json), schema e [testes de rejeição](../../tests/evaluation/test_contracts.py). O acesso a held-out datasets continua pendente. | FR-002, NFR-001 |
| MVP-007 | Avaliação determinística | 2 | Validated | Executar assertions objetivas e gerar resultado por fixture. | [Execução Python](evidence/milestone-2-evaluation.json) com aprovação e falha objetivas e semântica `Not Executed`. [Integração](../../tests/integration/test_structured_evaluation.py) cobre também uma Skill editorial. A evidência valida o motor com respostas controladas. | FR-002 |
| MVP-008 | Baseline Execution | 3 | Implemented | Executar Champion ou controle justificado para Skill nova. | [Teste de isolamento local](../../tests/benchmarking/test_benchmark.py) e [adapter Codex](../../src/sesh/providers/codex.py). Verificação real bloqueada no MVP-023. | FR-003 |
| MVP-009 | Champion/Challenger Comparison | 3 | Implemented | Comparar métricas sob condições equivalentes. | Testes locais exercitam snapshots explícitos, condições incompatíveis e regressão. | FR-003, NFR-002 |
| MVP-010 | Benchmarking | 3 | Implemented | Registrar repetições, cobertura e variabilidade. | [Resumo da execução simulada](evidence/milestone-3-fake-summary.json), assertions determinísticas e grading em sessão separada. | FR-003, NFR-002 |
| MVP-011 | Quality Gates | 4 | Pending | Aplicar política versionada de modo determinístico. | — | FR-004, NFR-003 |
| MVP-012 | Evolução autônoma de Skills | 5 | Pending | Criar candidata e terminar no limite configurado. | — | FR-005 |
| MVP-013 | Candidate Rejection | 5 | Pending | Rejeitar candidata sem ganho elegível e preservar o Champion. | — | FR-004, FR-005 |
| MVP-014 | Geração de evidências | 3 e 5 | Implemented | Rastrear execuções, versões, métricas e resultados. | O relatório local do benchmark registra hashes e status por cenário. A geração de evidência da evolução autônoma fica para o milestone 5. | FR-003, FR-005, NFR-002 |
| MVP-015 | Publicação com revisão humana | 6 | Pending | Vincular aprovação central ao conteúdo revisado. | — | FR-006 |
| MVP-016 | Releases imutáveis | 7 | Pending | Recuperar versão publicada e confirmar hash. | — | FR-007 |
| MVP-017 | Consumer Subscriptions | 8 | Pending | Resolver contextos assinados e versões fixadas. | — | FR-008 |
| MVP-018 | Adoção sob demanda | 8 | Pending | Preparar atualização isolada com revisão independente. | — | FR-008, NFR-005 |
| MVP-019 | Rollback | 8 | Pending | Restaurar conjunto versionado anterior verificável. | — | FR-008, NFR-005 |
| MVP-020 | Execução agendada em GitHub Actions | 9 | Pending | Respeitar limites e isolar falhas por contexto. | — | FR-009, NFR-003 |
| MVP-021 | Observabilidade | 5 e 10 | Pending | Correlacionar resultados e regressões com dados autorizados. | — | NFR-006 |
| MVP-022 | Gestão de custo | 4, 5 e 10 | Pending | Aplicar orçamentos e identificar evolução de baixo retorno. | — | NFR-003 |
| MVP-023 | Live Benchmark com Codex CLI | 3 | Blocked | Executar pelo menos um benchmark autorizado, com provider e grader reais. | A CLI foi inspecionada localmente. A execução depende de autorização e chave dedicada. | FR-003, NFR-002, NFR-004 |
