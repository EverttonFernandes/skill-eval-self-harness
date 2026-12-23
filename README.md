# Skill Eval Self-Harness (SESH)

[Português brasileiro](README.pt-BR.md)

**Create. Evaluate. Self-Improve. Govern. Distribute.**
**Eval-driven evolution. Human-governed adoption.**

Skills for AI Coding Agents often evolve independently across repositories. Teams duplicate instructions and struggle to tell whether a change improves behavior, preserves existing capabilities, or increases token use and cost. SESH proposes a central platform to create, evaluate, evolve, version, and distribute these Skills for software development.

**Status:** Milestone 4 adds a deterministic Quality Gate Engine validated offline. Live benchmarking and promotion evidence are pending. Release, adoption, and automation remain planned.

## Local validation

With Python 3.14.4, the quality workflow version, install the local package in your active virtual environment, run the tests, and inspect the repository catalog.

```sh
python -m pip install --constraint scripts/quality-constraints.txt -e '.[quality]'
python -m pytest -v
python -c "from pathlib import Path; from sesh import scan_catalog; c = scan_catalog(Path('contexts')); print(c); raise SystemExit(0 if c.valid else 1)"
```

The catalog checks structure. The evaluator checks the behavior of synthetic test artifacts. Skill activation remains unevaluated.

## Local evaluation demo

From the repository root, with the Python package installed as above, run the controlled demonstration. It uses synthetic JSON responses and writes schema-validated evidence. The six scenarios exercise an objective pass, an objective failure, and a pending semantic assertion. The demonstration validates the engine mechanics. Skill behavior with an agent remains unevaluated.

```sh
python -m sesh.evaluation > evaluation-results.json
```

## Local benchmark

From the repository root, run the following offline smoke test after installing the package. Its fake provider exercises orchestration without evaluating real Skill behavior. Reports under `artifacts/` are ignored by Git.

```sh
mkdir -p artifacts
python -m sesh.benchmarking --runs 1 > artifacts/milestone-3-fake.json
```

Use `--trace-fixture` to observe scripted Skill selection and verified reads in the local workspace. The positive control reads `SKILL.md` and `references/testing-patterns.md`. The negative control explicitly selects no Skill. Other scenarios leave selection unknown. The maintainer deferred the live LangChain pilot to a possible v2 or future corporate rollout.

```sh
mkdir -p artifacts
python -m sesh.benchmarking --trace-fixture > artifacts/local-trace.json
python -m sesh.quality_gates artifacts/local-trace.json --simulation
```

For separate evaluation-owned contracts and candidate materialization, use `--candidate-catalog`. A local `--replay` export enables independent review of decisive grading when response retention is authorized. See [Benchmarking](docs/specifications/benchmarking.md).

## Local quality gates

Evaluate the saved fake benchmark with the pilot policy. Expect `INCONCLUSIVE` and exit code 1 because the report lacks verified activation observations and the required repetitions. A simulated decision cannot authorize promotion.

```sh
python -m sesh.quality_gates artifacts/milestone-3-fake.json --simulation > artifacts/milestone-4-gates.json
```

## Architecture and lifecycle

A proposed modular monolith groups Skills by knowledge and ownership in logical contexts such as `global`, `java`, and `payment-service`. Skills contain instructions and may include references, scripts, and assets. Evals act as behavioral contracts and protect validated capabilities within the coverage of evaluated scenarios.

A Skill progresses from authoring through evaluation, candidacy, human-approved publication, and optional human-approved adoption. The Self-Harness Engine would propose bounded improvements to existing Skills. For each comparison, the approved version is the Champion and the candidate is the Challenger. A new Skill uses an appropriate baseline, such as running the task without that Skill. Deterministic Quality Gates apply promotion policies to structured evidence. If no measurable improvement meets the policies, the current version is preserved.

Publication requires human review in the central repository and creates an immutable release after approval and merge. Adoption requires independent approval in each consumer project. Consumers subscribe to contexts, pin versions, and request updates through an isolated workflow with rollback.

## Roadmap and documentation

The proposed roadmap starts with Skill structure and deterministic Evals, then adds benchmarking, Quality Gates, and autonomous evolution. Publication, immutable releases, consumer distribution, scheduled CI/CD, and advanced observability, security, and Evals follow.

- [Product vision](docs/product/vision.md) and [requirements](docs/product/prd.md)
- [System design](docs/architecture/system-design.md) and [domain boundaries](docs/architecture/bounded-contexts.md)
- [Architecture decisions](docs/adr/README.md) and [specifications](docs/specifications/README.md)
- [Implementation roadmap](docs/roadmap/implementation-plan.md) and [development instructions](AGENTS.md)
- [MVP checklist](docs/roadmap/mvp-checklist.md) and [Java unit-testing Skill](contexts/java/skills/java-unit-testing/SKILL.md)
- [Benchmarking and provider integration](docs/specifications/benchmarking.md)
- [Quality Gates](docs/specifications/quality-gates.md)
