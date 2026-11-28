# Skill Eval Self-Harness (SESH)

[Português brasileiro](README.pt-BR.md)

**Create. Evaluate. Self-Improve. Govern. Distribute.**
**Eval-driven evolution. Human-governed adoption.**

Skills for AI Coding Agents often evolve independently across repositories. Teams duplicate instructions and struggle to tell whether a change improves behavior, preserves existing capabilities, or increases token use and cost. SESH proposes a central platform to create, evaluate, evolve, version, and distribute these Skills for software development.

**Status:** Milestone 1 is implemented and pending maintainer review. The local Python catalog discovers and structurally validates Skills and logical contexts. The Java unit-testing Skill includes conditional references and draft Eval scenarios. Behavioral evaluation, releases, consumer CLI, and automation are planned.

## Local validation

With Python 3.11 or later, install the local package in your active virtual environment, run the tests, and inspect the repository catalog.

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
python -c "from pathlib import Path; from sesh import scan_catalog; c = scan_catalog(Path('contexts')); print(c); raise SystemExit(0 if c.valid else 1)"
```

The catalog checks structure. The draft scenarios have not been executed.

## Architecture and lifecycle

A proposed modular monolith groups Skills by knowledge and ownership in logical contexts such as `global`, `java`, and `payment-service`. Skills contain instructions and may include references, scripts, and assets. Evals act as behavioral contracts and protect validated capabilities within the coverage of evaluated scenarios.

A Skill progresses from authoring through evaluation, candidacy, human-approved publication, and optional human-approved adoption. The Self-Harness Engine would propose bounded improvements to existing Skills. For each comparison, the approved version is the Champion and the candidate is the Challenger. A new Skill uses an appropriate baseline, such as running the task without that Skill. Deterministic Quality Gates would apply promotion policies to structured evidence. If no measurable improvement meets the policies, the current version is preserved.

Publication requires human review in the central repository and creates an immutable release after approval and merge. Adoption requires independent approval in each consumer project. Consumers subscribe to contexts, pin versions, and request updates through an isolated workflow with rollback.

## Roadmap and documentation

The proposed roadmap starts with Skill structure and deterministic Evals, then adds benchmarking, Quality Gates, and autonomous evolution. Publication, immutable releases, consumer distribution, scheduled CI/CD, and advanced observability, security, and Evals follow.

- [Product vision](docs/product/vision.md) and [requirements](docs/product/prd.md)
- [System design](docs/architecture/system-design.md) and [domain boundaries](docs/architecture/bounded-contexts.md)
- [Architecture decisions](docs/adr/README.md) and [specifications](docs/specifications/README.md)
- [Implementation roadmap](docs/roadmap/implementation-plan.md) and [development instructions](AGENTS.md)
- [MVP checklist](docs/roadmap/mvp-checklist.md) and [Java unit-testing Skill](contexts/java/skills/java-unit-testing/SKILL.md)
