# Distribuição e atualização

**Entradas e precondições.** Receber subscriptions, manifesto e lockfile atuais, Releases disponíveis e autorização explícita de preparação de atualização. Um consumidor Java pode assinar `global`, `java` e `payment-service`. Um consumidor Python pode assinar `global`, `python` e `clinic-ai`.

**Comportamento.** O Skill Registry é o Publisher. Consumer Projects consultam Releases ou observam disponibilidade por verificação periódica opt-in. O evento conceitual `ContextReleasePublished` sinaliza disponibilidade. O fluxo determinístico compara versões, valida pins, dependências, compatibilidade e hashes, cria branch isolada e prepara manifesto, lockfile e PR. Avaliar Git Worktree para preservar a branch e mudanças locais. O lockfile fixa o conjunto resolvido com versões e integridade.

**Saídas e pós-condições.** Adotar somente após HITL 2. Artefatos do cache local são imutáveis por identidade de conteúdo. Materializar arquivos verificados ou considerar Symbolic Links para conteúdo imutável, conforme compatibilidade de sistemas operacionais e CI. Rollback prepara a restauração de um pin anterior validado seguindo a mesma revisão.

**Restrições e falhas.** Ausência de artefato, hash divergente, colisão, incompatibilidade ou falha de preparação deve impedir uma proposta parcial ou adoção. Consultar uma Release não concede permissão de escrita. PR automática depende de configuração ou autorização explícita.

**Aceitação.** Uma atualização válida prepara alteração isolada sem tocar na branch atual e nos arquivos locais. Uma Release com integridade inválida é recusada. Restaurar o lockfile anterior resolve o conjunto de versões verificado.

**Interfaces ilustrativas.** `sesh install`, `sesh outdated`, `sesh update --context global`, `sesh update --all` e `sesh rollback` representam operações conceituais.

## Rastreabilidade

FR-008, NFR-005 no [PRD](../product/prd.md). ADRs [0001](../adr/0001-centralized-skill-management.md), [0011](../adr/0011-immutable-versioned-releases.md), [0012](../adr/0012-on-demand-consumer-adoption.md).
