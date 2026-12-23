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
| MVP-006 | Eval Contracts | 2 | Implemented | Versionar contratos executáveis e proteger datasets. | [Contrato com prompts e assertions](../../contexts/java/skills/java-unit-testing/evals/test-planning.contract.json), schema e [testes de rejeição](../../tests/evaluation/test_contracts.py). A versão 1.1.0 foi adotada após [aceite do maintainer e validação offline](evidence/milestone-fix-1.md#adoção-do-contrato-110). O acesso a held-out datasets continua pendente. | FR-002, NFR-001 |
| MVP-007 | Avaliação determinística | 2 | Validated | Executar assertions objetivas e gerar resultado por fixture. | [Execução Python](evidence/milestone-2-evaluation.json) com aprovação e falha objetivas e semântica `Not Executed`. [Integração](../../tests/integration/test_structured_evaluation.py) cobre também uma Skill editorial. A evidência valida o motor com respostas controladas. | FR-002 |
| MVP-008 | Baseline Execution | 3 | Implemented | Executar Champion ou controle justificado para Skill nova. | [Teste de isolamento local](../../tests/benchmarking/test_benchmark.py) e [adapter Codex](../../src/sesh/providers/codex.py). Verificação real adiada conforme MVP-023. | FR-003 |
| MVP-009 | Champion/Challenger Comparison | 3 | Implemented | Comparar métricas sob condições equivalentes. | Testes locais exercitam snapshots explícitos, condições incompatíveis e regressão. | FR-003, NFR-002 |
| MVP-010 | Benchmarking | 3 | Implemented | Registrar repetições, cobertura e variabilidade. | [Resumo da execução simulada](evidence/milestone-3-fake-summary.json), assertions determinísticas e grading em sessão separada. | FR-003, NFR-002 |
| MVP-011 | Quality Gates | 4 | Implemented | Aplicar política versionada de modo determinístico. | [Casos A–H](evidence/milestone-4-quality-gates.json) e [integração offline](../../tests/integration/test_quality_gate_cli.py) passaram no recorte controlado. O [Fix 1](evidence/milestone-fix-1.md) exercitou as correções identificadas na [auditoria](evidence/milestone-audit-0-4.md). O progresso permanece limitado à evidência offline e à revisão. | FR-004, NFR-003 |
| MVP-012 | Evolução autônoma de Skills | 5 | Pending | Criar candidata e terminar no limite configurado. | — | FR-005 |
| MVP-013 | Candidate Rejection | 5 | Pending | Rejeitar candidata sem ganho elegível e preservar o Champion no Self-Harness Evolution Loop. | MVP-011 decide elegibilidade; o loop ainda está pendente. | FR-004, FR-005 |
| MVP-014 | Geração de evidências | 3 e 5 | Implemented | Rastrear execuções, versões, métricas e resultados. | Relatórios do benchmark e de [Quality Gates](evidence/milestone-4-quality-gates.json) registram hashes, status e razões. A evidência do loop autônomo permanece pendente. | FR-003, FR-005, NFR-002 |
| MVP-015 | Publicação com revisão humana | 6 | Pending | Vincular aprovação central ao conteúdo revisado. | — | FR-006 |
| MVP-016 | Releases imutáveis | 7 | Pending | Recuperar versão publicada e confirmar hash. | — | FR-007 |
| MVP-017 | Consumer Subscriptions | 8 | Pending | Resolver contextos assinados e versões fixadas. | — | FR-008 |
| MVP-018 | Adoção sob demanda | 8 | Pending | Preparar atualização isolada com revisão independente. | — | FR-008, NFR-005 |
| MVP-019 | Rollback | 8 | Pending | Restaurar conjunto versionado anterior verificável. | — | FR-008, NFR-005 |
| MVP-020 | Execução agendada em GitHub Actions | 9 | Pending | Respeitar limites e isolar falhas por contexto. | — | FR-009, NFR-003 |
| MVP-021 | Observabilidade | 5 e 10 | Pending | Correlacionar resultados e regressões com dados autorizados. | — | NFR-006 |
| MVP-022 | Gestão de custo | 4, 5 e 10 | Pending | Aplicar orçamentos e identificar evolução de baixo retorno. | — | NFR-003 |
| MVP-023 | Live Benchmark | Futuro | Pending | Executar pelo menos um benchmark autorizado com provider e grader reais. | Piloto com LangChain adiado pelo maintainer para possível v2 ou uso corporativo. [Telemetria local validada](evidence/milestone-fix-1.md#decisão-a) em simulação. | FR-003, NFR-002, NFR-004 |
| MVP-024 | Evolução autônoma da primeira Skill | 5 | Pending | Evoluir `java-unit-testing` com loop limitado e decisão baseada em benchmark. | — | FR-003, FR-005 |
| MVP-025 | Segunda Skill criada com Evals | 5–7 | Pending | Incluir a segunda Skill e seus contratos de avaliação na mesma entrega. | — | FR-001, FR-002 |
| MVP-026 | Coexistência e Multi-Skill Evals | 5–7 | Pending | Duas Skills coexistem; casos Trigger positivos e negativos e End-to-End Evals verificam Expected Outputs e ativações observadas. | — | FR-001, FR-002, FR-003 |
| MVP-027 | Importação de Skills do Clinic AI | 5–8 | Pending | Importar Skills existentes com autorização e registrar origem e compatibilidade. | — | FR-001 |
| MVP-028 | Evolução de Skills importadas | 5–8 | Pending | Evoluir cópias importadas com contratos e gates do SESH e manter histórico. | — | FR-002, FR-005 |
| MVP-029 | Publicação aprovada das Skills do piloto | 6–7 | Pending | Vincular a aprovação humana aos hashes e às versões imutáveis publicadas. | — | FR-006, FR-007 |
| MVP-030 | Adoção opcional pelo Clinic AI | 8 | Pending | Permitir ao Clinic AI adotar versões específicas e globais com aprovação própria. | — | FR-008 |
| MVP-031 | Rollback no Clinic AI | 8 | Pending | Restaurar versões anteriormente adotadas e verificar integridade do estado restaurado. | — | FR-008, NFR-005 |
