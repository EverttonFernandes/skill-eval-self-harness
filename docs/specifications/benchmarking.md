# Benchmarking e integração com providers

## Contrato e fluxo do Milestone 3

`AgentProvider` recebe prompt, modelo explícito, workspace, timeout e, quando necessário, schema de saída. Retorna resposta, categoria de erro, eventos normalizados e métricas observadas. O Benchmark Engine resolve a Skill no catálogo e congela os Evaluation Contracts antes de executar. Usa o mesmo prompt, timeout, modelo, provider e permissões nas duas condições. Reutiliza a avaliação por cenário do Eval Engine para as assertions determinísticas e delega somente critérios semânticos ao grader.

| Modo | Baseline | Candidata |
| --- | --- | --- |
| `skill-vs-no-skill` | Workspace vazio | Snapshot da Skill do catálogo |
| `champion-challenger` | Snapshot no catálogo indicado em `--champion-catalog` | Snapshot no catálogo principal |

O runner usa contratos do catálogo principal em ambos os braços. O snapshot inclui `SKILL.md` e as References Markdown apontadas pela Skill. A primeira versão valida a disposição oficial `.agents/skills/<nome>/` para o Codex. A materialização preserva os arquivos separados e as referências condicionais. O hash é calculado sobre o manifesto ordenado de hashes dos arquivos. Scripts, assets que não sejam References Markdown e referências transitivas ficam fora do recorte. Contratos, fixtures de avaliação e a árvore do repositório não são copiados para os workspaces. A descoberta é implícita. O relatório registra disponibilidade e mantém observações de ativação e carregamento em `null`. Os snapshots usados para comparação são experimentais.

## Codex e grader

O adapter usa `codex exec --json` em sessão efêmera, com modelo explícito, sem aprovações interativas, sem regras do usuário e com ambiente reduzido. O perfil de permissões limita o filesystem a `:minimal`, ao binário Codex e ao workspace experimental em leitura. A rede das ferramentas é desabilitada. Uma home temporária separa Skills e configuração do usuário. A autenticação exige `CODEX_API_KEY` dedicada em ambiente seguro. O CLI do ambiente de desenvolvimento também reportou login ChatGPT, cuja sessão não é reutilizada pelo adapter. A disponibilidade dos modelos depende do projeto da chave.

O grader usa [Agent Instructions](../../agents/grader.md) e [prompt template](../../prompts/grading.md) em sessão e workspace próprios, sem identificação da condição experimental. Recebe tarefa, expectativa, critério e saída da candidata serializada como dado. O adapter pode solicitar o schema de saída ao CLI e o avaliador valida independentemente o [resultado estruturado](../../schemas/grading-result.schema.json) e a identidade da assertion. Resposta inválida ou falha operacional gera `Error`. Evidência insuficiente gera `Inconclusive`. Sem chamada, a assertion mantém `Not Executed`. O mesmo provider e modelo podem ser usados em sessões distintas. Independência de sessão não elimina vieses de modelo nem garante resistência a prompt injection.

Referências oficiais consultadas para a interface e o mecanismo de isolamento. [Modo não interativo](https://developers.openai.com/codex/noninteractive/) · [Skills](https://developers.openai.com/codex/skills/) · [Perfis de permissões](https://learn.chatgpt.com/docs/permissions) · [Evals de Skills](https://developers.openai.com/blog/eval-skills)

## Comparação, métricas e evidência

Cada cenário roda em pares com ordem alternada registrada. O comparador verifica a igualdade da configuração, dos hashes de contrato e prompt e dos identificadores das assertions. Registra mudanças `Failed → Passed`, `Passed → Failed` e resultados decisivos preservados. Falhas operacionais, observações ausentes e resultados inconclusivos reduzem a cobertura. O pass rate divide aprovações por observações decisivas. A cobertura divide observações decisivas por assertions planejadas. O relatório JSON registra hashes de contratos, prompts, snapshots e respostas, observações estruturadas, resultados do grader e limitações. Eventos mantêm tipos e removem mensagens e logs brutos. O relatório local continua sendo um artefato sensível em potencial e fica sob `artifacts/`, fora do Git.

Tokens de entrada, saída e cache usam as categorias do CLI. O total soma entrada e saída, pois cache é subconjunto da entrada. Duração, tokens e contagens de itens de ferramenta observados são agregados separadamente para geração e grading. Métricas ausentes ficam `null` sem imputação. A comparação usa deltas candidata menos baseline para observações pareadas disponíveis. Distribuições incluem média, mediana, mínimo, máximo, desvio padrão amostral quando aplicável e contagens ausentes. Os tamanhos em bytes dos snapshots representam material disponível. O relatório não mede bytes efetivamente lidos. Uma repetição serve para smoke test e a comparação permanece descritiva.

## Limites e execução

O comando reproduzível está no [README em PT-BR](../../README.pt-BR.md#benchmark-local). O modo fake é padrão e usa respostas simuladas. O modo real exige `--live`, os dois modelos explícitos, credencial dedicada e autorização do maintainer. Os limites de chamadas de geração e de grading são verificados antes do despacho. Cada subprocesso tem timeout e limite combinado de 1 MiB de saída capturada. O SESH não reexecuta chamadas e encerra o experimento quando há falha operacional do provider. O limite de chamadas delimita invocações do CLI. Retries internos e o número de turnos de ferramentas dentro de uma invocação dependem do provider. O adapter não calcula custos nem impõe um teto monetário.

O ambiente foi verificado localmente com Codex CLI 0.171.0-alpha.13.2 para opções e uma prova de acesso em sandbox. A carga viva, a disponibilidade de modelos, a aplicação do perfil em `exec` e a ausência de interferência de Skills administrativas ou do sistema seguem pendentes de verificação. A credencial dedicada evita copiar a sessão pessoal. Artefatos legíveis da conta local e dados sensíveis devem permanecer fora do diretório experimental. A experiência usa somente entradas sintéticas revisadas e não verifica compilação de código gerado.

**Rastreabilidade.** FR-003, NFR-002 e NFR-004 no [PRD](../product/prd.md). As escolhas de adapter, configuração do grader e protocolo experimental seguem em revisão. ADRs [0005](../adr/0005-champion-challenger.md) e [0013](../adr/0013-provider-agnostic-architecture.md) continuam `Proposed`.
