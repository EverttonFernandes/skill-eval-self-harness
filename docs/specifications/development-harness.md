# Development Harness e Quality Gates Python

Estas instruções governam a implementação da plataforma. Os Evals do [Development Harness](../../.agents/evals/cases.json) verificam o processo de desenvolvimento. Evaluation Contracts em `contexts/` continuam governando as Skills do produto.

## Origem e adaptação

As Skills e Rules foram copiadas localmente do Clinic AI, revisão `f35b19d`, e adaptadas ao vocabulário, aos contratos e à Language Policy do SESH. As responsabilidades de `cohesive-code-development`, `test-impact-analyzer` e `qa-review` correspondem respectivamente a `python-code-quality`, `python-testing` e `python-quality-review`. A revisão independente foi incorporada à terceira Skill e a avaliação do harness foi preservada na Rule `harness-evals`. As Rules reaproveitadas mantêm seus nomes. Os gates específicos de Docker, aplicação clínica, tracking de histórias e seleção obrigatória de modelos do projeto de origem ficaram fora da adaptação.

O [AGENTS.md](../../AGENTS.md) encaminha para a Skill aplicável. Alterações de comportamento começam com critérios e cenários BDD, seguem por Red válido, Green, revisão de coesão, refatoração quando houver ganho concreto e regressão. Revisão independente requer execução distinta e evidência identificável do escopo. Uma revisão sequencial pelo executor continua sendo self-review.

## Execução local e em Pull Requests

Use um ambiente virtual limpo. O workflow de Pull Request usa Linux e Python 3.14.4. O código e o mypy mantêm Python 3.11 como alvo de compatibilidade. As dependências diretas de qualidade estão fixadas no `pyproject.toml`, com versões transitivas verificadas localmente no ambiente-alvo de CI em `scripts/quality-constraints.txt`. Atualizações dessas versões exigem nova execução dos gates e revisão do diff.

```sh
python -m pip install --constraint scripts/quality-constraints.txt -e '.[quality]'
mkdir -p quality-artifacts
python -m pip freeze --all --exclude skill-eval-self-harness > quality-artifacts/dependencies.txt
ruff format --check src tests scripts
ruff check src tests scripts
mypy
python -m pytest --ignore=tests/integration --cov=src/sesh --cov-report=term-missing \
  --cov-report=json:quality-artifacts/unit-coverage.json --junitxml=quality-artifacts/unit-tests.xml
python scripts/check_coverage.py quality-artifacts/unit-coverage.json
python -m pytest tests/integration --junitxml=quality-artifacts/integration-tests.xml
bandit -r src scripts -ll -f json -o quality-artifacts/bandit.json
pip-audit --strict --disable-pip --no-deps --requirement quality-artifacts/dependencies.txt --format json --output quality-artifacts/pip-audit.json
```

O Ruff verifica formatação, erros básicos e ordenação de imports. O mypy verifica o pacote e os scripts, incluindo corpos de funções sem anotações completas. O pytest executa a suíte existente e novos casos. Pytest-cov usa coverage.py para medir **todos os módulos Python de produção em `src/sesh/`**. Um gate próprio compara os contadores inteiros de linhas e branches separadamente com **95%**. A precisão de duas casas é somente visual. As integrações offline rodam em etapa própria e ficam fora do denominador unitário.

Bandit bloqueia achados de severidade média ou alta. Avisos de baixa severidade podem ser revisados com uma execução local sem `-ll`. Pip-audit verifica o inventário de versões instaladas, incluindo transitivas e o pip, em uma base pública de advisories. O inventário omite apenas o próprio SESH, cujo código é inspecionado pelos demais gates. A auditoria usa as versões exatas do inventário e dispensa nova resolução. Falha de consulta do audit também falha o gate. O workflow registra as versões resolvidas, usa permissões de leitura e fixa Actions por SHA. Evidências são publicadas por sete dias, inclusive se um gate falhar. Os testes não invocam providers reais e o workflow executa sem credenciais de providers.

## Evidência e limites

Guarde os resultados locais em `quality-artifacts/` e registre o diff, ambiente, versões e critérios. Os Evals determinísticos verificam contratos do gate, como a falha separada de cada piso. Casos de roteamento, suficiência de testes e interpretação de instruções aguardam execução observável de AI Coding Agents. O workflow local pode ser verificado estruturalmente. A experiência remota e a configuração de proteção de branch precisam de confirmação no GitHub.

A obtenção de dependências e a consulta de vulnerabilidades usam rede. Revisão estática, cobertura e testes verdes fornecem evidências distintas. A revisão deve considerar segurança, força das assertions e comportamento exigido no escopo do diff.
