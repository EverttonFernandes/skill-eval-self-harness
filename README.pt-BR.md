# Skill Eval Self-Harness (SESH)

[English](README.md)

**Create. Evaluate. Self-Improve. Govern. Distribute.**
**Eval-driven evolution. Human-governed adoption.**

Skills para AI Coding Agents frequentemente evoluem de forma independente entre repositórios. Equipes duplicam instruções e têm dificuldade para saber se uma mudança melhora o comportamento, preserva capacidades existentes ou aumenta o consumo de tokens e o custo. O SESH propõe uma plataforma central para criar, avaliar, evoluir, versionar e distribuir essas Skills para desenvolvimento de software.

**Status:** A correção de escopo do Milestone 2 foi implementada e aguarda revisão do maintainer. O catálogo local descobre Skills e contextos. O motor Python aplica validators determinísticos a respostas estruturadas. Avaliação com agentes, julgamento semântico, benchmarking, Releases, CLI consumidora e automação estão planejados.

## Validação local

Com Python 3.11 ou posterior, instale o pacote local no ambiente virtual ativo, execute os testes e inspecione o catálogo do repositório.

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
python -c "from pathlib import Path; from sesh import scan_catalog; c = scan_catalog(Path('contexts')); print(c); raise SystemExit(0 if c.valid else 1)"
```

O catálogo verifica a estrutura. O avaliador verifica o comportamento de artefatos de teste sintéticos. A ativação da Skill permanece sem avaliação.

## Demonstração local de avaliação

Na raiz do repositório e com o pacote Python instalado conforme os passos acima, execute a demonstração controlada. Ela usa respostas sintéticas em JSON e grava evidência validada pelo schema. Os três cenários exercitam aprovação objetiva, falha objetiva e uma assertion semântica pendente. A demonstração valida o funcionamento do motor. O comportamento da Skill com um agente permanece sem avaliação.

```sh
python -m sesh.evaluation > evaluation-results.json
python -m unittest discover -s tests -v
```

## Arquitetura e ciclo de vida

A proposta de Modular Monolith agrupa Skills por conhecimento e responsabilidade em contextos lógicos como `global`, `java` e `payment-service`. Skills contêm instruções e podem incluir referências, scripts e assets. Evals funcionam como contratos comportamentais e protegem capacidades validadas dentro da cobertura dos cenários avaliados.

Uma Skill passa por autoria, avaliação, candidatura, publicação com aprovação humana e adoção opcional com aprovação humana. O Self-Harness Engine proporia melhorias com limites explícitos para Skills existentes. Em cada comparação, a versão aprovada é o Champion e a candidata é o Challenger. Uma Skill nova usa um Baseline apropriado, como executar a tarefa sem a Skill. Quality Gates determinísticos aplicariam políticas de promoção a evidências estruturadas. Quando nenhuma melhoria mensurável satisfaz as políticas, a versão atual é preservada.

A publicação exige revisão humana no repositório central e gera uma Release imutável após aprovação e merge. A adoção exige aprovação independente em cada projeto consumidor. Consumidores assinam contextos, fixam versões e solicitam atualizações por um workflow isolado com rollback.

## Roadmap e documentação

O roadmap proposto começa com a estrutura de Skills e Evals determinísticos, depois acrescenta benchmarking, Quality Gates e evolução autônoma. Em seguida vêm publicação, Releases imutáveis, distribuição aos consumidores, CI/CD agendado e avanços em observabilidade, segurança e Evals.

- [Visão do produto](docs/product/vision.md) e [requisitos](docs/product/prd.md)
- [System Design](docs/architecture/system-design.md) e [fronteiras de domínio](docs/architecture/bounded-contexts.md)
- [Decisões arquiteturais](docs/adr/README.md) e [especificações](docs/specifications/README.md)
- [Roadmap de implementação](docs/roadmap/implementation-plan.md) e [instruções de desenvolvimento](AGENTS.md)
- [MVP Checklist](docs/roadmap/mvp-checklist.md) e [Skill de testes unitários em Java](contexts/java/skills/java-unit-testing/SKILL.md)
