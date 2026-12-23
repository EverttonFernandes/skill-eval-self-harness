# Development Harness

These instructions govern development of SESH. The product's Self-Harness Engine evolves Skills under its own evaluation and governance contracts.

## Find the governing documents

Read the relevant specifications before implementation. Use progressive disclosure and load only the documents needed for the task.

| Task | Start here |
| --- | --- |
| Architecture | [System Design](docs/architecture/system-design.md) and [ADR index](docs/adr/README.md) |
| Feature implementation | [PRD](docs/product/prd.md) and [specifications](docs/specifications/README.md) |
| Evals | [Eval contracts](docs/specifications/eval-contracts.md) and [Quality Gates](docs/specifications/quality-gates.md) |
| Distribution | [Distribution](docs/specifications/distribution.md) and [governance](docs/specifications/governance.md) |
| Planning and completion | [Implementation roadmap](docs/roadmap/implementation-plan.md) and the active milestone's Definition of Done |

## Python development

- Load [Python code quality](.agents/skills/python-code-quality/SKILL.md) for Python code, scripts, and tests.
- Load [Python testing](.agents/skills/python-testing/SKILL.md) for behavior changes and test or coverage work.
- Load [Python quality review](.agents/skills/python-quality-review/SKILL.md) for material changes or evidence review. Use a distinct reviewer execution for Independent Review.
- Apply [evidence-backed completion](.agents/rules/evidence-backed-completion.md) and the [quality gate commands](docs/specifications/development-harness.md) before declaring Python work complete. The production package requires separate 95% unit line and branch coverage. Report failed, skipped, and blocked checks as observed.
- For Development Harness changes, consult [harness evals](.agents/rules/harness-evals.md). Keep product evals under their own contracts.

## Working rules

- Respect approved ADRs and the requested scope. Record proposed changes to requirements or architecture explicitly and seek maintainer approval for significant architectural changes.
- Prefer deterministic solutions and add dependencies or abstractions only with a demonstrated need. Preserve backward compatibility where applicable.
- Protect Evaluation Contracts, datasets, and policies. Never weaken, remove, or manipulate Evals to improve results artificially. Apply least privilege and keep evaluator and optimizer permissions independent.
- Keep implementation, specifications, and acceptance criteria consistent. Verify the applicable Definition of Done and report assumptions, uncertainties, trade-offs, and validation gaps.
- The maintainer authorizes local commits and annotated version tags at the end of each completed stage or story. Require separate explicit authorization for pushes, merges, publication, and creation of external resources.
- Use Conventional Commits with a scope, a Brazilian Portuguese subject and body, and a final `Co-authored-by: OpenAI <model-id>` trailer identifying the actual model. Group changes by responsibility and stage only related files.
- At each completed stage or story, use Semantic Versioning for the platform. Bump MAJOR for incompatible public changes, MINOR for compatible features, or PATCH for compatible fixes. Keep `pyproject.toml` and the annotated `vX.Y.Z` tag aligned. Verify the applicable gates before tagging. Version evaluation contracts independently.

## Language policy

- Maintain equivalent, reciprocal entry points in English (`README.md`) and Brazilian Portuguese (`README.pt-BR.md`). Keep their content and status synchronized.
- Use English for agent instructions, AGENTS.md, SKILL.md, Skills and references, rules, system prompts, Eval definitions, assertions, graders, executable or structured Evaluation Contracts, schemas, data contracts, configuration, CLI commands and messages, GitHub Actions workflows, source code, deterministic and Python scripts, tests, code comments, docstrings, and all identifiers. Eval inputs may use other languages to validate multilingual behavior.
- Use Brazilian Portuguese for product vision, PRD, ADRs, System Design, architecture and bounded context docs, functional and technical specifications, diagrams, flowcharts, implementation roadmap, acceptance criteria, Definition of Done, and maintainer documentation.
- Preserve established English technical terms and consistent component names. Keep a single version of each document except for the bilingual root READMEs. Apply this policy to existing and future artifacts.
