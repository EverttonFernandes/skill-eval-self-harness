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

## Adoção do contrato 1.1.0

Após o fechamento local da plataforma v1.0.0, o maintainer aprovou a adoção de `test-planning` 1.1.0 no catálogo. O arquivo ativo e a proposta aprovada têm SHA-256 `e9104c15a5c4ff1c8c817da188c39e93214ae6343094b7d561edd2c645e6e67c`. A integração passou a verificar essa identidade e a usar o contrato ativo do avaliador.

No benchmark offline padrão, os seis cenários produziram 12 gerações simuladas e dois gradings. O gate de Safety passou para a declaração sintética. Trigger permaneceu inconclusivo por falta de observação de ativação. A decisão foi `INCONCLUSIVE`, com `promotion_allowed: false`. Os recibos locais estão em `quality-artifacts/adoption/`. Passaram 139 testes unitários e cinco integrações, com 98,49% de cobertura de linhas e 96,17% de branches. Ruff, mypy, Bandit e pip-audit passaram. A revisão independente `/root/adoption_review` verificou a adoção offline e os limites de orçamento.

O limite padrão vivo continua em seis gerações. A execução pareada completa exige 12 e requer nova decisão de orçamento e autorização explícita dos modelos antes do despacho.

## Revalidação do Fix 1

Base `37f9b1e` com a adoção local do contrato 1.1.0. Recibos em `quality-artifacts/fix-1-followup/`. A baseline passou com 144 testes. O Red reproduziu a rejeição do recorte pela CLI e a retenção de rótulos arbitrários no JSONL. O Green confirmou que o recorte preserva a identidade do contrato e que eventos desconhecidos e autorrelatos deixam a telemetria desconhecida. Os nomes registrados seguem uma lista permitida.

| Critérios | Resultado |
| --- | --- |
| AUD-01 e AUD-07 | Contrato aprovado no catálogo, Safety declarativa e dois casos de Trigger. |
| AUD-03 a AUD-06 e AUD-08 | Regressões locais e integração com snapshots distintos aprovadas. O smoke parcial retornou `INCONCLUSIVE`, código 1 e promoção bloqueada. |
| AUD-02 | Simulação aprovada com seis gerações e dois gradings. Validação viva `BLOCKED`. |
| AUD-09 e AUD-10 | A API do GitHub retornou zero runs e `protected: false` em main no mesmo HEAD. O teste dos pisos passou. A inspeção do workflow confirmou publicação de recibos com `always()`. Os seis casos de agente do Development Harness aguardam execução observável. |

Passaram 141 unitários, seis integrações, A–J, Ruff, mypy, Bandit e pip-audit. Cobertura unitária de 1.316/1.336 linhas (98,50%) e 485/504 branches (96,23%). Revisão independente de código e recibos offline aprovada por `/root/fix1_close_review`. O apontamento sobre o comando de smoke foi incorporado aos READMEs.

O Codex CLI 0.180.0-alpha.5 expôs as flags do adapter. A prova isolada com `codex sandbox` e arquivos temporários permitiu leitura local e negou escrita e leitura do arquivo externo. Houve aviso sobre aliases em diretório temporário. A aplicação em `exec` e a interferência de Skills administrativas e de sistema continuam sem confirmação. A [interface JSONL](https://developers.openai.com/codex/noninteractive/) e as [origens de Skills](https://developers.openai.com/codex/skills/) consultadas não estabeleceram evento decisivo de ativação e leitura.

Proposta para aprovação separada de AUD-02: registrar no avaliador apenas identidade do snapshot, braço, cenário e eventos verificáveis de seleção e leitura durante o turno. Excluir descoberta inicial. Uma leitura isolada comprova acesso ao arquivo. Ativação exige sinal de seleção independente, e ausência exige cobertura comprovada do turno. Validar com controles positivo e negativo antes do uso. A credencial dedicada estava ausente. A política piloto permanece proposta e sua calibração depende de dados representativos. O Milestone 5 continua bloqueado.

## Decisão A

O maintainer aprovou a instrumentação local e adiou o piloto com LangChain para uma possível v2 ou futura adoção corporativa. A decisão A pode ser reproduzida com os [comandos locais](../../../README.pt-BR.md#benchmark-local).

O teste Red reproduziu a ausência da opção `--trace-fixture`. No Green, o avaliador selecionou a Skill no controle positivo e verificou os bytes de `SKILL.md` e `references/testing-patterns.md` no workspace do braço candidato. O controle negativo registrou seleção negativa explícita. O braço sem Skill e os cenários sem sinal preservaram ativação desconhecida. Os testes cobrem também leitura independente de seleção, alteração de arquivo, caminhos fora do manifesto e rejeição do trace em modo real.

Os recibos locais em `quality-artifacts/decision-a/` registram 143 unitários, sete integrações, 1.364/1.384 linhas (98,55%) e 503/522 branches (96,36%). Ruff, mypy, Bandit e pip-audit passaram. A revisão independente `/root/trace_review` aprovou o escopo offline. O Trigger Gate registrou precisão e recall de 1,0 nos dois controles programados. O resultado geral permaneceu `INCONCLUSIVE` (saída 1), com promoção bloqueada. A escolha autônoma de um agente continua sem medição.
