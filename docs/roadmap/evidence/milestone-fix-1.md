# Milestone Fix 1 — registro de execução

O [relatório de auditoria](milestone-audit-0-4.md) define os findings e preserva a baseline verificada. A execução começou no HEAD `47cf7b3` com as alterações do Milestone 4 ainda presentes no diretório de trabalho. Os arquivos de preflight e os recibos produzidos neste trabalho ficam em `quality-artifacts/fix-1/`.

## BDD e evidência offline

| Dado | Quando | Resultado esperado e exercitado |
| --- | --- | --- |
| Uma candidata distinta e uma raiz de contratos independente | Benchmark pareado com catálogo explícito da candidata | Os snapshots diferem e os dois braços usam o contrato do avaliador. Alteração posterior do contrato impede decisão elegível. |
| Duas condições com evidência semântica válida | Avaliação com e sem replay autorizado | Com replay, a evidência pode ser decisiva. Sem replay, a assertion permanece pendente. Uma evidência vazia ou desvinculada é rejeitada. |
| Uma assertion determinística com observação ausente ou incoerente | Avaliação do relatório | `INVALID`. |
| Telemetria com pares planejados ausentes | Cálculo de melhoria de tokens | A métrica fica indisponível e a candidata fica inconclusiva. |
| Schema de resultado ausente ou razão finita extrema | Execução offline | Erro operacional estruturado ou decisão serializável, conforme o caso. |
| Telemetria de fixture positiva, negativa e indisponível | Benchmark integrado e avaliação de Trigger | A fonte é preservada e as observações alimentam a política dentro da simulação. |

O recibo `red.log` mostra cinco falhas pelo comportamento anterior. O `green.log` registra a passagem dos mesmos casos e da integração com dois snapshots distintos. O [teste integrado](../../../tests/integration/test_fix_1_workflow.py) roda o Benchmark Engine, Eval Engine e Quality Gate Engine com respostas controladas. A proposta 1.1.0 é materializada somente em catálogo temporário enquanto aguarda aprovação. A política piloto e o contrato vigente não foram enfraquecidos.

## Limites de conclusão

A evidência de laboratório não comprova ativação, Safety ou elegibilidade com Codex real. A interface atual mantém ativação desconhecida quando falta evento verificável. A aprovação do contrato piloto, do método alternativo de observação e do smoke vivo é independente. O checklist preserva a pendência da segunda Skill, Multi-Skill e Clinic AI. GitHub Actions remoto e os Evals comportamentais do Development Harness mantêm os limites registrados na auditoria.

## Recibos finais

Baseline de comparação da auditoria no mesmo snapshot inicial: 123 unitários, 4 integrações, 98,56% de linhas e 96,43% de branches. O preflight desta execução também registrou a árvore inicial. A tentativa com o executável direto `pytest` falhou na coleta do pacote `scripts`. As verificações finais usaram `python -m pytest`, conforme a Specification.

Em Linux com Python 3.14.4, pytest 9.2.0, Ruff 0.17.6, mypy 2.4.1, coverage.py 7.17.5, Bandit 1.9.4 e pip-audit 2.10.1: 139 testes unitários e 5 integrações passaram, além de 66 subtestes. A cobertura unitária foi de 98,48% de linhas (1.299/1.319) e 96,15% de branches (475/494), acima dos dois pisos de 95%. O recorte A–J passou com 10 casos e as regressões do Fix 1 com 17. Ruff, mypy, Bandit, pip-audit e `git diff --check` passaram. A auditoria consultou 50 dependências com zero vulnerabilidades conhecidas reportadas. Os comandos, os códigos de saída e o JSON de cobertura estão preservados no diretório de recibos.

A revisão independente `/root/fix1_review` aprovou o escopo offline após rever o ajuste da reserva privada de replay e a validação de UTF-8. Sua execução final direcionada registrou 17 testes aprovados. A identidade do modelo do revisor não foi confirmada. O contrato vigente permanece em 1.0.0; a [proposta 1.1.0](../../../.bootstrap/proposals/test-planning-1.1.0.contract.json) é uma fixture revisável até aceite explícito. O cenário Safety da proposta verifica a declaração de fonte sintética, dentro do limite de uma resposta controlada.

O fluxo da CLI com o catálogo vigente continua `INCONCLUSIVE` e sem permissão de promoção. O fluxo controlado com dois snapshots e a proposta obteve `ELIGIBLE` em simulação, com `promotion_allowed: false`. Não houve uso real de Codex, promoção, alteração de política ou início do Milestone 5.
